"""Run every solution script, one after the other, and print one line per lab.

    uv run labs/solutions/run_all.py
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
failed = []
for script in sorted(HERE.glob("S*_*.py")):
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    lab = script.stem[1:].replace("_", ".")
    passed = done.returncode == 0 and f"PASS  solution of lab {lab}" in done.stdout
    print(f"{'PASS' if passed else 'FAIL'}  lab {lab}", flush=True)
    if not passed:
        failed.append(lab)
        print((done.stdout + done.stderr)[-1500:])
print(f"\n{16 - len(failed)} of 16 solutions pass" + (f"; failed: {', '.join(failed)}" if failed else ""))
raise SystemExit(1 if failed else 0)
