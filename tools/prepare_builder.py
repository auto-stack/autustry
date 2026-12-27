"""Prepare the Breakwater builder with the camera demo's terrain and atlas."""
import argparse
import json
from pathlib import Path
import shutil

from prepare_camera import create as create_camera
from prepare_world import ROOT

# command, label, atlas x, side, funds, alloy
# The one-based position is the kind returned by tool_kind in src/builder.at.
TOOLS = (
    ("drill", "Drill", 416, 2, 5, 2),
    ("belt", "Belt", 288, 1, 2, 0),
    ("depot", "Depot", 448, 2, 12, 4),
)


def create(out):
    create_camera(out)
    project_file = out / "project.json"
    project = json.loads(project_file.read_text(encoding="utf-8"))
    project.update(title="Autustry / Breakwater Builder", viewport=[1024, 704])
    project["camera"].update(left=-2, top=-2, width=29.09091, height=20)

    simulation = project["simulation"]
    initial = simulation["initial"]
    for key in ("cost", "port_y", "candidate"):
        del initial[key]
    initial.update(funds=100, alloy=24)
    tools = []
    for kind, (command, label, x, side, funds, alloy) in enumerate(TOOLS, start=1):
        tools.append(dict(command=command, label=label, rect=[x, 0, 32, 32]))
        initial[f"size/{kind}"] = side
        initial[f"cost/{kind}"] = funds
        initial[f"alloy_cost/{kind}"] = alloy

    simulation["commands"] = [tool["command"] for tool in tools] + ["remove"]
    simulation["world_input"].update(
        command="drill", footprint=[2, 2],
        builder=dict(tools=tools, remove_command="remove"))
    shutil.copyfile(ROOT / "src/builder.at", out / "world.at")
    project_file.write_bytes((json.dumps(project, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", required=True, type=Path, help="new AGE project directory")
    args = cli.parse_args()
    create(args.out)
    print(args.out.resolve())
