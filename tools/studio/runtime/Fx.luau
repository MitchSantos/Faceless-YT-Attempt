--!nonstrict
-- Visual effects from native Roblox parts and particles. Effects never block the camera: they live in
-- workspace.CubopolisFx, which the camera's occlusion rays ignore.

local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local Util = require(script.Parent.Util)

local Fx = {}
local COLORS = { gold = "#ffd23f", cyan = "#36d6ff", pink = "#ff4f8b", green = "#7dff8a", purple = "#b26bff",
	red = "#ff4a3d", white = "#ffffff" }
local CONFETTI = { "#ff4f8b", "#ffd23f", "#36d6ff", "#9ff0d6", "#ffffff", "#ff7a1a" }

local folder
local function fxFolder()
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "CubopolisFx"
		folder.Parent = workspace
	end
	return folder
end

local function col(name)
	return Util.color(COLORS[name or "gold"] or COLORS.gold)
end

local function tween(inst, t, props, style)
	local tw = TweenService:Create(inst, TweenInfo.new(t, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

function Fx.confetti(center: Vector3, n: number?, seed: number?)
	local rng = Random.new(seed or 3)
	for i = 1, n or 70 do
		local p = Instance.new("Part")
		p.Size = Vector3.new(0.5, 0.5, 0.08)
		p.Color = Color3.fromHex(CONFETTI[rng:NextInteger(1, #CONFETTI)])
		p.Material = Enum.Material.SmoothPlastic
		p.CanCollide = true
		p.CanQuery = false
		p.CFrame = CFrame.new(center) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0)
		p.Parent = fxFolder()
		local dir = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(0.6, 1.5), rng:NextNumber(-1, 1)).Unit
		p.AssemblyLinearVelocity = dir * rng:NextNumber(18, 34)
		p.AssemblyAngularVelocity = Vector3.new(rng:NextNumber(-12, 12), rng:NextNumber(-12, 12), rng:NextNumber(-12, 12))
		Debris:AddItem(p, 4)
	end
end

function Fx.burst(center: Vector3, color: Color3, size: number)
	-- the pop itself: a bright ball that blows up and fades, plus a real Explosion with no force (visual only)
	local b = Util.part({ Shape = Enum.PartType.Ball, Size = Vector3.one * size, Position = center, Material = Enum.Material.Neon,
		Color = color, CanCollide = false, CanQuery = false }, fxFolder())
	tween(b, 0.22, { Size = Vector3.one * size * 3.2, Transparency = 1 })
	Debris:AddItem(b, 0.4)
	local e = Instance.new("Explosion")
	e.Position = center
	e.BlastPressure = 0
	e.BlastRadius = 0
	e.DestroyJointRadiusPercent = 0
	e.ExplosionType = Enum.ExplosionType.NoCraters
	e.Parent = fxFolder()
end

function Fx.ring(center: Vector3, color: string?)
	local r = Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.3, 2, 2),
		CFrame = CFrame.new(center.X, 0.3, center.Z) * CFrame.Angles(0, 0, math.pi / 2), Material = Enum.Material.Neon,
		Color = col(color), CanCollide = false, CanQuery = false, Transparency = 0.1 }, fxFolder())
	tween(r, 0.6, { Size = Vector3.new(0.3, 22, 22), Transparency = 1 })
	Debris:AddItem(r, 0.7)
end

function Fx.beam(center: Vector3, color: string?, dur: number?)
	local c = col(color)
	local b = Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(80, 5, 5),
		CFrame = CFrame.new(center.X, 40, center.Z) * CFrame.Angles(0, 0, math.pi / 2), Material = Enum.Material.Neon,
		Color = c, CanCollide = false, CanQuery = false, Transparency = 1 }, fxFolder())
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = c, 24, 0
	l.Parent = Util.part({ Size = Vector3.one, Position = center + Vector3.new(0, 3, 0), Transparency = 1, CanCollide = false, CanQuery = false }, fxFolder())
	tween(b, 0.25, { Transparency = 0.35 })
	tween(l, 0.25, { Brightness = 4 })
	task.delay(dur or 1.5, function()
		tween(b, 0.5, { Transparency = 1, Size = Vector3.new(80, 0.5, 0.5) })
		tween(l, 0.5, { Brightness = 0 })
		Debris:AddItem(b, 0.6)
		Debris:AddItem(l.Parent, 0.6)
	end)
end

function Fx.aura(target: BasePart, color: string?, dur: number?)
	local c = col(color)
	local att = Instance.new("Attachment")
	att.Parent = target
	local pe = Instance.new("ParticleEmitter")
	pe.Color = ColorSequence.new(c)
	pe.LightEmission = 1
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0) })
	pe.Speed = NumberRange.new(4, 7)
	pe.SpreadAngle = Vector2.new(25, 25)
	pe.Lifetime = NumberRange.new(0.6, 1)
	pe.Rate = 60
	pe.EmissionDirection = Enum.NormalId.Top
	pe.Parent = att
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = c, 14, 2.5
	l.Parent = att
	local h = Instance.new("Highlight")
	h.FillColor, h.OutlineColor = c, c
	h.FillTransparency, h.OutlineTransparency = 0.6, 0
	h.Adornee = target:IsA("BasePart") and target.Parent:IsA("Model") and target.Parent or target
	h.Parent = fxFolder()
	task.delay(dur or 2, function()
		pe.Enabled = false
		tween(l, 0.4, { Brightness = 0 })
		tween(h, 0.4, { FillTransparency = 1, OutlineTransparency = 1 })
		Debris:AddItem(att, 1.2)
		Debris:AddItem(h, 0.5)
	end)
end

function Fx.sparkle(target: BasePart, color: string?)
	local att = Instance.new("Attachment")
	att.Parent = target
	local pe = Instance.new("ParticleEmitter")
	pe.Color = ColorSequence.new(col(color))
	pe.LightEmission = 1
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
	pe.Speed = NumberRange.new(6, 12)
	pe.SpreadAngle = Vector2.new(180, 180)
	pe.Lifetime = NumberRange.new(0.4, 0.8)
	pe.Rate = 0
	pe.Parent = att
	pe:Emit(40)
	Debris:AddItem(att, 1.2)
end

function Fx.dust(pos: Vector3)
	local p = Util.part({ Size = Vector3.one, Position = pos + Vector3.new(0, 0.3, 0), Transparency = 1, CanCollide = false, CanQuery = false }, fxFolder())
	local att = Instance.new("Attachment")
	att.Parent = p
	local pe = Instance.new("ParticleEmitter")
	pe.Color = ColorSequence.new(Color3.fromHex("#d9cbb5"))
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 2.2) })
	pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	pe.Speed = NumberRange.new(4, 8)
	pe.SpreadAngle = Vector2.new(90, 10)
	pe.Lifetime = NumberRange.new(0.5, 0.9)
	pe.Rate = 0
	pe.Parent = att
	pe:Emit(24)
	Debris:AddItem(p, 1.5)
end

return Fx
