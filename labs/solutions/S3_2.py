"""Solution of lab 3.2: property tests find what the agent's examples missed; mutation testing measures both."""

from common import commit, edit, features, finish, put, reference, sh, workspace

MUTATE = "uv run python tools/mutate.py src/hajz/pricing.py --tests tests/test_pricing.py"

repo = workspace("3.2")
assert "79 passed" in sh("uv run pytest", repo), "the agent's change arrives with green tests"

before = sh(MUTATE, repo)
assert "41 mutants, 33 killed, 8 survived" in before and "mutation score: 80%" in before
print(before.split("\n", 1)[1])

put(repo, "tests/test_pricing_properties.py", reference("3.2-test_pricing_properties.py"))
found = sh("uv run pytest tests/test_pricing_properties.py", repo, fails=True)
assert "3 failed, 6 passed" in found
assert "total=-27600" in found, "a government body booking six hours gets a negative price"

edit(repo, features.LONG_DISCOUNT_FIX)
assert "88 passed" in sh("uv run pytest", repo)
after = sh(MUTATE + " tests/test_pricing_properties.py", repo)
assert "42 mutants, 41 killed, 1 survived" in after and "mutation score: 98%" in after
assert "SURVIVED #20" in after
print(after.split("\n", 1)[1])

put(repo, "reports/3.2-mutation.md", reference("3.2-mutation.md"))
commit(repo, "Test the long-booking discount with properties and fix how it stacks")
finish(repo, "3.2")
