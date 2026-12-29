io.stdout:setvbuf("no")
assert(love.filesystem.load("pm_original.lua"))()
local pressed, held = {}, {}
local native = love.gamepadpressed or love.joystickpressed or love.gamepadaxis
local buttonDown, buttonUp = love.joystickpressed, love.joystickreleased
local isDown = love.keyboard.isDown
function love.keyboard.isDown(...)
    for i=1,select("#",...) do
        if pressed[select(i,...)] then return true end
    end
    return isDown(...)
end
function love.joystickpressed(j,b)
    if (b==9 and held[10]) or (b==10 and held[9]) then love.event.quit(); return end
    if held[b] then return end
    held[b]=true
    if native then
        if buttonDown then buttonDown(j,b) end
        return
    end
    local k=mapped[b]
    if not k or k=="" then return end
    pressed[k]=(pressed[k] or 0)+1
    if pressed[k]==1 and love.keypressed then love.keypressed(k,k,false) end
end
function love.joystickreleased(j,b)
    held[b]=nil
    if native then
        if buttonUp then buttonUp(j,b) end
        return
    end
    local k=mapped[b]
    if not pressed[k] then return end
    if pressed[k]>1 then pressed[k]=pressed[k]-1; return end
    pressed[k]=nil
    if love.keyreleased then love.keyreleased(k,k) end
end
local load, update = love.load, love.update
local ticks=0
function love.load(...)
    if load then load(...) end
    print("Renderer",love.graphics.getRendererInfo())
    print("Gamepads",#love.joystick.getJoysticks())
end
function love.update(dt)
    if update then update(dt) end
    ticks=ticks+1
    if ticks==100 then print("Running",love.timer.getFPS()) end
end
function love.errorhandler(msg)
    print("Game error",debug.traceback(tostring(msg),2))
    return function() return 1 end
end
