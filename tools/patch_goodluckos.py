#!/usr/bin/env python3
"""Adapt the downloaded PortMaster manager ZIP for goodluckOS paths."""
import argparse
import io
import sys
import zipfile
from pathlib import Path


def patch_entry(name, data):
    changed = False
    if name.endswith(("control.txt", "PortMaster.sh")):
        for old, new in ((b"/roms/ports/PortMaster", b"/home/player/ports/PortMaster"),
                         (b"/roms/ports", b"/home/player/roms/ports")):
            if old in data:
                data = data.replace(old, new)
                changed = True
        if name.endswith("PortMaster.sh") and b"HM_TOOLS_DIR" not in data:
            first, sep, rest = data.partition(b"\n")
            if not sep or not first.startswith(b"#!"):
                raise ValueError(f"Formato inesperado: {name}")
            env = (b"export HOME=/home/player\n"
                   b"export HM_TOOLS_DIR=/home/player/ports\n"
                   b"export HM_PORTS_DIR=/home/player/roms/ports\n"
                   b"export HM_SCRIPTS_DIR=/home/player/roms/ports\n")
            data = first + sep + env + rest
            changed = True
    return data, changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manager", type=Path)
    args = parser.parse_args()
    with zipfile.ZipFile(args.manager) as src:
        entries = src.infolist()
        names = [e.filename for e in entries]
        if not any(n.endswith("PortMaster.sh") for n in names) or not any(n.endswith("control.txt") for n in names):
            raise SystemExit("Layout do manager mudou; recusando publicar sem patch.")
        result = io.BytesIO()
        touched = []
        with zipfile.ZipFile(result, "w") as dst:
            for entry in entries:
                data = b"" if entry.is_dir() else src.read(entry.filename)
                new_data, changed = patch_entry(entry.filename, data)
                if changed:
                    touched.append(entry.filename)
                dst.writestr(entry, new_data)
    if not touched:
        raise SystemExit("Nenhum padrão reconhecido; recusando manager sem alterações.")
    args.manager.write_bytes(result.getvalue())
    print("Arquivos adaptados:\n" + "\n".join(touched))


if __name__ == "__main__":
    sys.exit(main())
