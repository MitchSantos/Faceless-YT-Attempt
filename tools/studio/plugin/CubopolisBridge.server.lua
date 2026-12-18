--!nonstrict
-- Cubópolis bridge plugin for Roblox Studio.
--
-- Copy this file into Studio's local Plugins folder (Plugins tab > Plugins Folder), restart Studio, open any place.
-- It polls the bridge server that tools/studio/drive.py runs on the same PC (http://127.0.0.1:44800) and does what
-- it is told: install an episode (runtime modules + package) into the open place, insert a Creator Store map,
-- check animation ids, start a play session and report when it ends. Studio asks once to allow HTTP to
-- 127.0.0.1: allow it.
--
-- Only the edit-mode copy of the plugin talks to the bridge; the copies Studio loads into play sessions stay idle.

local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local InsertService = game:GetService("InsertService")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local StudioTestService = game:GetService("StudioTestService")

if RunService:IsRunning() then
	return
end

local URL = "http://127.0.0.1:44800"
local state = { playing = false, last = nil, err = nil, started = nil }

local function request(method: string, path: string, body: any?)
	local ok, res = pcall(HttpService.RequestAsync, HttpService, {
		Url = URL .. path,
		Method = method,
		Headers = { ["Content-Type"] = "application/json" },
		Body = if body ~= nil then HttpService:JSONEncode(body) else nil,
	})
	if ok and res.Success then
		return res.Body
	end
	return nil
end

local function setSource(parent: Instance, class: string, name: string, source: string)
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local s = Instance.new(class)
	s.Name = name
	s.Source = source
	s.Parent = parent
	return s
end

local OPS = {}

function OPS.ping()
	return { pong = true, place = game.Name, mode = if RunService:IsEdit() then "edit" else "other" }
end

function OPS.run(args)
	local out = {}
	local chunk, perr = loadstring(args.code)
	if not chunk then
		error("compile: " .. tostring(perr))
	end
	local env = getfenv(chunk)
	env.print = function(...)
		local parts = {}
		for i = 1, select("#", ...) do
			table.insert(parts, tostring((select(i, ...))))
		end
		table.insert(out, table.concat(parts, "\t"))
	end
	local results = table.pack(chunk())
	local ret = {}
	for i = 1, results.n do
		ret[i] = tostring(results[i])
	end
	return { output = out, returned = ret }
end

function OPS.install(args)
	-- runtime modules + the episode package into the open place; previous takes are cleared
	for _, n in { "CubopolisSet", "CubopolisCast", "CubopolisFx" } do
		local o = workspace:FindFirstChild(n)
		if o then
			o:Destroy()
		end
	end
	local old = ReplicatedStorage:FindFirstChild("Cubopolis")
	if old then
		old:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = "Cubopolis"
	f.Parent = ReplicatedStorage
	for name, src in args.modules do
		setSource(f, "ModuleScript", name, src)
	end
	-- the package goes in as a long-bracket string (no size limit like StringValue's)
	local eq = string.rep("=", 8)
	setSource(f, "ModuleScript", "Package", "return [" .. eq .. "[" .. args.package .. "]" .. eq .. "]")
	setSource(ServerScriptService, "Script", "CubopolisRunner", args.runner)
	setSource(StarterPlayer:WaitForChild("StarterPlayerScripts"), "LocalScript", "CubopolisCamera", args.camera)
	Players.CharacterAutoLoads = false
	-- the look: Future lighting, soft atmosphere, a little bloom and colour, depth of field the camera drives
	pcall(function()
		Lighting.Technology = Enum.Technology.Future
	end)
	for _, cls in { "Atmosphere", "BloomEffect", "ColorCorrectionEffect", "DepthOfFieldEffect", "SunRaysEffect" } do
		if not Lighting:FindFirstChildOfClass(cls) then
			Instance.new(cls).Parent = Lighting
		end
	end
	local atm = Lighting:FindFirstChildOfClass("Atmosphere")
	atm.Density, atm.Haze, atm.Glare = 0.28, 1.2, 0.1
	local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.6, 28, 1.6
	local cc = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
	cc.Saturation, cc.Contrast, cc.Brightness = 0.15, 0.08, 0.02
	local dof = Lighting:FindFirstChildOfClass("DepthOfFieldEffect")
	dof.FarIntensity, dof.NearIntensity, dof.InFocusRadius = 0.22, 0, 12
	Lighting:FindFirstChildOfClass("SunRaysEffect").Intensity = 0.04
	return { installed = true }
end

function OPS.insert_map(args)
	local old = workspace:FindFirstChild("CubopolisMap")
	if old then
		old:Destroy()
	end
	if not args.asset_id then
		return { map = false }
	end
	local model = InsertService:LoadAsset(args.asset_id)
	model.Name = "CubopolisMap"
	model.Parent = workspace
	if args.pivot then
		model:PivotTo(CFrame.new(args.pivot[1], args.pivot[2], args.pivot[3]))
	end
	local _, size = model:GetBoundingBox()
	return { map = true, size = { size.X, size.Y, size.Z } }
end

function OPS.verify_anims(args)
	local res = {}
	for key, id in args.anims do
		res[key] = (pcall(KeyframeSequenceProvider.GetKeyframeSequenceAsync, KeyframeSequenceProvider, id))
	end
	return res
end

function OPS.play()
	if state.playing then
		error("already playing")
	end
	state.playing, state.last, state.err, state.started = true, nil, nil, os.clock()
	task.spawn(function()
		local ok, res = pcall(StudioTestService.ExecutePlayModeAsync, StudioTestService, {})
		state.playing = false
		if ok then
			state.last = res
		else
			state.err = tostring(res)
		end
	end)
	return { started = true }
end

function OPS.status()
	return { playing = state.playing, result = state.last, error = state.err,
		seconds = if state.started then os.clock() - state.started else nil }
end

local enabled = true
local toolbar = plugin:CreateToolbar("Cubópolis")
local button = toolbar:CreateButton("Bridge", "Connect Studio to the Cubópolis bridge (drive.py)", "rbxasset://textures/StudioToolbox/AssetPreview/play.png")
button.ClickableWhenViewportHidden = true
button:SetActive(true)
button.Click:Connect(function()
	enabled = not enabled
	button:SetActive(enabled)
	print("[cubopolis] bridge " .. (if enabled then "on" else "off"))
end)

print("[cubopolis] bridge plugin ready, polling " .. URL)
task.spawn(function()
	local idle = 0.25
	while true do
		if enabled then
			local body = request("GET", "/poll")   -- the bridge holds this up to ~15 s until it has a command
			if body == nil then
				idle = math.min(idle * 1.5, 2)   -- the bridge isn't running: back off quietly
			elseif #body > 0 then
				idle = 0.25
				local msg = HttpService:JSONDecode(body)
				local op = OPS[msg.op]
				local ok, res
				if op then
					ok, res = pcall(op, msg.args or {})
				else
					ok, res = false, "unknown op " .. tostring(msg.op)
				end
				request("POST", "/result", { id = msg.id, ok = ok, result = if ok then res else nil,
					error = if ok then nil else tostring(res) })
			else
				idle = 0.05   -- an empty long-poll: ask again straight away
			end
		end
		task.wait(idle)
	end
end)
