"""Verify AGE fixed-step recordings with a separate integer oracle (PLAN-001).

Run with an explicitly prepared player. Use --case v02 or --case v06.fault-on
for a subset. --pack adds V07 and its explicit Studio export before playback.
No build tools are invoked. Each run preserves its own evidence directory.
"""
from time import perf_counter_ns

START_NS = perf_counter_ns()

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PROBE = Path(__file__).resolve().parents[1] / "tests" / "fixed-step"
FILES = {"project.json", "probe.at", "probe.tilemap.json", "tileset.json", "hud.json", "probe.png"}
LIMIT_NS = 10_000_000_000


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def stage_probe(path, sandbox=True, fault=False, fault_q=4):
    """Copy only the six fixture assets. Inject an actual AutoVM trap for V06."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    if any(path.iterdir()):
        raise ValueError(f"Expected an empty probe directory: {path}")
    for name in FILES:
        shutil.copyfile(PROBE / name, path / name)
    project = read_json(path / "project.json")
    if project["sandbox_scripts"] != sandbox:
        project["sandbox_scripts"] = sandbox
        write_json(path / "project.json", project)
    if fault:
        script = path / "probe.at"
        source = script.read_text(encoding="utf-8")
        marker = "    let next = q + 1"
        if source.count(marker) != 1:
            raise ValueError("Cannot locate the fixed tick update in probe.at")
        # On tick 3, sub4 changed q from 8 to 4 (or q=2 without commands). Trap
        # before publication and before any later tick attempts to execute.
        trap = """    if ctx.contains("fixed_tick=3;") {
        let bad = state.set_i32(me, "q", 1 / (q - FAULT_Q))
        return ""
    }
"""
        trap = trap.replace("FAULT_Q", str(int(fault_q)))
        script.write_text(source.replace(marker, trap + marker), encoding="utf-8")
    return path


def command(seq, tick, action, session=1):
    return {"op": "queue_command", "session": session, "seq": seq,
            "target_tick": tick, "action": action}


def advance(steps):
    return {"op": "advance_ticks", "steps": steps}


INPUT = [command(1, 3, "sub4"), command(2, 1, "add2"), command(3, 1, "triple")]
BATCHES = {"bulk": [600], "single": [1] * 600, "split": [0, 1, 4, 595]}
REJECTIONS = {
    "late": (command(4, 1, "add2"), "target_tick"),
    "duplicate": (command(3, 2, "add2"), "seq"),
    "unknown": (command(4, 2, "missing"), "unknown action"),
    "stale": (command(1, 1, "add2"), "stale session"),
}


def oracle(steps, swapped=False):
    # Explicit order and closed-form q, independent of the host queue and VM.
    # (0+2)*3+1 = 7, or 0*3+2+1 = 3. The deferred subtraction is at tick 3.
    first = 3 if swapped else 7
    actions = ["triple", "add2"] if swapped else ["add2", "triple"]
    expected = {
        1: [dict(session=1, seq=i, target_tick=1, action=a) for i, a in enumerate(actions, 2)],
        3: [dict(session=1, seq=1, target_tick=3, action="sub4")],
    }
    trace = []
    for tick in range(1, steps + 1):
        commands = expected.get(tick, [])
        q = first + tick - 1 - (4 if tick >= 3 else 0)
        trace.append(dict(session=1, tick=tick, commands=commands, command_calls=len(commands),
                          tick_calls=1, state={"q": q}))
    return trace


def compare(expected, actual, field):
    """Stop at the first differing tick and field, including type or missing keys."""
    if type(expected) is type(actual):
        if isinstance(expected, dict):
            for key in sorted(expected):
                if key not in actual:
                    raise AssertionError(f"{field}.{key}: missing")
                compare(expected[key], actual[key], f"{field}.{key}")
            extra = actual.keys() - expected.keys()
            if extra:
                raise AssertionError(f"{field}: unexpected fields {sorted(extra)}")
            return
        if isinstance(expected, list):
            for i, (left, right) in enumerate(zip(expected, actual)):
                where = f"tick={i + 1}" if field == "trace" else str(i)
                compare(left, right, f"{field}[{where}]")
            compare(len(expected), len(actual), f"{field}.length")
            return
        if expected == actual:
            return
    raise AssertionError(f"{field}: expected {expected!r}, got {actual!r}")


def check_fixed(fixed, steps, *, swapped=False, error=False, session=1):
    trace = oracle(steps, swapped)
    compare(trace, fixed["trace"], "trace")
    compare(session, fixed["session"], "session")
    compare(steps, fixed["tick"], "tick")
    compare(trace[-1]["state"] if trace else {}, fixed["state"], "state")
    if error:
        message = fixed["error"]["message"]
        if not isinstance(message, str) or not message.strip():
            raise AssertionError("missing fixed.error.message")
        return message

    compare(None, fixed["error"], "error")
    compare(False, fixed["paused"], "paused")
    record = fixed["recording"]
    compare(1, record["version"], "version")
    compare("fixed_v1", record["mode"], "mode")
    compare({}, record["initial"], "initial")
    compare(steps, record["stop_tick"], "stop_tick")
    for key in ("project", "content"):
        if not isinstance(record[key], str) or not record[key]:
            raise AssertionError(f"recording.{key} is empty")
    commands = swapped_input() if swapped else INPUT
    compare([dict(at=0, **cmd) for cmd in commands], record["events"], "events")


def swapped_input():
    return [INPUT[0], command(2, 1, "triple"), command(3, 1, "add2")]


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def invoke(exe, args, folder, cwd, failure=False):
    report = folder / "report.json"
    cmd = [str(x) for x in [exe, *args, "--out-dir", folder, "--report", report]]
    write_json(folder / "command.json", {"argv": cmd, "cwd": str(cwd)})
    with (folder / "stdout.log").open("wb") as out, (folder / "stderr.log").open("wb") as err:
        cp = subprocess.run(cmd, cwd=cwd, stdout=out, stderr=err, timeout=30)
    (folder / "exit.txt").write_text(str(cp.returncode), encoding="ascii")
    if (cp.returncode != 0) != failure or not report.is_file():
        tail = (folder / "stderr.log").read_text(encoding="utf-8", errors="replace")[-1000:]
        raise AssertionError(f"{exe.name} returned {cp.returncode}, report={report.exists()}\n{tail}")
    return read_json(report)


def export_probe(studio, folder):
    folder.mkdir()
    pack = folder / "probe.pck"
    script = write_json(folder / "pack.json", [
        {"op": "export_pck", "title": "Autustry Fixed Probe", "platform": "desktop_win64",
         "entry_point": "project.json", "out_pck": pack.name, "out_manifest": "manifest.json"}
    ])
    staged = stage_probe(folder / "source")
    invoke(studio, ["--work-dir", staged, "--script", script], folder, folder)
    entries = read_json(folder / "manifest.json")["entries"]
    compare(sorted(FILES), sorted(e["path"] if isinstance(e, dict) else e for e in entries),
            "manifest")
    # The exact source path used by the packer no longer exists at replay time.
    staged.rename(folder / "archived-input")
    return pack


class Verifier:
    def __init__(self, player, folder):
        self.player = player
        self.folder = folder
        self.package = None
        self.reference = None

    def run(self, name, actions=None, *, replay=None, project=PROBE, packed=False, failure=False):
        folder = self.folder / name
        folder.mkdir()
        if replay is None:
            flag, payload = "--script", actions
        else:
            flag, payload = "--replay", replay
        request = write_json(folder / "input.json", payload)
        if packed:
            # Neither input nor output is placed alongside the isolated executable.
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                isolated = Path(tmp)
                exe = Path(shutil.copyfile(self.player, isolated / self.player.name))
                pck = Path(shutil.copyfile(self.package, isolated / self.package.name))
                report = invoke(exe, ["--pck", pck, flag, request], folder, isolated, failure)
        else:
            report = invoke(self.player, ["--project", project, flag, request], folder, folder, failure)
        fixed = report["fixed"]
        if not failure:
            write_json(folder / "recording.json", fixed["recording"])
        return fixed

    def check(self, name):
        group, case = name.split(".")
        if group in ("v02", "v07"):
            packed = group == "v07"
            if case == "zero":
                check_fixed(self.run(name, [*INPUT, advance(0)], packed=packed), 0)
                return
            if case == "wrong-content":
                record = dict(self.reference["recording"])
                content = record["content"]
                record["content"] = ("0" if content[0] != "0" else "1") + content[1:]
                fixed = self.run(name, replay=record, packed=True, failure=True)
                message = check_fixed(fixed, 0, error=True)
                if "content" not in message.lower():
                    raise AssertionError(f"wrong content rejection: {message}")
                return
            if case == "replay":
                fixed = self.run(name, replay=self.reference["recording"], packed=packed)
            else:
                actions = [*INPUT, *map(advance, BATCHES[case])]
                fixed = self.run(name, actions, packed=packed)
            check_fixed(fixed, 600)
            if name == "v02.bulk":
                self.reference = fixed
            elif self.reference is not None:
                compare(self.reference["trace"], fixed["trace"], "trace")
                compare(self.reference["recording"], fixed["recording"], "recording")

        elif group == "v04":
            if case == "swapped":
                fixed = self.run(name, [*swapped_input(), advance(600)])
                check_fixed(fixed, 600, swapped=True)
                # First compare q alone: a payload swap also changes the command fields.
                wanted = [{"q": f["state"]["q"]} for f in oracle(600)]
                got = [{"q": f["state"]["q"]} for f in fixed["trace"]]
                try:
                    compare(wanted, got, "trace")
                except AssertionError as exc:
                    compare("trace[tick=1].q: expected 7, got 3", str(exc), "first difference")
                    print(str(exc))
                    return
                raise AssertionError("swapping commands did not change q")
            bad, reason = REJECTIONS[case]
            stale = case == "stale"
            prefix = [{"op": "reset_session"}] if stale else [*INPUT, advance(1)]
            fixed = self.run(name, [*prefix, bad, advance(2)], failure=True)
            message = check_fixed(fixed, 0 if stale else 1, session=2 if stale else 1, error=True)
            if reason not in message.lower():
                raise AssertionError(f"expected {reason!r} in {message!r}")
            for key in ("session", "seq", "target_tick", "action"):
                if not re.search(rf"\b{key}\W+{bad[key]}\b", message):
                    raise AssertionError(f"missing {key}={bad[key]} in {message!r}")

        elif group == "v06":
            fault = case.startswith("fault")
            project = stage_probe(self.folder / f"{name}-source", sandbox=case.endswith("-on"),
                                  fault=fault)
            fixed = self.run(name, [*INPUT, advance(4)], project=project, failure=fault)
            message = check_fixed(fixed, 2 if fault else 4, error=fault)
            if fault:
                err = fixed["error"]
                compare(3, err["tick"], "error.tick")
                compare("Probe", err["node"], "error.node")
                compare("on_fixed_tick", err["hook"], "error.hook")
                compare({"q": 4}, err["staged"], "error.staged")
                if not re.search(r"div(?:ision)?[- ]?by[- ]?zero", message, re.I):
                    raise AssertionError(f"expected AutoVM division by zero, got {message!r}")


CASES = [
    "v02.bulk", "v02.single", "v02.split", "v02.zero", "v02.replay",
    "v04.late", "v04.duplicate", "v04.unknown", "v04.stale", "v04.swapped",
    "v06.control-on", "v06.control-off", "v06.fault-on", "v06.fault-off",
    "v07.bulk", "v07.single", "v07.split", "v07.zero", "v07.replay", "v07.wrong-content",
]


def finish(times, name, start, status):
    elapsed = perf_counter_ns() - start
    if elapsed > LIMIT_NS and status == "PASS":
        status = "SLOW"
    times[name] = {"elapsed_ns": elapsed, "status": status}
    print(f"{name:20} {status:8} {elapsed / 1e9:.9f} s", flush=True)
    return status == "PASS"


def timed(times, name, fn, *args):
    start = perf_counter_ns()
    try:
        result = fn(*args)
    except BaseException:
        finish(times, name, start, "FAIL")
        raise
    if not finish(times, name, start, "PASS"):
        raise RuntimeError(f"{name} exceeded 10.000 seconds")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True, help="prepared age-2d-window executable")
    parser.add_argument("--studio", type=Path, help="prepared age-2d-studio executable for --pack")
    parser.add_argument("--pack", action="store_true", help="include Studio export and isolated PCK cases")
    parser.add_argument("--case", action="append", choices=["v02", "v04", "v06", "v07", *CASES],
                        help="run a group or an individual case, repeatable")
    parser.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()),
                        help="parent of a new evidence directory")
    args = parser.parse_args()
    groups = args.case or (["v02", "v04", "v06", "v07"] if args.pack else ["v02", "v04", "v06"])
    cases = [name for name in CASES if name in groups or name[:3] in groups]
    pack = any(name.startswith("v07.") for name in cases)
    if pack and not (args.pack and args.studio):
        parser.error("V07 requires --pack and --studio")
    if (pack or "v02.replay" in cases) and "v02.bulk" not in cases:
        cases.insert(0, "v02.bulk")  # Always use the recording from this invocation.

    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="fixed-step-", dir=args.out)).resolve()
    print(f"Evidence: {folder}", flush=True)
    times = {name: {"status": "NOT_RUN"} for name in cases}
    success = False
    try:
        runner = Verifier(args.player.resolve(strict=True), folder)
        identity = {"argv": sys.argv, "python": sys.version, "cases": cases,
                    "player": str(runner.player), "player_sha256": sha256(runner.player),
                    "source_sha256": {name: sha256(PROBE / name) for name in sorted(FILES)}}
        if pack:
            studio = args.studio.resolve(strict=True)
            identity.update(studio=str(studio), studio_sha256=sha256(studio))
            runner.package = timed(times, "prepare.pack", export_probe, studio, folder / "prepare")
            identity["pck_sha256"] = sha256(runner.package)
        write_json(folder / "inputs.json", identity)
        for name in cases:
            timed(times, name, runner.check, name)
        success = True
    finally:
        passed = finish(times, "verify_fixed.py", START_NS, "PASS" if success else "FAIL")
        write_json(folder / "timings.json", times)
    if not passed:
        raise SystemExit("verify_fixed.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
