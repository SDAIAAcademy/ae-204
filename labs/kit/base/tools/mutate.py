"""A small mutation tester: change the code a little, run the tests, see who notices.

    uv run python tools/mutate.py src/booking/pricing.py --tests tests/test_pricing.py

For every place it knows how to change (a comparison, an arithmetic operator, a whole
number, and/or, min/max) it writes the changed module, runs the tests and restores the
file. A mutant the tests fail on is KILLED; one they pass on SURVIVED: that behaviour
is not tested. The run is deterministic: the same file gives the same mutants in the
same order. mutmut and Cosmic Ray do the same job with more operators.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import copy
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

COMPARE = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
BINARY = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult}
SYMBOL = {
    ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!=",
    ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.FloorDiv: "//", ast.And: "and", ast.Or: "or",
}
CALLS = {"min": "max", "max": "min"}


def sites(tree: ast.AST) -> list[tuple[int, str, int, int]]:
    """Every place that can be mutated: (position in the walk, kind, operator index, line)."""
    found: list[tuple[int, str, int, int]] = []
    for position, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare):
            for index, op in enumerate(node.ops):
                if type(op) in COMPARE:
                    found.append((position, "compare", index, node.lineno))
        elif isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            found.append((position, "binary", 0, node.lineno))
        elif isinstance(node, ast.BoolOp):
            found.append((position, "bool", 0, node.lineno))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            found.append((position, "number", 0, node.lineno))
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in CALLS:
            found.append((position, "call", 0, node.lineno))
    return sorted(found, key=lambda site: (site[3], site[0], site[2]))


def mutate(tree: ast.Module, site: tuple[int, str, int, int]) -> tuple[ast.Module, str]:
    """A copy of the tree with one site changed, and a description of the change."""
    position, kind, index, _ = site
    changed = copy.deepcopy(tree)
    node = list(ast.walk(changed))[position]
    if isinstance(node, ast.Compare):
        old = type(node.ops[index])
        node.ops[index] = COMPARE[old]()
        return changed, f"{SYMBOL[old]} became {SYMBOL[COMPARE[old]]}"
    if isinstance(node, ast.BinOp):
        old_op = type(node.op)
        node.op = BINARY[old_op]()
        return changed, f"{SYMBOL[old_op]} became {SYMBOL[BINARY[old_op]]}"
    if isinstance(node, ast.BoolOp):
        old_bool = type(node.op)
        node.op = ast.Or() if old_bool is ast.And else ast.And()
        return changed, f"{SYMBOL[old_bool]} became {SYMBOL[type(node.op)]}"
    if isinstance(node, ast.Constant) and type(node.value) is int:
        old_value = node.value
        node.value = old_value + 1
        return changed, f"{old_value} became {old_value + 1}"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        old_name = node.func.id
        node.func.id = CALLS[old_name]
        return changed, f"{old_name}() became {CALLS[old_name]}()"
    raise LookupError(f"nothing to mutate at walk position {position} ({kind})")


def tests_pass(tests: list[str], isolated: bool = False) -> bool:
    """Run the tests once. In the same process by default, which is fast; --isolated starts a new one."""
    options = ["-x", "-q", "-p", "no:cacheprovider", *tests]
    if isolated:
        return subprocess.run([sys.executable, "-m", "pytest", *options], capture_output=True).returncode == 0
    import pytest

    here = str(Path.cwd())
    for name, module in list(sys.modules.items()):
        origin = getattr(module, "__file__", None) or ""
        if origin.startswith(here) and ".venv" not in origin and name != "__main__":
            del sys.modules[name]  # so the next run imports the changed file
    importlib.invalidate_caches()
    with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        return int(pytest.main(options)) == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("module", type=Path, help="the file to mutate")
    parser.add_argument("--tests", nargs="+", required=True, help="the test files that should notice")
    parser.add_argument("--isolated", action="store_true", help="a new process per mutant: slower, safer")
    parser.add_argument("--report", type=Path, default=Path(".mutate/report.json"))
    args = parser.parse_args()
    sys.dont_write_bytecode = True  # a stale cache file must never hide a mutant

    original = args.module.read_text(encoding="utf-8")
    source_lines = original.splitlines()
    tree = ast.parse(original)
    if not tests_pass(args.tests, args.isolated):
        print("The tests fail before any mutation. Fix them first.")
        return 2

    results = []
    try:
        for number, site in enumerate(sites(tree), start=1):
            mutant, change = mutate(tree, site)
            args.module.write_text(ast.unparse(mutant) + "\n", encoding="utf-8", newline="\n")
            survived = tests_pass(args.tests, args.isolated)
            results.append({"id": number, "line": site[3], "change": change, "survived": survived})
            print("S" if survived else ".", end="", flush=True)
    finally:
        args.module.write_text(original, encoding="utf-8", newline="\n")
    print()

    killed = sum(1 for r in results if not r["survived"])
    total = len(results)
    print(f"{args.module}: {total} mutants, {killed} killed, {total - killed} survived")
    print(f"mutation score: {killed / total:.0%}" if total else "nothing to mutate")
    for r in results:
        if r["survived"]:
            print(f"  SURVIVED #{r['id']:<3} line {r['line']:<4} {r['change']:<22} | {source_lines[r['line'] - 1].strip()}")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({"module": str(args.module), "total": total, "killed": killed, "mutants": results}, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
