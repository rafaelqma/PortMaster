"""Generate goodluckOS entries only for recognized, self-contained game layouts."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import traceback
import zipfile

HOME = Path('/home/player')
PM = HOME / 'ports/PortMaster'
PORTS = HOME / 'roms/ports'
APPS = HOME / '.local/share/applications'
STATE = HOME / '.local/share/pm-games'
MARK = '# PortMaster goodluckOS generated v1\n'


def identify(folder, info):
    if not info.get('attr', {}).get('rtr'):
        return
    scripts = [PORTS / n for n in info['items']
               if n.endswith('.sh') and Path(n).name == n]
    if len(scripts) != 1 or not scripts[0].is_file():
        return
    script = scripts[0].read_text(errors='replace')
    if 'love_11.5' in script and 'LOVE_RUN' in script:
        candidates = [p for base in (folder, folder / 'gamedata') if base.is_dir()
                      for p in base.glob('*.love') if p.is_file()]
        if not candidates:
            candidates = [base for base in (folder, folder / 'gamedata')
                          if (base / 'main.lua').is_file()]
        if len(candidates) == 1:
            return 'love', candidates[0]
    if 'retroarch' in script and '_libretro.so' in script:
        cores = []
        for path in folder.glob('*_libretro.so*'):
            if not path.is_file() or not path.name.endswith(('.armhf', '.so')):
                continue
            with path.open('rb') as stream:
                header = stream.read(20)
            if header[:6] == b'\x7fELF\x01\x01' and header[16:20] == b'\x03\x00\x28\x00':
                cores.append(path)
        # Only launch standalone cores. Do not guess which ROM to pass.
        if len(cores) == 1 and any(re.search(r'-L\s+\S*_libretro\.so\S*\s*$', line)
                                   for line in script.splitlines() if not line.strip().startswith('#')):
            return 'retro', cores[0]


def games():
    for file in PORTS.glob('*/*.port.json'):
        try:
            info = json.loads(file.read_text())
            folder = file.parent
            if folder.is_symlink() or any(c in folder.name for c in '\r\n'):
                continue
            result = identify(folder, info)
            if not result:
                continue
            kind, data = result
            if not data.resolve().is_relative_to(folder.resolve()):
                continue
            key = hashlib.sha256(folder.name.encode()).hexdigest()[:20]
            title = ' '.join(info['attr']['title'].split())
            yield key, (title, folder, kind, data)
        except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
            print(file, exc)


def atomic(path, content):
    tmp = path.with_suffix(path.suffix + '.new')
    tmp.write_text(content)
    tmp.replace(path)


def sync():
    if not PORTS.is_dir():
        return
    APPS.mkdir(parents=True, exist_ok=True)
    manual = set()
    old = {}
    for file in APPS.glob('*.puppy'):
        text = file.read_text(errors='replace')
        if file.name.startswith('pm-game-') and text.startswith(MARK):
            old[file] = text
        else:
            manual.update(line[5:].strip().casefold() for line in text.splitlines()
                          if line.startswith('NAME='))
    for key, (title, folder, kind, data) in games():
        if title.casefold() in manual:
            continue
        entry = APPS / ('pm-game-' + key + '.puppy')
        if entry.exists() and entry not in old:
            continue
        art = next((folder / n for n in ('cover.png', 'cover.jpg', 'screenshot.png',
                    'screenshot.jpg', 'icon.png') if (folder / n).is_file()), None)
        cmd = f'{PM}/python-runtime/bin/python3 -B {PM}/goodluck_games.py {key}'
        content = MARK + f'[ENTRY]\nCATEGORY=Games\nNAME={title}\n'
        if art:
            content += f'ICON={art}\n'
        content += f'COMMAND={cmd}\n'
        if old.pop(entry, None) != content:
            atomic(entry, content)
            print('Games:', title, kind)
    for entry in old:
        entry.unlink()


def refresh():
    try:
        sync()
    except Exception:
        traceback.print_exc()


def controls(folder):
    keys = dict(a='space', b='lshift', x='x', y='y', start='return', back='escape',
                up='up', down='down', left='left', right='right', l1='q', r1='e')
    for file in sorted(folder.glob('*.gptk'))[:1]:
        for line in file.read_text(errors='replace').splitlines():
            name, _, value = line.lower().partition('=')
            name, value = name.strip(), value.strip()
            if name in ('w', 's') and value in ('up', 'down'):
                name, value = value, name
            if name in keys and re.fullmatch('[a-z0-9]+', value):
                keys[name] = {'shift':'lshift','esc':'escape','enter':'return'}.get(value, value)
    order = ['b','a','x','y','l1','r1','l1','r1','back','start','','','','up','down','left','right']
    return 'local mapped = {' + ','.join(json.dumps(keys.get(k,'')) for k in order) + '}\n'


def prepare_love(folder, data, state):
    # Repack locally with a gamepad adapter. Leave the installed files untouched.
    dest = state / 'adapted.love'
    stamp = state / 'stamp'
    inputs = [data, folder / (folder.name + '.port.json'), PM / 'goodluck_pad.lua',
              Path(__file__), *folder.glob('*.gptk')]
    signature = repr([(str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in inputs if p.exists()])
    if dest.exists() and stamp.exists() and stamp.read_text() == signature:
        return dest
    tmp = state / 'building.zip'
    found = False
    def copy(out, name, source):
        nonlocal found
        path = Path(name)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError(name)
        if path.as_posix() == 'main.lua':
            found = True
            name = 'pm_original.lua'
        with out.open(name, 'w') as target:
            shutil.copyfileobj(source, target, 65536)
    try:
        with zipfile.ZipFile(tmp, 'w') as out:
            if data.is_dir():
                for path in data.rglob('*'):
                    if path.is_file() and path.resolve().is_relative_to(data.resolve()):
                        with path.open('rb') as source:
                            copy(out, path.relative_to(data).as_posix(), source)
            else:
                with zipfile.ZipFile(data) as archive:
                    for member in archive.infolist():
                        if not member.is_dir():
                            with archive.open(member) as source:
                                copy(out, member.filename, source)
            if not found:
                raise ValueError('Missing main.lua')
            out.writestr('main.lua', controls(folder) + (PM / 'goodluck_pad.lua').read_text())
        tmp.replace(dest)
        atomic(stamp, signature)
    finally:
        tmp.unlink(missing_ok=True)
    return dest


def launch(key):
    title, folder, kind, data = dict(games())[key]
    state = STATE / key
    state.mkdir(exist_ok=True, parents=True)
    os.environ['HOME'] = str(HOME)
    with (state / 'launch.log').open('w') as log:
        os.dup2(log.fileno(), 1)
        os.dup2(log.fileno(), 2)
    print(title, kind, data, flush=True)
    if kind == 'retro':
        cfg = state / 'controls.cfg'
        atomic(cfg, 'input_enable_hotkey_btn = "8"\ninput_exit_emulator_btn = "9"\n'
                    'quit_press_twice = "false"\nconfig_save_on_exit = "false"\n')
        os.chdir(folder)
        os.execv('/usr/bin/retroarch', ['retroarch','--verbose','--appendconfig',str(cfg),'-L',str(data)])
    runtime = HOME / 'ports/clockwind-a33'
    if not (runtime / 'love-11.5').exists():
        runtime = HOME / 'ports/love-11.5-armhf'
        subprocess.run([sys.executable, '-B', str(PM / 'goodluck_deps.py')], check=True)
    game = prepare_love(folder, data, state)
    os.chdir(state)
    os.environ.update(LD_LIBRARY_PATH=str(runtime), SDL_OPENGL_ES_DRIVER='1',
                      LOVE_GRAPHICS_USE_OPENGLES='1', ALSOFT_DRIVERS='alsa',
                      SDL_GAMECONTROLLERCONFIG_FILE=str(PM / 'goodluck-gamecontrollerdb.txt'),
                      XDG_CONFIG_HOME=str(state), XDG_DATA_HOME=str(state))
    os.execv(runtime / 'love-11.5', ['love-11.5',str(game)])


if __name__ == '__main__':
    if sys.argv[1:] == ['sync']:
        sync()
    else:
        launch(sys.argv[1])
