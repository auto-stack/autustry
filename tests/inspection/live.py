"""Verify startup handoff and navigation inside the inspection player's own HWND."""
from time import perf_counter

START = perf_counter()

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "client"))
from window_probe import Player, check_trace, remaining, require

TITLE = "Autustry Inspection"
AMBER, MINT = (254, 177, 87), (82, 222, 200)


class Inspector(Player):
    def owns_client(self):
        return self.proc.poll() is None and self.named(TITLE) == self.hwnd

    def exercise(self):
        self.wait(self.owns_client, "inspector on original loading HWND")
        self.client = self.size()
        print("client", self.client, flush=True)
        self.check("onset", 689, 44, AMBER)
        self.check("layers", 60, 161, MINT)
        self.check("onset bar", 445, 300, (58, 72, 85))
        self.click(400, 144)
        self.check("sprites", 414, 161, MINT)
        self.click(850, 28)
        self.check("aegis", 902, 44, AMBER)
        self.check("aegis art bar", 445, 249, AMBER)
        self.click(241, 144)
        self.check("regions", 240, 161, MINT)
        self.check("map region", 268, 345, (206, 166, 240))
        self.click(95, 144)
        self.check("aegis layer bar", 445, 300, MINT)
        self.click(690, 28)
        self.check("onset bar", 445, 300, (58, 72, 85))
        self.close(TITLE)


def run(args, root):
    report = root / "loading.json"
    source = ["--pck", args.pck] if args.pck else ["--project", args.project]
    cmd = [args.player, "--window", "--staged-loading", *source, "--loading-report", report]
    prepared = perf_counter()
    with (root / "output.log").open("w+b") as log:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            win = Inspector(proc)
            win.exercise()
            proc.wait(timeout=remaining())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=.8)
        log.seek(0)
        require(proc.returncode == 0, log.read()[-800:])
    check_trace("external", json.loads(report.read_bytes()), [], win.client)
    return prepared


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    path = lambda s: Path(s).resolve(strict=True)
    parser.add_argument("--player", type=path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pck", type=path)
    group.add_argument("--project", type=path)
    with tempfile.TemporaryDirectory(prefix="inspection-window-") as temp:
        prepared = run(parser.parse_args(), Path(temp))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(prep=prepared-START, exercise=checked-prepared,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "window check exceeded 10 seconds")
