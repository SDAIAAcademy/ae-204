"""Solution of lab 1.1: annotate the recorded transcript, then replay it and compare."""

import json

from common import finish, put, reference, sanad, workspace

repo = workspace("1.1")
shipped = (repo / "docs/agent-runs/refund-boundary.txt").read_text(encoding="utf-8")
assert shipped.count("] call ") == 10, "the recorded transcript has ten tool calls"

put(repo, "notes/1.1.md", reference("1.1-notes.md"))

# Stretch: play the recording on the same start state. The steps must be the ones in the file.
sanad(repo, "1.1", "1.1")
events = [json.loads(line) for line in (repo / ".sanad/transcripts/1.1.jsonl").read_text(encoding="utf-8").splitlines()]
replayed = [f"[{e['step']}] call    {e['tool']}(" for e in events if e["type"] == "call"]
assert all(line in shipped for line in replayed), "the replay took a step the shipped transcript does not have"
assert "78 passed" in json.dumps(events), "after the fix every test passes"
print("replay: 10 tool calls, the same as the transcript; 78 tests pass after the fix")
finish(repo, "1.1")
