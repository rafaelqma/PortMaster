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

exec /bin/sh "$PORTMASTER_HOME/PortMaster.sh" "$@"
