"""Check the PLAN-002 world against AGE, with explicit expected states for each step."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from copy import deepcopy
from pathlib import Path
import shutil
import subprocess
import sys

from prepare_world import FILES, ROOT, SOURCE, TITLE, compile_map, prepare
from verify_fixed import (Verifier, advance, command, compare, finish, invoke, read_json,
                          sha256, timed, write_json)

# Independent expectations for tests/world/map.json. Neither the encoder nor the
# runtime's placement checks decide which cells or balances should be observed.
INITIAL = {
    "schema": 1, "left": -2, "top": -2, "right": 18, "bottom": 18,
    "funds": 10, "count": 0, "cost": 5, "port_y": 0, "version": 0,
    "result": 0, "candidate": 0,
    "tile/32382": 22, "tile/32912": 22, "tile/33667": 0, "tile/34181": 8,
}
NW = (32639, 32640, 32895, 32896)  # (-1,-1) to (0,0)
SE = (36751, 36752, 37007, 37008)  # (15,15) to (16,16)


def cell(x, y):
    return ((y + 128) << 8) | (x + 128)


def footprint(cells, token):
    return {f"owner/{i}": token for i in cells}


def scenario(runner, project, name, steps, initial=INITIAL):
    """Each row gives the commands, result and exact state delta for one tick."""
    inputs, expected = [], []
    state = initial.copy()
    for tick, (events, result, changes) in enumerate(steps, 1):
        commands = []
        for action, arg in events:
            event = command(len(inputs) + 1, tick, action)
            if arg is not None:
                event["arg"] = arg
            inputs.append(event)
            commands.append({k: v for k, v in event.items() if k != "op"})
        state.update(changes, result=result)
        expected.append(dict(session=1, tick=tick, commands=commands, state=state.copy(),
                             command_calls=len(commands), tick_calls=1))
    fixed = runner.run(name, [*inputs, advance(len(steps))], project=project)
    compare(None, fixed["error"], "error")
    compare(expected, fixed["trace"], "trace")
    compare(state, fixed["state"], "state")
    compare(len(steps), fixed["tick"], "tick")
    compare(initial, fixed["recording"]["initial"], "initial")
    compare([dict(at=0, **c) for c in inputs], fixed["recording"]["events"], "events")
    return fixed


def check_map(project, probe, out):
    original = read_json(SOURCE)
    # A stale prepared script or an edited tilemap must fail even when its
    # simulation.initial happens to be unchanged.
    snapshot = out / "expected"
    prepare(snapshot, original)
    compare(sorted(FILES), sorted(p.relative_to(project).as_posix()
                                  for p in project.rglob("*") if p.is_file()), "files")
    for name in sorted(FILES):
        compare(sha256(snapshot / name), sha256(project / name), name)
    compare(INITIAL, read_json(project / "project.json")["simulation"]["initial"], "initial")
    for key, value in [
        ("schema", "autustry.world/2"), ("holes", [[5, 5]]), ("rocks", [[5, 5], [5, 5]]),
        ("ore", [[18, 0]]), ("size", [0, 1]), ("origin", [109, 0]), ("funds", True),
        ("facility.size", [1, 2]), ("facility.cost", 0), ("facility.east_port", [0, 1])
    ]:
        bad = deepcopy(original)
        (bad["facility"] if "." in key else bad)[key.split(".")[-1]] = value
        try:
            compile_map(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted invalid {key}={value}")
    cp = subprocess.run([probe, project], capture_output=True, text=True, timeout=8)
    (out / "map.log").write_text(cp.stdout + cp.stderr, encoding="utf-8")
    cp.check_returncode()
    compare("AGE TileMapV2 cells=484 layers=2 four_chunk_footprints=2",
            cp.stdout.strip(), "map probe")


def check_queries(run, project):
    steps = [
        ([("inspect", cell(x, y))], result, dict(tile=tile, owner=0, port=0))
        for x, y, tile, result in [
            (-2, -2, 22, 0), (16, 0, 22, 0), (17, 17, 9, 0), (5, 5, 8, 0),
            (3, 3, 0, 3), (-3, 0, 0, 2), (0, -3, 0, 2), (18, 0, 0, 2), (0, 18, 0, 2)
        ]
    ]
    steps.extend([
        ([("preview", NW[0])], 0, dict(candidate=32640)),
        ([("cancel", None)], 0, dict(candidate=0)),
        ([("preview", SE[0])], 0, dict(candidate=36752)),
        ([("preview", cell(2, 2))], 3, dict(candidate=0)),
        ([("preview", cell(4, 4))], 4, {}),
        ([("preview", cell(17, 10))], 2, {}),
        ([("inspect", cell(16, 0))], 0, dict(tile=22)),
        ([("inspect", None)], 1, dict(tile=0)),
    ])
    steps.extend(([("place", arg)], 1, {}) for arg in (None, -1, 65536, 2147483647, -2147483648))
    steps.extend(([("place", arg)], 2, {}) for arg in (0, 65535))
    scenario(run, project, "queries", steps)


def check_transactions(run, project):
    return scenario(run, project, "build", [
        ([("place", cell(2, 2))], 3, {}),   # Fourth cell is a hole.
        ([("place", cell(4, 4))], 4, {}),   # Fourth cell is a rock.
        ([("place", cell(10, 17))], 2, {}),
        ([("place", NW[0]), ("place", cell(-2, -2))], 5,
         dict(funds=5, count=1, version=1, **footprint(NW, 32640))),
        ([("inspect", NW[3])], 0, dict(tile=9, owner=32640, port=32641)),
        ([("place", SE[0])], 0, dict(funds=0, count=2, version=2, **footprint(SE, 36752))),
        ([("place", cell(8, 8))], 6, {}),
        ([("remove", NW[3])], 0, dict(funds=5, count=1, version=3, **footprint(NW, 0))),
        ([("remove", NW[0])], 7, {}),
        ([("inspect", NW[1])], 0, dict(tile=9, owner=0, port=0)),
        ([("preview", NW[0])], 0, dict(candidate=32640)),
        ([("place", NW[0])], 0, dict(funds=0, count=2, version=4, candidate=0,
                                     **footprint(NW, 32640))),
        ([("remove", SE[2]), ("place", SE[0])], 0, dict(version=6)),
        ([], 0, {}),
        ([("remove", NW[0])], 0, dict(funds=5, count=1, version=7, **footprint(NW, 0))),
        ([("preview", cell(8, 8))], 0, dict(candidate=34953)),
        ([("place", cell(2, 2))], 3, dict(candidate=0)),
        ([("place", cell(8, 8))], 0, dict(funds=0, count=2, version=8,
                                          **footprint((34952, 34953, 35208, 35209), 34953))),
    ])


def check_rejection_oracle(run, project):
    # Force an actual stray write on the VM's rejected placement path.
    bad = run.folder / "fault-project"
    shutil.copytree(project, bad)
    path = bad / "world.at"
    source = path.read_text(encoding="utf-8")
    target = "if tile == 0 {\n            return 3"
    compare(1, source.count(target), "injection site")
    path.write_bytes(source.replace(target, "if tile == 0 {\n"
                                    "            let leak = set_owner(cell, cell + 1)\n"
                                    "            return 3").encode())
    try:
        scenario(run, bad, "residue", [([("place", cell(2, 2))], 3, {})])
    except AssertionError as error:
        compare("trace[tick=1].state: unexpected fields ['owner/33410']", str(error), "residue")
        (run.folder / "detected.txt").write_text(str(error), encoding="utf-8")
        return
    raise AssertionError("undetected stray write")


def check_limits(run):
    # Row wrap would otherwise land on another valid cell in this wide map.
    alt = read_json(SOURCE)
    alt.update(origin=[-128, -128], size=[256, 3], holes=[], rocks=[], ore=[])
    alt["facility"].update(cost=4, east_port=[1, 1])
    project = run.folder / "edges"
    prepare(project, alt)
    initial = dict(schema=1, left=-128, top=-128, right=128, bottom=-125,
                   funds=10, count=0, cost=4, port_y=1, version=0, result=0, candidate=0)
    footprint_zero = (0, 1, 256, 257)
    scenario(run, project, "limits", [
        ([("place", 255)], 2, {}),
        ([("place", 0)], 0, dict(funds=6, count=1, version=1, **footprint(footprint_zero, 1))),
        ([("inspect", 257)], 0, dict(tile=9, owner=1, port=258)),
        ([("remove", 1)], 0, dict(funds=10, count=0, version=2, **footprint(footprint_zero, 0))),
    ], initial)


def export_world(studio, project, folder):
    folder.mkdir()
    staged = folder / "source"
    shutil.copytree(project, staged)
    pack = folder / "world.pck"
    recipe = write_json(folder / "export.json", [
        dict(op="export_pck", title=TITLE, platform="desktop_win64",
             entry_point="project.json", out_pck=pack.name, out_manifest="manifest.json")
    ])
    invoke(studio, ["--work-dir", staged, "--script", recipe], folder, folder)
    manifest = read_json(folder / "manifest.json")
    compare(sha256(pack), manifest["pck_sha256"], "pck hash")
    entries = manifest["entries"]
    compare(sorted(FILES), sorted(e["path"] for e in entries), "manifest")
    with pack.open("rb") as stream:
        for entry in entries:
            name = entry["path"]
            stream.seek(entry["offset"])
            compare(sha256(project / name), entry["sha256"], name)
            if stream.read(entry["size"]) != (project / name).read_bytes():
                raise AssertionError(f"unexpected PCK payload for {name}")
    staged.rename(folder / "archived-input")
    return pack


def replay(run, project, reference, packed):
    name = "pck" if packed else "replay"
    actual = run.run(name, replay=reference["recording"], project=project, packed=packed)
    for key in ("trace", "state", "session", "tick", "recording", "error"):
        compare(reference[key], actual[key], key)


def check_changed_map(run, reference):
    data = read_json(SOURCE)
    data["holes"].append([0, 0])
    project = run.folder / "changed-map"
    prepare(project, data)
    # Bind both the rendered input and the simulation to the same actual change.
    ground = read_json(project / "world.tilemap.json")["layers"][0]["cells"]
    compare(398, len(ground), "changed ground count")
    compare(False, any(t["x"] == t["y"] == 0 for t in ground), "new hole")
    before = scenario(run, project, "new-content", [([("place", NW[0])], 3, {})],
                      {**INITIAL, "tile/32896": 0})
    compare(False, reference["recording"]["content"] == before["recording"]["content"],
            "content fingerprint changed")
    failed = run.run("changed-replay", project=project, replay=reference["recording"], failure=True)
    compare(0, failed["tick"], "changed.tick")
    compare([], failed["trace"], "changed.trace")
    compare(before["recording"]["initial"], failed["state"], "changed.state")
    if "project/content/initial mismatch" not in failed["error"]["message"]:
        raise AssertionError(f"unexpected rejection: {failed['error']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("player", "studio", "project", "map-probe", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    project = args.project.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    runner = Verifier(args.player.resolve(strict=True), out)
    studio = args.studio.resolve(strict=True)
    probe = args.map_probe.resolve(strict=True)
    tools = [runner.player, studio, probe, SOURCE, ROOT / "tests/world/map_probe.rs",
             ROOT / "src/world.at", ROOT / "tools/prepare_world.py", ROOT / "tools/verify_fixed.py",
             Path(__file__)]
    times = {}
    success = False
    try:
        write_json(out / "inputs.json", dict(argv=sys.argv, python=sys.version,
                   hashes={str(p): sha256(p) for p in tools},
                   project={f: sha256(project / f) for f in sorted(FILES)}))
        timed(times, "V01.map", check_map, project, probe, out)
        timed(times, "V02.queries", check_queries, runner, project)
        timed(times, "V03.limits", check_limits, runner)
        original = timed(times, "V03.build", check_transactions, runner, project)
        timed(times, "V03.residue", check_rejection_oracle, runner, project)
        timed(times, "V04.replay", replay, runner, project, original, False)
        runner.package = timed(times, "V04.export", export_world, studio, project, out / "pack")
        timed(times, "V04.pck", replay, runner, project, original, True)
        timed(times, "V04.changed", check_changed_map, runner, original)
        success = True
    finally:
        ok = finish(times, "verify_world.py", START, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not ok:
        raise SystemExit("verify_world.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
