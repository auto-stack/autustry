"""Check transient ghosts, the fixed commit boundary, and isolated PCK replay."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from pathlib import Path
import shutil
import sys

from prepare_camera import create
from prepare_world import FILES
from verify_fixed import (Verifier, advance, command, compare, finish, invoke, read_json,
                          sha256, timed, write_json)


def pointer(kind, **extra):
    return dict(op="world_pointer", event=dict(kind=kind, **extra))


def capture(label):
    return dict(op="capture", label=label)


def check_frames(runner, project):
    # The test deliberately holds the mouse down across simulation ticks.
    stroke = [pointer("move", position=[260, 340]), pointer("left_down"),
              pointer("move", position=[500, 340])]
    actions = [capture("start"), *stroke, advance(2), capture("preview"),
               pointer("cancel"), pointer("left_up"), advance(1), capture("cancelled"),
               *stroke, pointer("left_up"), capture("queued"), advance(1), capture("built")]
    result = runner.run("frames", actions, project=project)
    folder = runner.folder / "frames"
    report = read_json(folder / "report.json")
    captures = report["captures"]
    compare(["start", "preview", "cancelled", "queued", "built"],
            [c["label"] for c in captures], "captures")
    for shot in captures:
        compare(sha256(folder / (shot["label"] + ".png")), shot["sha256"], shot["label"])
    before, preview, cancelled, queued, built = [c["sha256"] for c in captures]
    compare(before, cancelled, "cancel restores original scene")
    compare(before, queued, "release does not publish until next tick")
    compare(3, len({before, preview, built}), "distinct preview and committed sprites")
    base = captures[0]["total_quads_drawn"]
    compare([0, 4, 0, 0, 4], [c["total_quads_drawn"] - base for c in captures],
            "exactly one sprite per anchor")
    compare([0] * 4, [c["rebuilt_chunks_delta"] for c in captures[1:]], "unchanged terrain")
    initial = read_json(project / "project.json")["simulation"]["initial"]
    events = [dict(command(n, 4, "place"), at=3, arg=arg)
              for n, arg in enumerate((34950, 34952, 34954, 34956), 1)]
    compare(events, result["recording"]["events"], "only one released stroke")
    compare(4, len(result["trace"]), "ticks")
    for row in result["trace"][:3]:
        compare(initial, row["state"], "uncommitted state")
        compare([], row["commands"], "uncommitted commands")
    expected = dict(initial, funds=80, count=4, version=4)
    for event in events:
        anchor = event["arg"]
        for offset in (0, 1, 256, 257):
            expected[f"owner/{anchor + offset}"] = anchor + 1
    compare(expected, result["state"], "published state")
    compare(None, result["error"], "simulation error")
    return result


def check_pack(runner, studio, project, reference):
    folder = runner.folder / "export"
    folder.mkdir()
    staged = folder / "project"
    shutil.copytree(project, staged)
    package = folder / "camera.pck"
    script = write_json(folder / "pack.json", [
        dict(op="export_pck", title=read_json(project / "project.json")["title"],
             platform="desktop_win64", entry_point="project.json",
             out_pck=package.name, out_manifest="manifest.json")])
    invoke(studio, ["--work-dir", staged, "--script", script], folder, folder)
    manifest = read_json(folder / "manifest.json")
    compare(sorted(FILES), sorted(e["path"] for e in manifest["entries"]), "package files")
    compare(sha256(package), manifest["pck_sha256"], "package")
    for entry in manifest["entries"]:
        compare(sha256(project / entry["path"]), entry["sha256"], entry["path"])
    staged.rename(folder / "source-archived")
    runner.package = package
    replay = runner.run("packed", replay=reference["recording"], packed=True)
    for field in ("state", "trace", "recording", "tick", "error"):
        compare(reference[field], replay[field], "packed." + field)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("player", "studio", "project", "out"):
        cli.add_argument("--" + name, required=True, type=Path)
    args = cli.parse_args()
    player = args.player.resolve(strict=True)
    studio = args.studio.resolve(strict=True)
    project = args.project.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    times = {}
    success = False
    try:
        baseline = out / "baseline"
        create(baseline)
        for name in sorted(FILES):
            compare(sha256(baseline / name), sha256(project / name), name)
        write_json(out / "inputs.json", dict(argv=sys.argv, player=sha256(player),
                   studio=sha256(studio), project={f: sha256(project / f) for f in sorted(FILES)}))
        runner = Verifier(player, out)
        reference = timed(times, "V03.frames", check_frames, runner, project)
        timed(times, "V03.pck", check_pack, runner, studio, project, reference)
        success = True
    finally:
        ok = finish(times, "verify_camera.py", START, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not ok:
        raise SystemExit("verify_camera.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
