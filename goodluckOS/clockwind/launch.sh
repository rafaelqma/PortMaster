#!/bin/sh
set -eu
cd /home/player/ports/clockwind-a33
exec >clockwind.log 2>&1
export HOME=/home/player
if [ ! -f game/main.lua ] || [ ! -x love-11.5 ] || [ ! -f .prepared ]; then
    py=/home/player/ports/PortMaster/python-runtime/bin/python3
    test -r /home/player/roms/ports/clockwind/gamedata/main.lua || {
        echo "Instale Clockwind pelo PortMaster primeiro."
        exit 1
    }
    "$py" -B deps.py
    "$py" -B prepare.py
    LD_LIBRARY_PATH="$PWD" ./love-11.5 --version
    touch .prepared
fi
export XDG_DATA_HOME="$PWD/userdata" XDG_CONFIG_HOME="$PWD/userconfig"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME"
export LD_LIBRARY_PATH="$PWD${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export LOVE_GRAPHICS_USE_OPENGLES=1 SDL_OPENGL_ES_DRIVER=1
export ALSOFT_DRIVERS=alsa
export SDL_GAMECONTROLLERCONFIG_FILE=/home/player/ports/PortMaster/goodluck-gamecontrollerdb.txt
if [ "${1:-}" = test ]; then export CLOCKWIND_SMOKE=1; fi
exec ./love-11.5 ./game
