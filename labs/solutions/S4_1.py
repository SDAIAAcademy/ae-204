"""Solution of lab 4.1: stubs stay green while the hosted model has changed; a contract check catches it."""

from assist_fixes import apply
from common import commit, finish, put, reference, sh, workspace

repo = workspace("4.1")
assert "passed" in sh("uv run pytest", repo)
put(repo, "tests/contract/test_hosted_model.py", reference("4.1-test_hosted_model.py"))
red = sh("uv run pytest -m contract", repo, fails=True)
assert "asked for latest" in red or "pin a model version" in red, red
print("contract check on 'latest': fails, as the provider has moved it to m-2026-11")
apply(repo, "4.1")
assert "4 passed" in sh("uv run pytest -m contract", repo)
newest = sh("uv run pytest -m contract", repo, fails=True, env={"BOOKING_CONTRACT_MODEL": "m-2026-11"})
assert "4 failed" in newest, newest
print("pinned m-2026-09: contract passes; m-2026-11 fails all 4 cases")
put(repo, "notes/4.1-contract.md", reference("4.1-contract.md"))
commit(repo, "Pin the model version; add the contract check against the hosted model")
finish(repo, "4.1")
