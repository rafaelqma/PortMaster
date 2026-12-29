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
                   b"export PATH=/home/player/ports/PortMaster/python-runtime/bin:$PATH\n"
                   b"export HM_TOOLS_DIR=/home/player/ports\n"
                   b"export HM_PORTS_DIR=/home/player/roms/ports\n"
                   b"export HM_SCRIPTS_DIR=/home/player/roms/ports\n")
            data = first_line + separator + env + remainder
            changed = True

        tty_marker = (
            b'CUR_TTY=/dev/tty0\n'
            b'\n'
            b'cd "$controlfolder"\n'
            b'\n'
            b'export TERM=linux\n'
            b'$ESUDO chmod 666 $CUR_TTY'
        )
        goodluck_tty = (
            b'if [ "${ID:-}" = "goodluckos" ]; then\n'
            b'  CUR_TTY=/dev/null\n'
            b'else\n'
            b'  CUR_TTY=/dev/tty0\n'
            b'  $ESUDO chmod 666 "$CUR_TTY"\n'
            b'fi\n'
            b'\n'
            b'cd "$controlfolder"\n'
            b'\n'
            b'export TERM=linux'
        )
        if b'CUR_TTY=/dev/null' not in data:
            if data.count(tty_marker) != 1:
                raise ValueError(f"unexpected terminal setup: {name}")
            data = data.replace(tty_marker, goodluck_tty, 1)
            changed = True

        for old_command, new_command in (
            (b'$ESUDO systemctl restart oga_events &',
             b'if command -v systemctl >/dev/null 2>&1; then $ESUDO systemctl restart oga_events & fi'),
            (b'$ESUDO systemctl restart emustation',
             b'if command -v systemctl >/dev/null 2>&1; then $ESUDO systemctl restart emustation; fi'),
            (b'$ESUDO systemctl restart emulationstation',
             b'if command -v systemctl >/dev/null 2>&1; then $ESUDO systemctl restart emulationstation; fi'),
        ):
            if data.count(old_command) != 1:
                raise ValueError(f"unexpected systemctl call in {name}")
            data = data.replace(old_command, new_command, 1)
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

        device_marker = (
            b'else\n'
            b'      DEVICE="${1}"\n'
            b'      param_device="${2}"\n'
            b'fi\n'
            b'  export SDL_GAMECONTROLLERCONFIG_FILE="/tmp/gamecontrollerdb.txt"'
        )
        goodluck_device = (
            b'elif [ "${ID:-}" = "goodluckos" ]; then\n'
            b'      DEVICE="1900c621474133362d4d422047616d00"\n'
            b'      ANALOGSTICKS=2\n'
            b'      param_device=""\n'
            b'else\n'
            b'      DEVICE="${1}"\n'
            b'      param_device="${2}"\n'
            b'fi\n'
            b'  export SDL_GAMECONTROLLERCONFIG_FILE="/tmp/gamecontrollerdb.txt"'
        )
        if b'DEVICE="1900c621474133362d4d422047616d00"' not in data:
            if data.count(device_marker) != 1:
                raise ValueError(f"unexpected controller detection block: {name}")
            data = data.replace(device_marker, goodluck_device, 1)
            changed = True

        db_marker = (
            b'SDLDBUSERFILE="${HOME}/.config/SDL-GameControllerDB/gamecontrollerdb.txt"\n'
            b'[ ! -f "${SDLDBUSERFILE}" ] && SDLDBUSERFILE="${controlfolder}/gamecontrollerdb.txt"'
        )
        goodluck_db = (
            b'if [ "${ID:-}" = "goodluckos" ] && [ -f "${controlfolder}/goodluck-gamecontrollerdb.txt" ]; then\n'
            b'  SDLDBUSERFILE="${controlfolder}/goodluck-gamecontrollerdb.txt"\n'
            b'else\n'
            b'  SDLDBUSERFILE="${HOME}/.config/SDL-GameControllerDB/gamecontrollerdb.txt"\n'
            b'  [ ! -f "${SDLDBUSERFILE}" ] && SDLDBUSERFILE="${controlfolder}/gamecontrollerdb.txt"\n'
            b'fi'
        )
        if b'goodluck-gamecontrollerdb.txt' not in data:
            if data.count(db_marker) != 1:
                raise ValueError(f"unexpected controller database selection: {name}")
            data = data.replace(db_marker, goodluck_db, 1)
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

    elif name.endswith("harbourmaster/hardware.py"):
        profile_marker = b"    # Default\n    'default':"
        goodluck_profile = (
            b"    # goodluckOS GA36-MB A33; conservative capabilities until hardware testing.\n"
            b"    'goodluckos-a33': {'resolution': (640, 480), 'analogsticks': 2, 'cpu': 'a33', 'capabilities': []},\n\n"
        )
        if data.count(profile_marker) != 1:
            raise ValueError(f"unexpected hardware profile table: {name}")
        data = data.replace(profile_marker, goodluck_profile + profile_marker, 1)

        device_marker = b"    info = new_device_info()\n\n    if override_device is not None:"
        goodluck_device = (
            b"    info = new_device_info()\n"
            b"    if override_device is None and info.get('name', '').casefold() == 'goodluckos':\n"
            b"        compatible = safe_cat('/sys/firmware/devicetree/base/compatible').casefold()\n"
            b"        if 'sun8i-a33' in compatible:\n"
            b"            info['device'] = 'goodluckos-a33'\n\n"
            b"    if override_device is not None:"
        )
        if data.count(device_marker) != 1:
            raise ValueError(f"unexpected hardware detection function: {name}")
        data = data.replace(device_marker, goodluck_device, 1)

        memory_marker = b"    info['capabilities'].extend(mem_limits())"
        memory_fix = (
            b"    memory_capabilities = mem_limits()\n"
            b"    if info['device'] == 'goodluckos-a33':\n"
            b"        # Do not round 512 MB of physical RAM up to the 1 GB tier.\n"
            b"        memory_capabilities = [cap for cap in memory_capabilities if cap != '1gb']\n"
            b"        memory_capabilities.append('512mb')\n"
            b"    info['capabilities'].extend(memory_capabilities)"
        )
        if data.count(memory_marker) != 1:
            raise ValueError(f"unexpected memory capability handling: {name}")
        data = data.replace(memory_marker, memory_fix, 1)
        changed = True

    return data, changed


def fix_install(data):
    start = data.index(b"        # logger.debug(port_info)", data.index(b"    def _install_port("))
    end = data.index(b"    def check_runtime(", start)
    data = data[:start] + b"""        from goodluck_games import refresh
        refresh()
        raw = port_info['attr'].get('runtime')
        values = raw if isinstance(raw, list) else [raw]
        runtimes = dict.fromkeys(r for r in values if isinstance(r, str) and r not in ("", "None"))
        failed = []
        for runtime in runtimes:
            self.callback.progress(None, None, None)
            if self.check_runtime(runtime, in_install=True) != 0:
                failed.append(runtime)
        if failed:
            self.callback.message_box(_("Port {download_name!r} installed sucessfully, but {runtime_name!r} failed to install!!\\n\\nEither reinstall to try again, or check the wiki for help.").format(
                download_name=port_nice_name, runtime_name=", ".join(failed)))
        else:
            self.callback.message_box(_("Port {download_name!r} installed successfully.").format(download_name=port_nice_name))

        return 0

""" + data[end:]
    marker = b'        self.callback.message_box(_("Successfully uninstalled {port_name}")'
    if data.count(marker) != 1:
        raise ValueError("Unexpected uninstall hook")
    data = data.replace(marker, b"        from goodluck_games import refresh\n        refresh()\n" + marker)
    compile(data, "harbour.py", "exec")
    return data


def patch_python_library(data: bytes, release_repo: str) -> tuple[bytes, list[str]]:
    with zipfile.ZipFile(io.BytesIO(data), "r") as src:
        entries = src.infolist()
        hardware = [entry.filename for entry in entries
                    if entry.filename.endswith("harbourmaster/hardware.py")]
        if len(hardware) != 1:
            raise ValueError("upstream pylibs.zip must contain one harbourmaster/hardware.py")
        out = io.BytesIO()
        touched: list[str] = []
        with zipfile.ZipFile(out, "w") as dst:
            dst.comment = src.comment
            for entry in entries:
                content = src.read(entry.filename) if not entry.is_dir() else b""
                if entry.filename.endswith("harbourmaster/harbour.py"):
                    content = fix_install(content)
                    touched.append(entry.filename)
                if entry.filename == hardware[0]:
                    content, changed = patch_text(entry.filename, content, release_repo)
                    if changed:
                        touched.append(entry.filename)
                dst.writestr(entry, content)
    if not touched:
        raise ValueError("A33 hardware patch was not applied to pylibs.zip")
    return out.getvalue(), touched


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
        libraries = [n for n in names if n.endswith("pylibs.zip")]
        if (len(scripts) != 1 or len(controls) != 1 or len(pugwashes) != 1 or
                len(libraries) != 1):
            raise SystemExit("Upstream manager layout changed: expected one PortMaster.sh, control.txt, pugwash, and pylibs.zip; refusing to publish an unpatched manager.")
        out = io.BytesIO()
        touched: list[str] = []
        with zipfile.ZipFile(out, "w") as dst:
            dst.comment = src.comment
            for entry in entries:
                data = src.read(entry.filename) if not entry.is_dir() else b""
                if entry.filename == libraries[0]:
                    updated, library_touched = patch_python_library(data, args.release_repo)
                    touched.extend(f"{entry.filename}:{name}" for name in library_touched)
                else:
                    updated, changed = patch_text(entry.filename, data, args.release_repo)
                    if changed:
                        touched.append(entry.filename)
                dst.writestr(entry, updated)

    if not touched:
        raise SystemExit("No recognized path or launcher pattern was found; refusing to publish an unmodified manager.")
    args.manager.write_bytes(out.getvalue())
    with zipfile.ZipFile(args.manager, "r") as check:
        patched = {name: check.read(name) for name in scripts + controls + pugwashes}
        with zipfile.ZipFile(io.BytesIO(check.read(libraries[0])), "r") as lib:
            hardware_files = [name for name in lib.namelist()
                              if name.endswith("harbourmaster/hardware.py")]
            if len(hardware_files) != 1:
                raise SystemExit("Post-patch validation failed: expected one hardware module inside pylibs.zip.")
            hardware = lib.read(hardware_files[0])
    if (b"/home/player/ports/PortMaster" not in patched[scripts[0]] or
            b"/home/player/ports/PortMaster" not in patched[controls[0]] or
            b'toolsfolderloc="/home/player/ports"' not in patched[scripts[0]] or
            b'CUR_TTY=/dev/null' not in patched[scripts[0]] or
            b'command -v systemctl' not in patched[scripts[0]] or
            patched[pugwashes[0]].count(f"https://github.com/{args.release_repo}/releases/latest/download/".encode()) != 2 or
            b"'goodluckos-a33'" not in hardware or
            b"'sun8i-a33' in compatible" not in hardware or
            b"memory_capabilities.append('512mb')" not in hardware or
            b"memory_capabilities if cap != '1gb'" not in hardware or
            b'DEVICE="1900c621474133362d4d422047616d00"' not in patched[controls[0]] or
            b'goodluck-gamecontrollerdb.txt' not in patched[controls[0]]):
        raise SystemExit("Post-patch validation failed; refusing to publish the manager.")
    print("Patched manager files:")
    print("\n".join(f" - {name}" for name in touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())

