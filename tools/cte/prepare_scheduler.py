"""Explicit offline dev build for scheduler_host.rs in a fresh output directory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tomllib


def identities(lock):
    return {(p["name"], p["version"], p.get("source"), p.get("checksum"))
            for p in tomllib.loads(lock.decode("utf8"))["package"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    lang = args.lang.resolve(strict=True)
    out = args.out.resolve()
    if out.is_relative_to(lang):
        parser.error("use a separate scratch directory outside auto-lang")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        parser.error("--out must be empty")
    source = Path(__file__).resolve().with_name("scheduler_host.rs")
    manifest = out / "Cargo.toml"
    packages = ["av", "av-core", "core", "source-cte", "source-query"]
    deps = [f'ace-{name} = {{ path = {json.dumps((lang / "crates" / name).as_posix())} }}'
            for name in packages]
    manifest.write_text(f"""[workspace]
[package]
name = "scheduler-host"
version = "0.1.0"
edition = "2021"

[[bin]]
name = "scheduler-host"
path = {json.dumps(source.as_posix())}

[dependencies]
serde_json = "1"
{chr(10).join(deps)}

[profile.dev]
debug = "line-tables-only"

[profile.dev.package."*"]
debug = false
""", encoding="utf8")

    # Resolve only the measurement host's closure, seeded by the language lock.
    # Invoke Cargo from the checkout for its toolchain, linker and stack settings.
    original = (lang / "Cargo.lock").read_bytes()
    lock = out / "Cargo.lock"
    lock.write_bytes(original)
    flags = ["--offline", "--manifest-path", str(manifest)]
    subprocess.run(["cargo", "tree", *flags, "--depth", "0"], cwd=lang, check=True)
    extra = identities(lock.read_bytes()) - identities(original)
    if extra != {("scheduler-host", "0.1.0", None, None)}:
        raise RuntimeError(f"unexpected dependency drift: {extra}")
    target = out / "target"
    subprocess.run(["cargo", "build", *flags, "--locked", "--target-dir", str(target),
                    "-j", "4", "--bin", "scheduler-host"], cwd=lang, check=True)
    binary = target / "debug" / ("scheduler-host.exe" if os.name == "nt" else "scheduler-host")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=lang, text=True).strip()
    print(json.dumps({"lang": str(lang), "revision": head, "binary": str(binary),
                      "sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                      "host": hashlib.sha256(source.read_bytes()).hexdigest(),
                      "lang_lock": hashlib.sha256(original).hexdigest()}))


if __name__ == "__main__":
    main()
