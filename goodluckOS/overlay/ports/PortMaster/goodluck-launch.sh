#!/bin/sh
set -eu

export HOME=/home/player
export XDG_DATA_HOME=/home/player/.local/share
export PORTMASTER_HOME=/home/player/ports/PortMaster
export HM_TOOLS_DIR=/home/player/ports
export HM_PORTS_DIR=/home/player/roms/ports
export HM_SCRIPTS_DIR=/home/player/roms/ports

if [ ! -f "$PORTMASTER_HOME/PortMaster.sh" ]; then
    echo "PortMaster.sh nao encontrado em $PORTMASTER_HOME" >&2
    exit 1
fi

# The portable build runs the GUI directly. The upstream Bash bootstrap
# assumes systemd, a writable tty and a collection of AArch64 helpers.
if [ -f "$PORTMASTER_HOME/python-runtime/bin/python3" ]; then
    cd "$PORTMASTER_HOME"
    exec >goodluck-launch.log 2>&1
    export PATH="$PORTMASTER_HOME/python-runtime/bin:$PATH"
    export PYSDL2_DLL_PATH=/usr/lib
    export PM_PORTABLE=1
    export SDL_GAMECONTROLLERCONFIG_FILE="$PORTMASTER_HOME/goodluck-gamecontrollerdb.txt"
    export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
    unset PYTHONHOME PYTHONPATH
    export TMPDIR=/home/player/tmp/portmaster
    mkdir -p "$HM_PORTS_DIR" "$TMPDIR"
    echo "PortMaster goodluckOS: $(uname -m)"
    exec "$PORTMASTER_HOME/python-runtime/bin/python3" ./pugwash "$@"
fi

# Keep the original bootstrap for installations without a bundled runtime.
exec "$PORTMASTER_HOME/PortMaster.sh" "$@"
