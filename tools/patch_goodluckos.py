#!/usr/bin/env python3
"""Patch the downloaded PortMaster manager archive for goodluckOS paths.

The script fails closed when upstream changes the expected manager files or
layout. It does not rewrite any game-port archives.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

def patch_text(name: str, data: bytes, release_repo: str) -> tuple[bytes, bool]:
    changed = False
    if name.endswith("PortMaster.sh"):
        # The manager lives under /home/player/ports; installed ports live in
        # /home/player/roms/ports. Keep those two roots distinct.
        replacements = (
            (b'/roms/ports/PortMaster', b'/home/player/ports/PortMaster'),
            (b'toolsfolderloc="/roms/ports"', b'toolsfolderloc="/home/player/ports"'),
        )
        for old, new in replacements:
            if old in data:
                data = data.replace(old, new)
                changed = True

        if b"HM_TOOLS_DIR" not in data:
            first_line, separator, remainder = data.partition(b"\n")
            if not separator or not first_line.startswith(b"#!"):
                raise ValueError(f"unexpected launcher format: {name}")
            env = (b"export HOME=/home/player\n"
                   b"export HM_TOOLS_DIR=/home/player/ports\n"
                   b"export HM_PORTS_DIR=/home/player/roms/ports\n"
                   b"export HM_SCRIPTS_DIR=/home/player/roms/ports\n")
            data = first_line + separator + env + remainder
            changed = True

    elif name.endswith("control.txt"):
        marker = b'if [ -d "/PortMaster/" ]; then'
        goodluck = (b'if [ -d "/home/player/ports/PortMaster/" ]; then\n'
                    b'  controlfolder="/home/player/ports/PortMaster"\n'
                    b'elif [ -d "/PortMaster/" ]; then')
        if goodluck not in data:
            if data.count(marker) != 1:
                raise ValueError(f"unexpected control-folder detection: {name}")
            data = data.replace(marker, goodluck, 1)
            changed = True

    elif name.endswith("pugwash"):
        release_url = f"https://github.com/{release_repo}/releases/latest/download/".encode()
        upstream_urls = (
            b"https://github.com/PortsMaster/PortMaster-GUI/releases/latest/download/",
            b"https://github.com/PortsMaster/PortMaster-Releases/releases/latest/download/",
        )
        for old in upstream_urls:
            if data.count(old) != 1:
                raise ValueError(f"unexpected release channel URL in {name}")
            data = data.replace(old, release_url, 1)
            changed = True

    return data, changed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manager", type=Path, help="downloaded upstream PortMaster.zip")
    parser.add_argument("--release-repo", required=True, help="owner/repository that will host the patched release")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.release_repo):
        parser.error("release repository must be in owner/repository form")
    if not args.manager.is_file():
        parser.error(f"manager archive not found: {args.manager}")

    with zipfile.ZipFile(args.manager, "r") as src:
        entries = src.infolist()
        names = {entry.filename for entry in entries}
        scripts = [n for n in names if n.endswith("PortMaster.sh")]
        controls = [n for n in names if n.endswith("control.txt")]
        pugwashes = [n for n in names if n.endswith("pugwash")]
        if len(scripts) != 1 or len(controls) != 1 or len(pugwashes) != 1:
            raise SystemExit("Upstream manager layout changed: expected one PortMaster.sh, control.txt, and pugwash; refusing to publish an unpatched manager.")
        out = io.BytesIO()
        touched: list[str] = []
        with zipfile.ZipFile(out, "w") as dst:
            dst.comment = src.comment
            for entry in entries:
                data = src.read(entry.filename) if not entry.is_dir() else b""
                updated, changed = patch_text(entry.filename, data, args.release_repo)
                if changed:
                    touched.append(entry.filename)
                dst.writestr(entry, updated)

    if not touched:
        raise SystemExit("No recognized path or launcher pattern was found; refusing to publish an unmodified manager.")
    args.manager.write_bytes(out.getvalue())
    with zipfile.ZipFile(args.manager, "r") as check:
        patched = {name: check.read(name) for name in scripts + controls + pugwashes}
    if (b"/home/player/ports/PortMaster" not in patched[scripts[0]] or
            b"/home/player/ports/PortMaster" not in patched[controls[0]] or
            b'toolsfolderloc="/home/player/ports"' not in patched[scripts[0]] or
            patched[pugwashes[0]].count(f"https://github.com/{args.release_repo}/releases/latest/download/".encode()) != 2):
        raise SystemExit("Post-patch validation failed; refusing to publish the manager.")
    print("Patched manager files:")
    print("\n".join(f" - {name}" for name in touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())

