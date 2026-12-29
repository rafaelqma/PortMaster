"""Run inside a disposable, extracted HOME tree under qemu-arm."""
import builtins
import ctypes
import lzma
import os
import ssl
import struct
import zlib
from pathlib import Path

assert struct.calcsize("P") == 4
print("ARM32", ssl.OPENSSL_VERSION, zlib.ZLIB_VERSION, flush=True)
manager = Path.cwd()
assert manager == Path(os.environ["HM_TOOLS_DIR"]) / "PortMaster"
script = manager / "pugwash"
# The pinned script uses attribute access on __builtins__ and has no .py suffix.
gui = {"__builtins__": builtins, "__name__": "smoke", "__file__": str(script)}
exec(compile(script.read_bytes(), str(script), "exec"), gui)
assert (manager / "pylibs/resources/NotoSansTC-Regular.ttf").is_file()
assert not (manager / "pylibs.zip").exists()
assert gui["harbourmaster"].HM_PORTS_DIR == Path(os.environ["HM_PORTS_DIR"])
print("GUI imports and font extraction OK", flush=True)

# Emulate the firmware identifiers, not the GUI or the device detection code.
import harbourmaster.hardware as hw
read = hw.safe_cat


def firmware(path):
    if path == "/etc/os-release":
        return 'NAME="goodluckOS"\nID=goodluckos\nVERSION="0.0.1"\n'
    if path == "/sys/firmware/devicetree/base/compatible":
        return "allwinner,sun8i-a33\0"
    return read(path)


hw.safe_cat = firmware
assert hw.device_info()["device"] == "goodluckos-a33"
pm = gui["PortMasterGUI"]()
try:
    with gui["make_temp_directory"]() as temp:
        pm.hm = gui["HarbourMaster"]({"offline": True, "no-check": True}, temp_dir=temp)
        pm.do_loop(no_delay=True)
        print("PortMaster menu frame OK", flush=True)
finally:
    pm.quit()
