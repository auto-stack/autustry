"""Run the offline entity-ID CLI independently of the Auto compiler."""

from time import perf_counter

START = perf_counter()

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/cte/entity_ids.py"
SAMPLE = ROOT / "examples/cte/registry"
LOCK = SAMPLE / "ids.lock"
BASE = "4=pulse 7=old 19=alarm"

# History, new keys or proposed ledger, expected canonical text or error fragment.
# A tuple selects --add. A string selects --check.
GOOD = {
    "empty": ("", ("z", "A_1", "a"), "0=A_1 1=a 2=z"),
    "append": (BASE, ("zeta", "echo"), BASE + " 20=echo 21=zeta"),
    "history-order": ("19=alarm 4=pulse 7=old", ("echo", "zeta"), BASE + " 20=echo 21=zeta"),
    "unchanged": (BASE, "19=alarm 7=old 4=pulse", BASE),
    "batch": (BASE, "21=zeta 19=alarm 20=echo 4=pulse 7=old", BASE + " 20=echo 21=zeta"),
    "next-batch": (BASE + " 20=zeta", BASE + " 20=zeta 21=echo", BASE + " 20=zeta 21=echo"),
    "limit": ("254=a", ("z" * 123,), "254=a 255=" + "z" * 123),
    "last": ("255=z", "255=z", "255=z"),
}
BAD = {
    "drop-retired": (BASE, "4=pulse 19=alarm", "lost or reassigned"),
    "rename": (BASE, "4=pulse 7=new 19=alarm", "lost or reassigned"),
    "rebind": (BASE, "19=pulse 7=old 4=alarm", "lost or reassigned"),
    "hole": (BASE, BASE + " 5=new", "historical maximum"),
    "gap": (BASE, BASE + " 21=new", "historical maximum"),
    "order": (BASE, BASE + " 20=zeta 21=echo", "ASCII key order"),
    "id-conflict": (BASE, BASE + " 4=new", "duplicate ID"),
    "key-conflict": (BASE, BASE + " 20=old", "duplicate ID"),
    "broken-history": ("0=a 1=a", ("b",), "duplicate ID"),
    "existing": (BASE, ("old",), "reserved key"),
    "repeat": (BASE, ("new", "new"), "reserved key"),
    "exhausted": ("255=z", ("next",), "space exhausted"),
    "overflow": ("254=z", ("first", "second"), "space exhausted"),
    "id-bound": (BASE, BASE + " 256=new", "invalid id=key"),
    "leading-zero": ("04=pulse", ("b",), "invalid id=key"),
    "alias": (BASE, ("my-alias",), "reserved key"),
    "key-bound": (BASE, ("b" * 124,), "reserved key"),
    "invalid-first": ("1=_hidden", ("b",), "invalid id=key"),
    "oversize": (" " * 33025, ("b",), "ledger too large"),
}
CASES = ("source", *GOOD, *BAD)


def exercise(name, directory):
    if name == "source":
        declaration = (SAMPLE / "a_registry.at").read_text(encoding="utf-8")
        entries = re.findall(r'#\[ct_registry\("Slot",\s*"([^"]*)"', declaration)
        if entries != [BASE] or LOCK.read_text(encoding="ascii").strip() != BASE:
            raise AssertionError("Slot ledger and ids.lock must agree")
        history, change, expected = BASE, entries[0], BASE
    else:
        history, change, expected = (BAD if name in BAD else GOOD)[name]

    previous = directory / "history"
    previous.write_bytes(history.encode("ascii"))
    args = [sys.executable, "-B", str(TOOL), "--history", str(previous)]
    if isinstance(change, tuple):
        args.extend(["--add", *change])
    else:
        proposed = directory / "candidate"
        proposed.write_bytes(change.encode("ascii"))
        args.extend(["--check", str(proposed)])
    before = {p.name: p.read_bytes() for p in directory.iterdir()}
    run = subprocess.run(args, cwd=directory, capture_output=True, text=True, timeout=9)
    if name in BAD:
        ok = run.returncode == 2 and not run.stdout and expected in run.stderr
    else:
        ok = run.returncode == 0 and run.stdout == expected + "\n" and not run.stderr
    if not ok:
        raise AssertionError((name, expected, run.returncode, run.stdout, run.stderr))
    if before != {p.name: p.read_bytes() for p in directory.iterdir()}:
        raise AssertionError("ledger tool wrote to disk")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    start = START
    for case in ((args.case,) if args.case else CASES):
        with tempfile.TemporaryDirectory(prefix="autustry-ledger-") as folder:
            ready = perf_counter()
            exercise(case, Path(folder))
            checked = perf_counter()
        end = perf_counter()
        print(json.dumps(dict(case=case, prep=ready-start, checks=checked-ready,
                              cleanup=end-checked, total=end-start)))
        if end - start > 10:
            raise AssertionError(f"{case} over 10 seconds")
        start = perf_counter()
