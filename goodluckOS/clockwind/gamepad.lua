-- Clockwind adapter for the GA36-MB. Keep the game's own input settings.
io.stdout:setvbuf("no")
local keys = {
  [1]="action", [2]="jump", [3]="timetoggle", [4]="jump",
  [5]="timeleft", [6]="timeright", [7]="timeleft", [8]="timeright",
  [9]="escape", [10]="return", [14]="up", [15]="down", [16]="left", [17]="right"
}
local down = {}
local isDown = love.keyboard.isDown
function love.keyboard.isDown(...)
  for i=1,select("#",...) do
    local key=select(i,...)
    if down[key] then return true end
  end
  return isDown(...)
end
local held = {}
function love.joystickpressed(j,b)
  if (b==9 and held[10]) or (b==10 and held[9]) then love.event.quit(); return end
  local k=keys[b]
  if not k or held[b] then return end
  k=(controls and controls[k]) or k
  held[b]=k
  down[k]=(down[k] or 0)+1
  if down[k]==1 then love.keypressed(k,k,false) end
end
function love.joystickreleased(j,b)
  local k=held[b]
  if not k then return end
  held[b]=nil
  if down[k]>1 then down[k]=down[k]-1; return end
  down[k]=nil
  love.keyreleased(k,k)
end
local origLoad,origUpdate=love.load,love.update
local last,elapsed=nil,0
local test=os.getenv("CLOCKWIND_SMOKE")
function love.load(...)
  origLoad(...)
  print("Renderer",love.graphics.getRendererInfo())
  print("Gamepads",#love.joystick.getJoysticks())
end
function love.update(dt)
  elapsed=elapsed+dt
  origUpdate(dt)
  if last~=gamestate then
    print("Scene",gamestate,love.timer.getFPS())
    last=gamestate
  end
  if test and elapsed>=9 then print("Test complete",love.timer.getFPS()); love.event.quit() end
end
function love.errorhandler(reason)
  print("Clockwind error",debug.traceback(tostring(reason),2))
  return function() return 1 end
end
