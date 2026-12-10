"""Solution of lab 1.4: the specification as a plan of small steps, each with a check.

It then proves the plan: on the branch where the feature is built (the start of lab 4.3),
every step's check command runs and passes.
"""

import re

from common import KIT, commit, finish, put, sh, workspace

plan = (KIT / "overlay/plan-reschedule/plans/reschedule.md").read_text(encoding="utf-8")

repo = workspace("1.4")
put(repo, "plans/reschedule.md", plan)
commit(repo, "Plan moving a booking in four steps")
finish(repo, "1.4")

built = workspace("4.3")
checks = re.findall(r"Check: `([^`]+)`", plan)
assert len(checks) == 4
for command in checks:
    output = sh(command, built)
    print(f"{command}\n    {output.splitlines()[-1] if 'pytest' in command.split('&&')[-1] else 'passes'}")
assert "4 passed" in sh(checks[0], built) and "5 passed" in sh(checks[1], built) and "3 passed" in sh(checks[2], built)
print("PASS  every check of the reference plan runs on the finished feature")

import shutil  # noqa: E402

shutil.rmtree(built.parent, ignore_errors=True)
