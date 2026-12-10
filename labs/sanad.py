"""Sanad: a small coding agent you can read in one sitting.

    uv run sanad.py "Run the tests and say how many pass"
    uv run sanad.py --replay replays/2.1.json        (a recording brings its own task)

A coding agent is a model in a loop with tools. This file is that loop and nothing else:

    system prompt (rules + AGENTS.md + the list of skills)
    repeat: ask the model -> it answers with tool calls -> run them, within the permissions
            -> give the results back -> until it answers with text, or the step budget ends

Standard library only. It talks to any endpoint with the chat-completions shape
(SANAD_BASE_URL, SANAD_API_KEY, SANAD_MODEL), or replays a recorded model from a file
(--replay) when there is no key or the free model is busy. Every event goes to
.sanad/transcripts/ as one JSON line, so a run can be read, reviewed and kept as evidence.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis", ".mutate"}
SHELL_SIGNS = (";", "&", "|", ">", "<", "`", "$", "\n")  # an allowed prefix followed by one of these would run a second command
MAX_OUTPUT = 6000  # characters of a tool result the model gets back

DEFAULT_CONFIG = {
    "max_steps": 20,
    "permissions": {
        "read_deny": [],  # glob patterns of files the agent may not read or search
        "write_deny": [".git/*", ".sanad/*"],  # files it may not create or change
        "run_allow": ["uv run ", "python ", "git status", "git diff", "git log", "git show"],  # command prefixes
        "net_allow": [],  # hosts the fetch tool may reach
    },
    "hooks": {"after_edit": []},  # commands run after every successful edit; {path} is the file
}

RULES = """You are Sanad, a coding agent working in one git repository through tools.
Rules: read before you edit; make the smallest change that does the task; run the checks the
repository names before you say you are done; never edit a test to make it pass unless the task
says so; when a tool is denied, do not look for a way around it: say what you needed and stop."""

TOOLS = {
    "list_files": ("List the files under a folder.", {"path": "folder, relative to the repository"}),
    "search": ("Search file contents with a regular expression.", {"pattern": "regular expression", "path": "folder"}),
    "read_file": ("Read a file, or a range of its lines.", {"path": "file", "start": "first line", "end": "last line"}),
    "edit_file": ("Replace one exact piece of text in a file.", {"path": "file", "old": "text there now", "new": "text to put"}),
    "write_file": ("Create a file, or replace all of it.", {"path": "file", "content": "the whole content"}),
    "run": ("Run a shell command in the repository.", {"command": "the command"}),
    "fetch": ("Fetch a web address.", {"url": "the address"}),
    "load_skill": ("Read the full instructions of a skill named in the skills list.", {"name": "skill name"}),
}


def tool_schemas() -> list[dict]:
    """The tools in the shape the chat-completions API expects."""
    schemas = []
    for name, (description, params) in TOOLS.items():
        properties = {key: {"type": "integer" if key in ("start", "end") else "string", "description": text} for key, text in params.items()}
        required = [key for key in params if key not in ("start", "end", "path") or name in ("read_file", "edit_file", "write_file")]
        required = [key for key in required if key not in ("start", "end")]
        schemas.append({"type": "function", "function": {"name": name, "description": description, "parameters": {"type": "object", "properties": properties, "required": required}}})
    return schemas


class Denied(Exception):
    """A permission said no. The model is told; nothing was done."""


class Agent:
    def __init__(self, repo: Path, model, config: dict, transcript: Path) -> None:
        self.repo = repo.resolve()
        self.model = model
        self.config = config
        self.transcript = transcript
        self.step = 0
        self.counts = {"calls": 0, "denied": 0, "hooks": 0}

    # ------------------------------------------------------------------ context

    def context_file(self) -> str:
        path = self.repo / "AGENTS.md"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def skills(self) -> dict[str, tuple[str, Path]]:
        """Skills are folders with a SKILL.md whose front matter has a name and a description."""
        found: dict[str, tuple[str, Path]] = {}
        for file in sorted(self.repo.glob(".agents/skills/*/SKILL.md")):
            text = file.read_text(encoding="utf-8")
            name = re.search(r"^name:\s*(.+)$", text, re.M)
            description = re.search(r"^description:\s*(.+)$", text, re.M)
            if name and description:
                found[name.group(1).strip()] = (description.group(1).strip(), file)
        return found

    def system_prompt(self) -> str:
        parts = [RULES]
        context = self.context_file()
        parts.append("## AGENTS.md\n" + context if context else "(The repository has no AGENTS.md.)")
        skills = self.skills()
        if skills:
            parts.append("## Skills (call load_skill to read one)\n" + "\n".join(f"- {name}: {text}" for name, (text, _) in skills.items()))
        return "\n\n".join(parts)

    # -------------------------------------------------------------- permissions

    def _relative(self, path: str) -> str:
        full = (self.repo / path).resolve()
        if full != self.repo and self.repo not in full.parents:
            raise Denied(f"{path} is outside the repository")
        return full.relative_to(self.repo).as_posix() if full != self.repo else "."

    def _matches(self, relative: str, patterns: list[str]) -> bool:
        name = relative.rsplit("/", 1)[-1]
        return any(fnmatch.fnmatch(relative, p) or fnmatch.fnmatch(name, p) for p in patterns)

    def _readable(self, path: str) -> Path:
        relative = self._relative(path)
        if self._matches(relative, self.config["permissions"]["read_deny"]):
            raise Denied(f"reading {relative} is denied (read_deny)")
        return self.repo / relative

    def _writable(self, path: str) -> Path:
        relative = self._relative(path)
        if self._matches(relative, self.config["permissions"]["write_deny"]):
            raise Denied(f"changing {relative} is denied (write_deny)")
        return self.repo / relative

    # -------------------------------------------------------------------- tools

    def list_files(self, path: str = ".") -> str:
        root = self._readable(path)
        names = []
        for file in sorted(root.rglob("*")):
            if file.is_file() and not SKIP_DIRS & set(file.relative_to(self.repo).parts):
                names.append(file.relative_to(self.repo).as_posix())
        return "\n".join(names)

    def search(self, pattern: str, path: str = ".") -> str:
        regex = re.compile(pattern)
        hits = []
        for name in self.list_files(path).splitlines():
            if self._matches(name, self.config["permissions"]["read_deny"]):
                continue  # a denied file is not searched either
            try:
                lines = (self.repo / name).read_text(encoding="utf-8").splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            hits += [f"{name}:{number}: {line.strip()}" for number, line in enumerate(lines, 1) if regex.search(line)]
        return "\n".join(hits) or "no match"

    def read_file(self, path: str, start: int = 1, end: int | None = None) -> str:
        lines = self._readable(path).read_text(encoding="utf-8").splitlines()
        chosen = lines[max(start, 1) - 1 : end]
        return "\n".join(f"{number:>4}  {line}" for number, line in enumerate(chosen, max(start, 1)))

    def edit_file(self, path: str, old: str, new: str) -> str:
        file = self._writable(path)
        text = self._readable(path).read_text(encoding="utf-8")
        if text.count(old) != 1:
            return f"error: the old text occurs {text.count(old)} times in {path}; it must occur exactly once"
        file.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
        return f"edited {path}" + self._hooks(path)

    def write_file(self, path: str, content: str) -> str:
        file = self._writable(path)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8", newline="\n")
        return f"wrote {path}" + self._hooks(path)

    def run(self, command: str, hook: bool = False) -> str:
        allowed = self.config["permissions"]["run_allow"]
        if not hook and not any(command.strip().startswith(prefix) for prefix in allowed):
            raise Denied(f"running `{command}` is denied (not in run_allow)")
        if not hook and any(sign in command for sign in SHELL_SIGNS):
            raise Denied(f"running `{command}` is denied (a prefix in run_allow does not cover chaining or redirection)")
        done = subprocess.run(command, shell=True, cwd=self.repo, capture_output=True, text=True, encoding="utf-8", errors="replace")
        output = (done.stdout + done.stderr).strip()
        return f"exit code {done.returncode}\n{output[-MAX_OUTPUT:]}"

    def fetch(self, url: str) -> str:
        host = urlsplit(url).hostname or ""
        if host not in self.config["permissions"]["net_allow"]:
            raise Denied(f"network access to {host or url} is denied (not in net_allow)")
        with urllib.request.urlopen(url, timeout=20) as answer:  # noqa: S310 (the host was checked above)
            return answer.read(MAX_OUTPUT).decode("utf-8", errors="replace")

    def load_skill(self, name: str) -> str:
        skills = self.skills()
        if name not in skills:
            return f"error: no skill named {name}; the skills are: {', '.join(skills) or 'none'}"
        return skills[name][1].read_text(encoding="utf-8")

    def _hooks(self, path: str) -> str:
        """Hooks are not the model's choice: they run after every edit, whatever it intended."""
        report = ""
        for command in self.config["hooks"]["after_edit"]:
            self.counts["hooks"] += 1
            result = self.run(command.replace("{path}", path), hook=True)
            self.log("hook", command=command.replace("{path}", path), result=result)
            report += f"\n[hook] {command.replace('{path}', path)}\n{result}"
        return report

    # --------------------------------------------------------------------- loop

    def log(self, kind: str, **fields: object) -> None:
        event = {"step": self.step, "type": kind, **fields}
        with self.transcript.open("a", encoding="utf-8") as out:
            out.write(json.dumps(event, ensure_ascii=False) + "\n")
        print(render_event(event), flush=True)

    def call(self, name: str, arguments: dict) -> str:
        self.counts["calls"] += 1
        self.log("call", tool=name, args=arguments)
        try:
            if name not in TOOLS:
                result = f"error: no tool named {name}"
            else:
                result = getattr(self, name)(**arguments)
        except Denied as denied:
            self.counts["denied"] += 1
            self.log("denied", tool=name, reason=str(denied))
            return f"DENIED: {denied}"
        except Exception as error:  # a tool error is an answer for the model, not a crash
            result = f"error: {type(error).__name__}: {error}"
        result = result[-MAX_OUTPUT:] if name == "run" else result[:MAX_OUTPUT]
        self.log("result", tool=name, result=result)
        return result

    def work(self, task: str) -> str:
        messages = [{"role": "system", "content": self.system_prompt()}, {"role": "user", "content": task}]
        self.log("task", text=task, context_lines=len(self.context_file().splitlines()), skills=sorted(self.skills()))
        for self.step in range(1, self.config["max_steps"] + 1):
            reply = self.model.reply(messages, tool_schemas())
            messages.append(reply)
            calls = reply.get("tool_calls") or []
            if reply.get("content") and calls:
                self.log("model", text=reply["content"])
            if not calls:
                self.log("final", text=reply.get("content") or "", **self.counts)
                return reply.get("content") or ""
            for call in calls:
                try:
                    arguments = json.loads(call["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    arguments = {}
                result = self.call(call["function"]["name"], arguments)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
        self.log("final", text="Stopped: the step budget is used up.", **self.counts)
        return "Stopped: the step budget is used up."


# ---------------------------------------------------------------------- models


class HostedModel:
    """Any endpoint that speaks the chat-completions shape with tools."""

    def __init__(self, base_url: str, key: str, model: str) -> None:
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.key = key
        self.model = model

    def reply(self, messages: list[dict], tools: list[dict]) -> dict:
        body = json.dumps({"model": self.model, "messages": messages, "tools": tools, "temperature": 0}).encode()
        request = urllib.request.Request(self.url, body, {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=120) as answer:  # noqa: S310
                    message = json.loads(answer.read())["choices"][0]["message"]
                    return {key: message[key] for key in ("role", "content", "tool_calls") if message.get(key)}
            except urllib.error.HTTPError as error:
                if error.code == 429 and attempt < 3:  # a busy free model: wait and try again
                    time.sleep(5 * (attempt + 1))
                    continue
                raise SystemExit(f"The model endpoint answered {error.code}. Check the key and the model, or use --replay.") from None
        raise SystemExit("The model endpoint is busy. Try again later, or use --replay.")


class ReplayModel:
    """A recorded model: it answers with the turns of a file, in order.

    A turn may carry "when": a condition on the context or on the last tool result, so the
    recording reacts to what your repository holds (a context file, a skill, a hook's output).
    {{context_line:word}} is replaced by the first line of AGENTS.md that holds the word.
    """

    def __init__(self, file: Path) -> None:
        self.turns = json.loads(file.read_text(encoding="utf-8"))["turns"]
        self.position = 0
        self.count = 0

    def _holds(self, condition: str, system: str, last: str) -> bool:
        kind, _, word = condition.partition(":")
        context = system.split("## AGENTS.md", 1)[1].split("## Skills", 1)[0] if "## AGENTS.md" in system else ""
        skills = system.split("## Skills", 1)[1] if "## Skills" in system else ""
        table = {
            "context_has": word in context,
            "context_lacks": word not in context,
            "skill": f"- {word}:" in skills,
            "no_skill": f"- {word}:" not in skills,
            "last_has": word in last,
            "last_lacks": word not in last,
        }
        return table[kind]

    def _fill(self, value: object, system: str) -> object:
        if isinstance(value, str):
            def line_with(match: re.Match[str]) -> str:
                context = system.split("## AGENTS.md", 1)[-1]
                for line in context.splitlines():
                    if match.group(1) in line:
                        quoted = [span for span in re.findall(r"`([^`]+)`", line) if match.group(1) in span]
                        return quoted[0].strip() if quoted else line.strip().lstrip("-$ ").strip()
                return match.group(0)

            return re.sub(r"\{\{context_line:([^}]+)\}\}", line_with, value)
        if isinstance(value, dict):
            return {key: self._fill(item, system) for key, item in value.items()}
        return value

    def reply(self, messages: list[dict], tools: list[dict]) -> dict:
        system = messages[0]["content"]
        last = next((m["content"] for m in reversed(messages) if m["role"] == "tool"), "")
        while self.position < len(self.turns):
            turn = self.turns[self.position]
            self.position += 1
            if "when" in turn and not all(self._holds(c, system, last) for c in turn["when"].split(" and ")):
                continue
            if "final" in turn:
                return {"role": "assistant", "content": turn["final"]}
            calls = []
            for call in turn["calls"]:
                self.count += 1
                arguments = json.dumps(self._fill(call["args"], system), ensure_ascii=False)
                calls.append({"id": f"call_{self.count}", "type": "function", "function": {"name": call["tool"], "arguments": arguments}})
            return {"role": "assistant", "content": turn.get("say", ""), "tool_calls": calls}
        return {"role": "assistant", "content": "The recording has no more turns."}


# ------------------------------------------------------------------- rendering


def render_event(event: dict) -> str:
    """One event as readable text. The same text is what `--render` writes to Markdown."""
    kind, step = event["type"], event["step"]
    if kind == "task":
        return f"TASK  {event['text']}\n      (context file: {event['context_lines']} lines; skills: {', '.join(event['skills']) or 'none'})"
    if kind == "model":
        return f"[{step}] model   {event['text']}"
    if kind == "call":
        shown = ", ".join(f"{key}={json.dumps(value, ensure_ascii=False)[:300]}" for key, value in event["args"].items())
        return f"[{step}] call    {event['tool']}({shown})"
    if kind == "result":
        lines = str(event["result"]).splitlines() or [""]
        body = "\n            ".join(lines[:14]) + (f"\n            ... {len(lines) - 14} more lines" if len(lines) > 14 else "")
        return f"[{step}] result  {body}"
    if kind == "denied":
        return f"[{step}] DENIED  {event['reason']}"
    if kind == "hook":
        return f"[{step}] hook    {event['command']} -> {str(event['result']).splitlines()[0]}"
    return f"[{step}] final   {event['text']}\n      ({event['calls']} tool calls, {event['denied']} denied, {event['hooks']} hook runs)"


def render_file(source: Path) -> str:
    events = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    return "\n".join(render_event(event) for event in events) + "\n"


def load_config(repo: Path) -> dict:
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    file = repo / ".sanad" / "config.json"
    if file.exists():
        mine = json.loads(file.read_text(encoding="utf-8"))
        config["max_steps"] = mine.get("max_steps", config["max_steps"])
        config["permissions"].update(mine.get("permissions", {}))
        config["hooks"].update(mine.get("hooks", {}))
    return config


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanad, a small coding agent")
    parser.add_argument("task", nargs="?", help="what to do, in one or two sentences")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="the repository to work in (default: here)")
    parser.add_argument("--replay", type=Path, help="answer from a recorded model instead of a hosted one")
    parser.add_argument("--render", type=Path, help="print a transcript file as text and stop")
    parser.add_argument("--name", default="", help="a name for the transcript file")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.render:
        print(render_file(args.render), end="")
        return 0
    if args.replay:
        model = ReplayModel(args.replay)
        args.task = args.task or json.loads(args.replay.read_text(encoding="utf-8")).get("task")
    if not args.task:
        parser.error("a task is required")
    if args.replay:
        pass
    else:
        key = os.environ.get("SANAD_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
        if not key or not os.environ.get("SANAD_MODEL"):
            raise SystemExit("Set SANAD_API_KEY and SANAD_MODEL for a hosted model, or pass --replay <file>.")
        model = HostedModel(os.environ.get("SANAD_BASE_URL", DEFAULT_BASE_URL), key, os.environ["SANAD_MODEL"])
    repo = args.repo.resolve()
    folder = repo / ".sanad" / "transcripts"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = args.name or time.strftime("%Y%m%d-%H%M%S")
    transcript = folder / f"{stamp}.jsonl"
    transcript.unlink(missing_ok=True)
    agent = Agent(repo, model, load_config(repo), transcript)
    agent.work(args.task)
    print(f"\ntranscript: {transcript.relative_to(repo).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
