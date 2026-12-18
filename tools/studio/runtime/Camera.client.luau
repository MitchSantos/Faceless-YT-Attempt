--!nonstrict
-- Client side of a Cubópolis take: the camera. Installed into StarterPlayerScripts by the bridge plugin.
--
-- Sync and crop: before T0 the screen shows a MAGENTA 9:16 card in the middle of the viewport, after the take a
-- GREEN one. tools/studio/post.py finds the card in the recording: its box is the crop (so the Studio window can be
-- any size or position) and the frame where magenta ends is t = 0 of the timeline (so voices line up).
--
-- Shots: each shot lists who MUST be in frame (tools/studio/package.py). The camera sits in front of the favoured
-- character, backs off until everyone fits the 9:16 crop, then tries nearby angles until real raycasts say no wall
-- or body blocks anyone. It tracks the subjects smoothly within the shot and cuts between shots.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Lighting = game:GetService("Lighting")

local folder = ReplicatedStorage:WaitForChild("Cubopolis")
local Util = require(folder:WaitForChild("Util"))
local pkg = Util.package()
local player = Players.LocalPlayer
local cam = workspace.CurrentCamera

local FOV = { close = 36, reaction = 36, low = 44, medium = 46, two = 50, wide = 56 }
local MIN_D = { close = 6.5, reaction = 6.5, low = 8, medium = 11, two = 12, wide = 20 }
local HEIGHT = { close = 0.2, reaction = 0.2, low = -2.2, medium = 0.6, two = 1.4, wide = 4.5 }
local PAD = { close = 1.3, reaction = 1.3, low = 2.2, medium = 2.6, two = 2.8, wide = 4.5 }
local ASPECT = 9 / 16

-- no Roblox UI in the take
pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, false)
task.spawn(function()
	for _ = 1, 50 do
		if pcall(StarterGui.SetCore, StarterGui, "TopbarEnabled", false) then
			break
		end
		task.wait(0.1)
	end
end)

local gui = Instance.new("ScreenGui")
gui.Name = "CubopolisTake"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 100
gui.Parent = player:WaitForChild("PlayerGui")

local function box(color: Color3, transparency: number)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1, 1)
	f.BackgroundColor3 = color
	f.BackgroundTransparency = transparency
	f.BorderSizePixel = 0
	f.Parent = gui
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.AspectRatio = ASPECT
	ar.Parent = f
	return f
end
local card = box(Color3.fromRGB(255, 0, 255), 0)
local flash = box(Color3.new(1, 1, 1), 1)

cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(0, 8, 30), Vector3.new(0, 3, 0))

local dof = Lighting:FindFirstChildOfClass("DepthOfFieldEffect")

-- wait for the cast the server builds
local castFolder = workspace:WaitForChild("CubopolisCast", 60)
local actors = {}
for _, c in pkg.cast do
	actors[c.id] = castFolder:WaitForChild(c.id, 60)
end
for _ = 1, 10 do
	RunService.RenderStepped:Wait()
end
folder:WaitForChild("ClientReady"):FireServer()

local function point(id: string): Vector3
	local m = actors[id]
	if m:IsA("BasePart") then
		return m.Position + Vector3.new(0, m.Size.Y * 0.15, 0)
	end
	local head = m:FindFirstChild("Head")
	return if head then head.Position else m:GetPivot().Position
end

local function facing(id: string): Vector3
	local m = actors[id]
	local r = if m:IsA("BasePart") then m else m:FindFirstChild("HumanoidRootPart")
	local lv = r.CFrame.LookVector
	if math.abs(lv.Y) > 0.7 then   -- lying down: film from above the feet side
		return Util.flat(r.CFrame.UpVector * -1)
	end
	return Util.flat(lv)
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
local function setFilter(extra)
	local list = { workspace:FindFirstChild("CubopolisFx") }
	for _, e in extra or {} do
		table.insert(list, e)
	end
	params.FilterDescendantsInstances = list
end

local function rotY(v: Vector3, a: number): Vector3
	return (CFrame.Angles(0, a, 0) * CFrame.new(v)).Position
end

local yawLimit = pkg.yaw_limit_deg and math.rad(pkg.yaw_limit_deg)
local function allowed(dir: Vector3): boolean
	if not yawLimit then
		return true
	end
	return math.acos(math.clamp(dir:Dot(Vector3.new(0, 0, 1)), -1, 1)) <= yawLimit
end

local function aimOf(shot, pts)
	local fav = shot.favour
	local c, w = Vector3.zero, 0
	for id, p in pts do
		local k = if id == fav then 2 else 1
		c += p * k
		w += k
	end
	c /= w
	local kind = shot.kind
	if kind == "close" or kind == "reaction" then
		return pts[fav] or c
	elseif kind == "medium" or kind == "low" then
		return (pts[fav] or c) - Vector3.new(0, 1.1, 0)
	end
	return c - Vector3.new(0, 0.9, 0)
end

-- how many of the shot's subjects a camera at pos can see unblocked
local function visible(pos: Vector3, pts): number
	local n = 0
	for id, p in pts do
		local others = {}
		for oid, m in actors do
			if oid == id then
				table.insert(others, m)
			end
		end
		setFilter(others)
		local hit = workspace:Raycast(pos, p - pos, params)
		if not hit then
			n += 1
		end
	end
	return n
end

local function plan(shot)
	local pts = {}
	for _, id in shot.must do
		if actors[id] then
			pts[id] = point(id)
		end
	end
	local kind = shot.kind
	local aim = aimOf(shot, pts)
	local radius = 0
	for _, p in pts do
		radius = math.max(radius, (Vector3.new(p.X, 0, p.Z) - Vector3.new(aim.X, 0, aim.Z)).Magnitude)
	end
	radius += PAD[kind] or 2.5
	local fov = FOV[kind] or 48
	local hfov = math.atan(math.tan(math.rad(fov / 2)) * ASPECT)
	local d = math.max(MIN_D[kind] or 10, radius / math.tan(hfov) * 1.1)
	local dir = facing(shot.favour)
	local n = 0
	for _ in pts do
		n += 1
	end
	if n >= 2 and (kind == "two" or kind == "wide") then
		-- a two-shot looks across the line between the subjects, leaning toward the favoured face
		local ids = shot.must
		local a, b = pts[ids[1]], pts[ids[2]]
		if a and b then
			local across = Util.flat(b - a):Cross(Vector3.new(0, 1, 0))
			if across:Dot(dir) < 0 then
				across = -across
			end
			dir = Util.flat(across * 1.4 + dir)
		end
	end
	dir = rotY(dir, (shot.side or 0) * 0.6)
	local best, bestScore = nil, -math.huge
	for i, off in { 0, 0.3, -0.3, 0.6, -0.6, 0.95, -0.95, 1.3, -1.3 } do
		local cd = rotY(dir, off)
		if allowed(cd) then
			local h = HEIGHT[kind] or 1
			local pos = aim + cd * d + Vector3.new(0, h, 0)
			-- the lens never sits inside a wall: pull in to the first thing between subject and camera
			local castExclude = {}
			for _, m in actors do
				table.insert(castExclude, m)
			end
			setFilter(castExclude)
			local wall = workspace:Raycast(aim, pos - aim, params)
			local dd = d
			if wall then
				dd = math.max(3, (wall.Position - aim).Magnitude - 1)
				pos = aim + cd * dd + Vector3.new(0, h * dd / d, 0)
			end
			local score = visible(pos, pts) * 100 - i * 3 - (d - dd) * 4
			if score > bestScore then
				best, bestScore = { dir = cd, d = dd, h = h * dd / d, fov = fov, kind = kind }, score
			end
		end
	end
	best = best or { dir = Vector3.new(0, 0, 1), d = d, h = HEIGHT[kind] or 1, fov = fov, kind = kind }
	best.aim = aim
	return best
end

local T0
local current, P, smoothAim
local rng = Random.new(11)

local flashes = {}
for _, x in pkg.acts do
	if x["do"] == "flash" then
		table.insert(flashes, { t = x.t, peak = 0.35 })
	elseif x["do"] == "pop" then
		table.insert(flashes, { t = x.t, peak = 0.18 })
	end
end

RunService.RenderStepped:Connect(function()
	T0 = T0 or workspace:GetAttribute("CubopolisT0")
	if workspace:GetAttribute("CubopolisDone") then
		card.BackgroundColor3 = Color3.fromRGB(0, 255, 0)
		card.Visible = true
		return
	end
	if not T0 then
		card.Visible = true
		return
	end
	local t = workspace:GetServerTimeNow() - T0
	card.Visible = t < 0
	local shot
	for _, s in pkg.shots do
		if t >= s.t0 and t < s.t1 then
			shot = s
			break
		end
	end
	shot = shot or pkg.shots[1]
	if shot ~= current then
		current = shot
		P = plan(shot)
		smoothAim = P.aim
	end
	local pts = {}
	for _, id in shot.must do
		if actors[id] then
			pts[id] = point(id)
		end
	end
	smoothAim = smoothAim:Lerp(aimOf(shot, pts), 0.12)
	local k = math.clamp((t - shot.t0) / math.max(shot.t1 - shot.t0, 0.1), 0, 1)
	local d = P.d * (1 - (shot.push or 0.1) * 0.35 * k)
	local pos = smoothAim + P.dir * d + Vector3.new(0, P.h, 0)
	if shot.whip_in and t - shot.t0 < 0.18 then
		local w = 1 - (t - shot.t0) / 0.18
		pos += P.dir:Cross(Vector3.new(0, 1, 0)) * 6 * w * w
	end
	local fov = P.fov
	if shot.punch_at and t >= shot.punch_at and t < shot.punch_at + 0.3 then
		fov -= 7 * (1 - (t - shot.punch_at) / 0.3)
	end
	local cf = CFrame.lookAt(pos, smoothAim)
	if shot.shake_at and t >= shot.shake_at and t < shot.shake_at + 0.35 then
		local s = 0.35 * (1 - (t - shot.shake_at) / 0.35)
		cf *= CFrame.new(rng:NextNumber(-s, s), rng:NextNumber(-s, s), 0)
	end
	cam.CFrame = cf
	cam.FieldOfView = fov
	if dof then
		dof.Enabled = P.kind ~= "wide"
		dof.FocusDistance = d
		dof.InFocusRadius = d * 0.35
	end
	local fl = 0
	for _, f in flashes do
		local dt = t - f.t
		if dt >= 0 and dt < 0.25 then
			fl = math.max(fl, f.peak * (1 - dt / 0.25))
		end
	end
	flash.BackgroundTransparency = 1 - fl
end)
