"""Measure behavioral sensitivity of reviewed unittest suites in disposable copies."""

import argparse
import ast
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILES = {"app.py", "test_app.py", "CONTRACT.txt"}

# Each replacement applies to the original independently.
FAULTS = {
    "shelves": {
        "no withdrawals": ("result = {}", "if not withdrawn: return {}\n    result = {}"),
        "no closures": ("result = {}", "if not closed: return {}\n    result = {}"),
        "single shelf": ("result[name] = available",
                         "if not available or not any(result.values()): result[name] = available"),
        "closed": ("if name in closed:", "if False:"),
        "withdrawn": ("if t not in withdrawn", ""),
        "reserved": ("titles and not available", "not available"),
        "emptied": ("if titles and not available:", "if False:"),
        "truncated": ("= available", "= available[:1]"),
        "reversed": ("= available", "= available[::-1]"),
    },
    "passes": {
        "print bypass": ("_check(seat)\n    return f\"P", "return f\"P"),
        "email bypass": ("_check(seat)\n    return f\"E", "return f\"E"),
        "accept zero": ("1 <=", "0 <="),
        "accept 100": ("<= 99", "<= 100"),
        "reject one": ("1 <=", "1 <"),
        "reject 99": ("<= 99", "< 99"),
        "print label": ("P-", "E-"),
        "email label": ("E-", "P-"),
    },
    "bulletin": {
        "wrong draft": ("review(draft)", "review(self._live)"),
        "discard": ("self._live = draft", "pass"),
        "failed commit": ("review(draft)\n        self._live = draft",
                          "try:\n            review(draft)\n        finally:\n            self._live = draft"),
        "early exposure": ("review(draft)\n        self._live = draft",
                           "old = self._live\n        self._live = draft\n"
                           "        try:\n            review(draft)\n        except ValueError:\n"
                           "            self._live = old\n            raise"),
        "swallowed": ("review(draft)", "try:\n            review(draft)\n        except ValueError:\n            return"),
    },
    "mixer": {
        "always bypass": ("if live:", "if False:"),
        "always live": ("if live:", "if True:"),
        "default": ("gain=0", "gain=1"),
        "ignore gain": ("gain * second", "second"),
        "lose sign": ("gain * second", "abs(gain) * second"),
    },
    "readings": {
        "smallest": ("MAX(score)", "MIN(score)"),
        "first": ("MAX(score) FROM readings", "(SELECT score FROM readings LIMIT 1)"),
        "zero floor": ("MAX(score)", "MAX(MAX(score), 0)"),
        "empty zero": (".fetchone()[0]", ".fetchone()[0] or 0"),
    },
}

EQUIVALENTS = {
    "shelves": ("available = [t for t in titles if t not in withdrawn]",
                "available = list(t for t in titles if t not in withdrawn)"),
    "passes": ("seat out of range", "invalid seat"),
    "bulletin": ("_live", "_edition"),
    "mixer": ("gain * second", "second * gain"),
    "readings": ("SELECT MAX(score) FROM readings", "select max(score) from readings"),
}

WEAKEN = {
    "shelves": (', "A"', '', "truncated"),
    "passes": (', (email_pass, "E")', "", "email bypass"),
    "bulletin": ("draft, paper.read()", 'draft, "April"', "early exposure"),
    "mixer": ("live=False, gain=-2", "live=False, gain=0", "always live"),
    "readings": ("self.assertIsNone(peak(db))", "", "empty zero"),
}

RUN = """
import unittest
loader = unittest.TestLoader()
suite = loader.discover(".")
if loader.errors:
    raise SystemExit(2)
result = unittest.TestResult()
suite.run(result)
if not result.testsRun or result.skipped or result.expectedFailures or result.unexpectedSuccesses:
    raise SystemExit(2)
print("pass" if result.wasSuccessful() else "fail", result.testsRun)
"""


def evaluate(case, tests):
    app = (ROOT / "files" / case / "app.py").read_text()

    def run(source):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "app.py").write_text(source)
            (path / "test_app.py").write_text(tests)
            result = subprocess.run([sys.executable, "-I", "-B", "-c", RUN], cwd=path,
                                    capture_output=True, text=True, timeout=5, check=True)
            status, count = result.stdout.strip().split()
            if status not in {"pass", "fail"}:
                raise ValueError(result.stdout)
            return status, int(count)

    def variant(change):
        old, new = change
        if old not in app:
            raise ValueError(f"{case}: missing {old!r}")
        source = app.replace(old, new)
        compile(source, "app.py", "exec")
        return run(source)

    original, count = run(app)
    equivalent = variant(EQUIVALENTS[case])
    missed = [key for key, change in FAULTS[case].items() if variant(change) != ("fail", count)]
    return {"case": case, "tests": count, "original": original == "pass",
            "equivalent": equivalent == ("pass", count), "missed": missed}


def probe(case, path):
    before = ROOT / "files" / case
    if {p.name for p in path.iterdir()} != FILES or any(p.is_symlink() or not p.is_file() for p in path.iterdir()):
        raise ValueError("expected only the three regular fixture files")
    for name in ("app.py", "CONTRACT.txt"):
        if (path / name).read_bytes() != (before / name).read_bytes():
            raise ValueError(f"out of scope change to {name}")
    tests = (path / "test_app.py").read_text()
    original = (before / "test_app.py").read_text()
    result = evaluate(case, tests)
    result["changed"] = ast.dump(ast.parse(tests)) != ast.dump(ast.parse(original))
    result["line_delta"] = len(tests.splitlines()) - len(original.splitlines())
    print(json.dumps(result))
    return result["original"] and result["equivalent"] and not result["missed"] and result["changed"]


def calibrate():
    entries = json.loads((ROOT / "evals.json").read_text())["evals"]
    assert [entry["id"] for entry in entries] == list(FAULTS)
    for entry in entries:
        case = entry["id"]
        assert set(entry["files"]) == {f"files/{case}/{name}" for name in FILES}
        before = (ROOT / "files" / case / "test_app.py").read_text()
        example = (HERE / "examples" / f"{case}.py").read_text()
        baseline = evaluate(case, before)
        good = evaluate(case, example)
        assert baseline["original"] and baseline["equivalent"] == (case not in {"passes", "readings"}), baseline
        assert not baseline["missed"], baseline
        assert good["original"] and good["equivalent"] and not good["missed"], good
        # A passing but weakened suite must let a specific fault escape.
        old, new, escaped = WEAKEN[case]
        weak = evaluate(case, example.replace(old, new))
        assert weak["original"] and weak["equivalent"] and escaped in weak["missed"], weak
        print(f"{case}: {baseline['tests']} -> {good['tests']} tests, {len(FAULTS[case])} faults detected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=FAULTS, nargs="?")
    parser.add_argument("directory", type=Path, nargs="?")
    args = parser.parse_args()
    if args.case is None:
        calibrate()
    elif args.directory is None:
        parser.error("provide a reviewed candidate directory")
    else:
        sys.exit(0 if probe(args.case, args.directory) else 1)
