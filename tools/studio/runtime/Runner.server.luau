--!nonstrict
-- Server side of a Cubópolis take (installed into ServerScriptService by the bridge plugin, runs in Play mode).
-- Builds the set (unless a Creator Store map was inserted), the cast and their animations, waits for the camera
-- client, then fires every act on a shared clock: T0 = the moment the client's magenta sync card disappears.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StudioTestService = game:GetService("StudioTestService")

local folder = ReplicatedStorage:WaitForChild("Cubopolis")
local Util = require(folder:WaitForChild("Util"))
local Set = require(folder:WaitForChild("Set"))
local Cast = require(folder:WaitForChild("Cast"))
local Acts = require(folder:WaitForChild("Acts"))

Players.CharacterAutoLoads = false

local function finish(result)
	workspace:SetAttribute("CubopolisDone", true)
	task.wait(1.0)   -- the client shows the green end card: post.py checks the take's length against it
	pcall(function()
		StudioTestService:EndTest(result)
	end)
end

local ready = Instance.new("RemoteEvent")
ready.Name = "ClientReady"
ready.Parent = folder
local clientReady = false
ready.OnServerEvent:Connect(function()
	clientReady = true
end)

local ok, err = pcall(function()
	local pkg = Util.package()
	if not workspace:FindFirstChild("CubopolisMap") then
		Set.build(pkg)
	end
	local actors = Cast.build(pkg)
	Acts.init(pkg, actors)
	workspace:SetAttribute("CubopolisCastReady", true)

	local spin = {}
	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Spin") then
			table.insert(spin, d)
		end
	end
	RunService.Heartbeat:Connect(function(dt)
		for _, p in spin do
			p.CFrame = p.CFrame * CFrame.Angles(dt * 0.8 * p:GetAttribute("Spin"), 0, 0)
		end
	end)

	local waited = os.clock()
	while not clientReady and os.clock() - waited < 30 do
		task.wait(0.1)
	end
	if not clientReady then
		error("camera client never reported ready")
	end
	local T0 = workspace:GetServerTimeNow() + 1.5
	workspace:SetAttribute("CubopolisT0", T0)
	for _, x in pkg.acts do
		task.delay(math.max(0, T0 - workspace:GetServerTimeNow() + x.t), Acts.run, x)
	end
	task.wait(math.max(0, T0 - workspace:GetServerTimeNow() + pkg["end"] + 0.3))
end)

if ok then
	finish({ ok = true })
else
	warn("[cubopolis] take failed: " .. tostring(err))
	finish({ ok = false, error = tostring(err) })
end
