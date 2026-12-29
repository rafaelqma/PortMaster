from pathlib import Path
import os,shutil
os.chdir('/home/player/ports/clockwind-a33')
src=Path('/home/player/roms/ports/clockwind/gamedata')
assert (src/'main.lua').is_file()
shutil.copytree(src,'game',copy_function=shutil.copyfile,dirs_exist_ok=True)
main=(src/'main.lua').read_text()
assert 'love.window.setMode(WINWIDTH*s, WINHEIGHT*s,' in main
main=main.replace('love.window.setMode(WINWIDTH*s, WINHEIGHT*s,','love.window.setMode(640, 480,')
main=main.replace('love.graphics.draw(canvas, 0, 0, 0, love.graphics.getWidth()/WINWIDTH, love.graphics.getHeight()/WINHEIGHT)','love.graphics.draw(canvas, 0, 60, 0, 2, 2)')
Path('game/main.lua').write_text(main+'\n'+Path('gamepad.lua').read_text())
print('Clockwind ready')
