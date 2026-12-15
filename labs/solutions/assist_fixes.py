"""The changes each booking-assistant lab makes, as the solution scripts apply them: whole files from
solutions/files and small edits (path, old text, new text) to the lab's start state."""

from __future__ import annotations

from pathlib import Path

from common import edit, put, reference

EDITS: dict[str, list[tuple[str, str, str]]] = {
    "2.1": [
        ("src/booking/assist/extract.py",
         '        return {"id": draft_id, "status": "draft", "booking": draft}\n',
         '        return {"id": draft_id, "status": "draft", "booking": draft,\n'
         '                "model_version": str(reply.get("model")), "prompt_version": PROMPT_VERSION}\n'),
    ],
    "2.3": [
        ("src/booking/assist/service.py", "from .extract import Extractor\n",
         "from .client import ModelTimeout\nfrom .deadline import Deadline, DeadlineExceeded\nfrom .extract import Extractor\n"),
        ("src/booking/assist/service.py", "MAX_TEXT = 2000\n",
         "MAX_TEXT = 2000\nMARGIN_S = 0.1  # kept back to answer the caller after the model call\nMIN_USEFUL_S = 0.2  # a model call needs at least this long\n"),
        ("src/booking/assist/service.py",
         '            request = json.loads(body)\n            result = self.extractor.run(request["text"], request.get("customer"), timeout_s=self.settings().timeout_s)\n            return 201, {}, result\n',
         '            request = json.loads(body)\n'
         '            deadline = Deadline.from_header(headers.get("x-deadline-ms"))\n'
         '            budget = min(self.settings().timeout_s, deadline.left() - MARGIN_S)\n'
         '            if budget < MIN_USEFUL_S:\n'
         '                return 504, {}, {"error": "deadline_exceeded", "message": "not enough time left to ask the model"}\n'
         '            try:\n'
         '                result = self.extractor.run(request["text"], request.get("customer"), timeout_s=budget,\n'
         '                                            headers={"X-Deadline-Ms": str(int(budget * 1000))}, deadline=deadline)\n'
         '            except (ModelTimeout, DeadlineExceeded):\n'
         '                return 504, {}, {"error": "deadline_exceeded", "message": "no answer before the caller\'s deadline"}\n'
         '            return 201, {}, result\n'),
        ("src/booking/assist/extract.py", "from .client import ModelClient\n",
         "from .client import ModelClient\nfrom .deadline import Deadline, DeadlineExceeded\n"),
        ("src/booking/assist/extract.py",
         "timeout_s: float | None = None, headers: dict[str, str] | None = None) -> dict[str, Any]:\n",
         "timeout_s: float | None = None, headers: dict[str, str] | None = None,\n"
         "            deadline: Deadline | None = None) -> dict[str, Any]:\n"),
        ("src/booking/assist/extract.py", "        draft = json.loads(content_of(reply))\n",
         "        if deadline is not None and deadline.left() < 0.05:  # no time left to write and answer\n"
         "            raise DeadlineExceeded(\"the caller has gone: nothing is written\")\n"
         "        draft = json.loads(content_of(reply))\n"),
    ],
    "2.4": [
        ("src/booking/assist/retry.py", "from typing import TypeVar\n",
         "from typing import TypeVar\n\nfrom .client import ModelTimeout, ModelUnavailable\n"),
        ("src/booking/assist/retry.py", "        return self.base_s\n",
         "        wait = min(self.cap_s, self.base_s * 2 ** (attempt - 2))\n"
         "        return rng.uniform(0, wait) if self.jitter else wait\n"),
        ("src/booking/assist/retry.py", "    return True\n\n\nclass RetryBudget",
         "    return isinstance(error, (ModelUnavailable, ModelTimeout))\n\n\nclass RetryBudget"),
        ("src/booking/assist/retry.py",
         '    "portal": Policy(attempts=4),\n    "assist": Policy(attempts=4),\n    "client": Policy(attempts=4),\n',
         '    "portal": Policy(attempts=1),  # one layer retries: the one closest to the failure\n'
         '    "assist": Policy(attempts=1),\n'
         '    "client": Policy(attempts=3, base_s=0.1, cap_s=2.0, jitter=True),\n'),
        ("src/booking/assist/retry.py", "BUDGET_RATIO: float | None = None  # the client layer's retry budget\n",
         "BUDGET_RATIO: float | None = 0.1  # the client layer's retry budget: retries up to 10% of requests\n"),
    ],
    "3.1": [
        ("src/booking/assist/jobs.py", "    return MemoryQueue()\n", "    return SqliteQueue(path)\n"),
    ],
    "3.3": [
        ("src/booking/assist/cache.py", "from typing import Any\n",
         "import hashlib\nfrom typing import Any\n\nfrom .traffic import normalise\n"),
        ("src/booking/assist/cache.py", "    return text\n",
         '    raw = "\\x1f".join((normalise(text), model, prompt_version))\n'
         '    return hashlib.sha256(raw.encode("utf-8")).hexdigest()\n'),
        ("src/booking/assist/cache.py", "    return NoCache()\n", "    return DictCache()\n"),
        ("src/booking/assist/gateway.py", '    "/v1/chat/completions": {"buffer": True},\n',
         '    "/v1/chat/completions": {"buffer": False},  # answers may be streamed: pass each piece on at once\n'),
    ],
    "3.4": [
        ("src/booking/assist/app.py", "from .extract import Extractor\n", "from .extract import Extractor\nfrom .secret_store import SecretStore\n"),
        ("src/booking/assist/app.py", "    client = ModelClient(s.model_url, key=s.model_key, model=s.model, timeout_s=s.timeout_s)\n",
         "    secrets = SecretStore()\n"
         "    client = ModelClient(s.model_url, key=lambda: secrets.get(\"model_key\"), model=s.model, timeout_s=s.timeout_s)\n"),
        ("src/booking/assist/client.py", '        log.info("model call %s headers=%s", path, sent)\n',
         '        shown = {k: ("[redacted]" if k == "Authorization" else v) for k, v in sent.items()}\n'
         '        log.info("model call %s headers=%s", path, shown)\n'),
        ("src/booking/assist/client.py", '        raise ModelRejected(f"model answered {status} for key {key}: {body[:200]!r}", status)\n',
         '        raise ModelRejected(f"model answered {status}", status)\n'),
        ("assist.json", '  "timeout_s": 5.0,\n  "model_key": "standin-key-A"\n', '  "timeout_s": 5.0\n'),
    ],
    "4.1": [
        ("assist.json", '  "model": "latest",\n', '  "model": "m-2026-09",\n'),
    ],
}

FILES: dict[str, list[tuple[str, str]]] = {
    "2.1": [("src/booking/assist/service.py", "2.1-service.py")],
    "2.2": [("src/booking/assist/schema.py", "2.2-schema.py"), ("src/booking/assist/extract.py", "2.2-extract.py")],
    "3.2": [("src/booking/assist/recheck.py", "3.2-recheck.py")],
    "3.4": [("src/booking/assist/settings.py", "3.4-settings.py")],
    "4.1": [("tests/contract/test_hosted_model.py", "4.1-test_hosted_model.py")],
    "4.3": [("src/booking/assist/facade.py", "4.3-facade.py")],
}


def apply(repo: Path, lab: str) -> None:
    """Make the lab's change in the workspace, as a participant would."""
    for path, name in FILES.get(lab, []):
        put(repo, path, reference(name))
    edit(repo, EDITS.get(lab, []))
    if lab == "3.1":  # the five methods of SqliteQueue replace the skeleton
        text = (repo / "src/booking/assist/jobs.py").read_text(encoding="utf-8")
        start = text.index("    def submit(self, text: str, customer: str | None, key: str | None = None) -> str:\n        \"\"\"Insert")
        end = text.index("def make_queue")
        put(repo, "src/booking/assist/jobs.py", text[:start] + reference("3.1-jobs-methods.py") + "\n\n" + text[end:])
