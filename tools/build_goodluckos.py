#!/usr/bin/env python3
"""Build an ARMv7 hard-float PortMaster HOME overlay for goodluckOS."""
import argparse
import hashlib
import io
import arm32_ui
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = (ROOT / "PMGUI_RELEASE.txt").read_text().strip()
MANAGER_URL = f"https://github.com/PortsMaster/PortMaster-GUI/releases/download/{RELEASE}/PortMaster.zip"
MANAGER_SHA256 = "b7a221c8a580a173bc6eb9bb7ec9ec2f616f2bfa37c0f95c127347954120aa11"
PYTHON_URL = (
    "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/"
    "cpython-3.11.18%2B20261215-armv7-unknown-linux-gnueabihf-install_only_stripped.tar.gz"
)
PYTHON_SHA256 = "5e06b0814fe58e176ada96220ae17f099fc30b6761b9c979ab37d849697a77be"
PM = "ports/PortMaster/"
RUNTIME = PM + "python-runtime/"


def fetch(path, url, digest):
    if not path.exists():
        with urllib.request.urlopen(url, timeout=90) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {url}")
        path.write_bytes(data)
    elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path}; check the pinned release")


def write_file(out, name, data, executable=False):
    # Fixed metadata also works when the builder runs on Windows.
    info = zipfile.ZipInfo(name)
    info.create_system = 3
    info.external_attr = (0o100755 if executable else 0o100644) << 16
    out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)


def add_python(out, archive):
    # HOME is FAT. Store the interpreter itself as python3, never a symlink.
    with tarfile.open(archive, "r:gz") as runtime:
        for member in runtime:
            if not member.isfile():
                continue
            name = member.name.removeprefix("python/")
            if name == "bin/python3.11":
                name = "bin/python3"
            elif not name.startswith("lib/python3.11/") or "/site-packages/" in name:
                continue
            data = runtime.extractfile(member).read()
            if data.startswith(b"\x7fELF"):
                if (data[4:6] != b"\x01\x01" or data[18:20] != b"\x28\x00"
                        or not int.from_bytes(data[36:40], "little") & 0x400):
                    raise ValueError(f"Expected ARM32 hard-float: {name}")
            write_file(out, RUNTIME + name, data, name == "bin/python3")


def tune_scroll(source):
    changes = [
        ('        events = self.events\n        events.handle_events()',
         '        frame_start = time.monotonic()\n        events = self.events\n        events.handle_events()'),
        ('            sdl2.SDL_Delay(30)',
         '''            # Include frame work in the budget instead of sleeping another 30 ms.
            remaining = 25 - int((time.monotonic() - frame_start) * 1000)
            if remaining > 0:
                sdl2.SDL_Delay(remaining)'''),
        ('        self.set_data("port_info.image", str(self.get_port_image(port_name)))',
         '''        # Only decode the preview when the selection has settled.
        self._preview = (time.monotonic() + 0.14, port_name)'''),
        ('        if port_name is None:\n            self.set_data("port_info.name", "NOTHING")',
         '''        if port_name is None:
            self._preview = None
            self.set_data("port_info.name", "NOTHING")'''),
        ('        ## Check for any keys changed in our template system.',
         '''        preview = getattr(self, "_preview", None)
        if preview and time.monotonic() >= preview[0]:
            self._preview = None
            self.set_data("port_info.image", str(self.get_port_image(preview[1])))
        ## Check for any keys changed in our template system.'''),
        ('        self.clean()\n\n    def create_screenshot',
         '''        self.clean()
        self.trim_previews()

    def trim_previews(self):
        # Keep theme assets and drop only old catalog references. SDL textures
        # still in use by an active region must outlive their cache entry.
        manager = self.images
        kept = 0
        for key in manager.cache[:]:
            if "/config/images_" not in str(key):
                continue
            kept += 1
            if kept > 4:
                manager.cache.remove(key)
                manager.images.pop(key, None)
                manager.textures.pop(key, None)

    def create_screenshot'''),
    ]
    for old, new in changes:
        if source.count(old) != 1:
            raise ValueError(old)
        source = source.replace(old, new)
    return source


def portable_gui(source):
    # SDL chooses an accelerated renderer when available and can fall back
    # to software. A generic manager update would discard the ARM32 changes.
    for old, new in (
        (b"flags=sdl2.SDL_RENDERER_ACCELERATED", b"flags=0"),
        (b"if not harbourmaster.HM_TESTING and not config['no-check']:",
         b"if not os.environ.get('PM_PORTABLE') and not harbourmaster.HM_TESTING and not config['no-check']:"),
    ):
        if source.count(old) != 1:
            raise ValueError(f"Unexpected pugwash layout: {old!r}")
        source = source.replace(old, new)
    start = source.index(b"        runtime = port_info['attr']['runtime']\n", source.index(b"    def set_port_info("))
    end = source.index(b"        if want_install_size and ", start)
    source = source[:start] + b"""        # Older catalogs used a single string. New ones list zero or more runtimes.
        raw = port_info['attr'].get('runtime')
        values = raw if isinstance(raw, list) else [raw]
        runtimes = list(dict.fromkeys(r for r in values if isinstance(r, str) and r not in ("", "None")))
        missing = [r for r in runtimes if not (self.hm.libs_dir / r).is_file()]
        names = []
        for runtime in runtimes:
            try:
                names.append(harbourmaster.runtime_nicename(runtime))
            except IndexError:
                names.append(runtime)
        self.set_data("port_info.runtime", ", ".join(names))
        status = _("Missing") if missing else _("Installed")
        self.set_data("port_info.runtime_status", status if runtimes else _("N/A"))

        # The bundled size helper also assumes a single runtime path.
        size = self.hm.port_download_size(port_name, check_runtime=False)
        size += sum(self.hm.port_download_size(r, check_runtime=False) for r in missing)
        self.set_data("port_info.download_size", harbourmaster.nice_size(size))
""" + source[end:]
    source = tune_scroll(source.decode()).encode()
    compile(source, "pugwash", "exec")
    return source


def build(manager, runtime, dest):
    overlay = ROOT / "goodluckOS" / "overlay"
    with zipfile.ZipFile(dest, "w") as out, zipfile.ZipFile(manager) as src:
        for entry in src.infolist():
            if entry.is_dir():
                continue
            data = src.read(entry)
            if data.startswith(b"\x7fELF"):
                # The upstream native tools and shared libraries are AArch64.
                continue
            if entry.filename == "PortMaster/pugwash":
                data = arm32_ui.patch("pugwash", portable_gui(data))
            elif entry.filename == "PortMaster/pylibs.zip":
                buffer = io.BytesIO()
                with zipfile.ZipFile(io.BytesIO(data)) as libs, zipfile.ZipFile(buffer, "w") as dst:
                    for member in libs.infolist():
                        content = libs.read(member)
                        if member.filename in ("pylibs/harbourmaster/harbour.py", "pylibs/pugscene.py", "pylibs/pySDL2gui.py"):
                            content = arm32_ui.patch(Path(member.filename).name, content)
                        dst.writestr(member, content)
                data = buffer.getvalue()
            write_file(out, "ports/" + entry.filename, data,
                       entry.filename.endswith((".sh", "/pugwash", "/harbourmaster")))
        for path in sorted(overlay.rglob("*")):
            if path.is_file():
                write_file(out, path.relative_to(overlay).as_posix(),
                           path.read_bytes().replace(b"\r\n", b"\n"), path.suffix == ".sh")
        deps = (ROOT / "goodluckOS/clockwind/deps.py").read_bytes()
        write_file(out, PM + "goodluck_deps.py", deps.replace(b"ports/clockwind-a33", b"ports/love-11.5-armhf"), False)
        add_python(out, runtime)
    with zipfile.ZipFile(dest) as check:
        names = check.namelist()
        if len(names) != len({name.casefold() for name in names}) or check.testzip():
            raise ValueError("Duplicate or corrupt files in the overlay")
        for name in (PM + "pugwash", PM + "pylibs.zip", PM + "goodluck-launch.sh",
                     RUNTIME + "lib/python3.11/LICENSE.txt", RUNTIME + "bin/python3"):
            check.getinfo(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--release-repo", required=True)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    manager = args.cache / "PortMaster.zip"
    runtime = args.cache / "arm-python.tar.gz"
    fetch(manager, MANAGER_URL, MANAGER_SHA256)
    fetch(runtime, PYTHON_URL, PYTHON_SHA256)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        patched = Path(tmp) / "manager.zip"
        shutil.copyfile(manager, patched)
        subprocess.run([sys.executable, str(ROOT / "tools/patch_goodluckos.py"),
                        str(patched), "--release-repo", args.release_repo], check=True)
        result = Path(tmp) / "HOME.zip"
        build(patched, runtime, result)
        result.replace(args.output)
    print(hashlib.sha256(args.output.read_bytes()).hexdigest(), args.output)


if __name__ == "__main__":
    main()
