--!nonstrict
-- Fallback sets built from native Roblox parts and materials, used until a Creator Store map is chosen for a set
-- (series/studio_cast.json "maps"). Every set keeps the same acting area around the origin with the audience at
-- +Z, and puts something recognisable at each named place the stager can use.

local Lighting = game:GetService("Lighting")
local Util = require(script.Parent.Util)

local Set = {}

local function light(clock: number, ambient: Color3, outdoor: Color3)
	Lighting.ClockTime = clock
	Lighting.Ambient = ambient
	Lighting.OutdoorAmbient = outdoor
	Lighting.Brightness = 2.2
	Lighting.EnvironmentDiffuseScale = 0.6
	Lighting.EnvironmentSpecularScale = 0.4
	Lighting.GlobalShadows = true
end

local function ground(folder, size: Vector3, material, color)
	Util.part({ Name = "Ground", Size = size, Position = Vector3.new(0, -size.Y / 2, 0), Material = material,
		Color = color }, folder)
end

local function house(folder, pos: Vector3, w: number, color: Color3, roof: Color3, face: number)
	local m = Instance.new("Model")
	m.Name = "House"
	m.Parent = folder
	local h = 11
	Util.part({ Size = Vector3.new(w, h, 10), Position = pos + Vector3.new(0, h / 2, 0), Material = Enum.Material.SmoothPlastic,
		Color = color }, m)
	for s = -1, 1, 2 do   -- a gable roof from two wedges
		Util.part({ Class = "WedgePart", Size = Vector3.new(w + 1, 4, 5.6),
			CFrame = CFrame.new(pos + Vector3.new(0, h + 2, s * 2.8)) * CFrame.Angles(0, if s > 0 then 0 else math.pi, 0),
			Material = Enum.Material.SmoothPlastic, Color = roof }, m)
	end
	Util.part({ Size = Vector3.new(3, 5.5, 0.3), Position = pos + Vector3.new(0, 2.75, 5.05), Material = Enum.Material.Wood,
		Color = Color3.fromHex("#6b4226") }, m)
	for s = -1, 1, 2 do
		Util.part({ Size = Vector3.new(2.4, 2.4, 0.3), Position = pos + Vector3.new(s * (w / 2 - 2.4), 6.5, 5.05),
			Material = Enum.Material.Glass, Color = Color3.fromHex("#bfe8ff"), Transparency = 0.15 }, m)
	end
	m:PivotTo(CFrame.new(pos) * CFrame.Angles(0, math.rad(face), 0) * CFrame.new(-pos))
	return m
end

local function sign(parent: BasePart, text: string, face: Enum.NormalId, color: Color3)
	local g = Instance.new("SurfaceGui")
	g.Face = face
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 40
	g.Parent = parent
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundColor3 = color
	t.Text = text
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = Color3.new(1, 1, 1)
	t.Parent = g
	local st = Instance.new("UIStroke")
	st.Thickness = 3
	st.Parent = t
end

local function tree(folder, pos: Vector3, s: number)
	Util.part({ Class = "Part", Shape = Enum.PartType.Cylinder, Size = Vector3.new(6 * s, 1.4 * s, 1.4 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 3 * s, 0)) * CFrame.Angles(0, 0, math.pi / 2), Material = Enum.Material.Wood,
		Color = Color3.fromHex("#7a4f2a") }, folder)
	for i, o in { Vector3.new(0, 7.5, 0), Vector3.new(1.6, 6.4, 0.6), Vector3.new(-1.5, 6.6, -0.5) } do
		Util.part({ Shape = Enum.PartType.Ball, Size = Vector3.one * (if i == 1 then 5.2 else 3.8) * s,
			Position = pos + o * s, Material = Enum.Material.Grass, Color = Color3.fromHex("#4caf50") }, folder)
	end
end

local function lamp(folder, pos: Vector3)
	Util.part({ Size = Vector3.new(0.5, 9, 0.5), Position = pos + Vector3.new(0, 4.5, 0), Material = Enum.Material.Metal,
		Color = Color3.fromHex("#30343b") }, folder)
	local bulb = Util.part({ Shape = Enum.PartType.Ball, Size = Vector3.one * 1.4, Position = pos + Vector3.new(0, 9.4, 0),
		Material = Enum.Material.Neon, Color = Color3.fromHex("#ffe2a8") }, folder)
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color = 16, 1.2, Color3.fromHex("#ffd9a0")
	l.Parent = bulb
end

function Set.square(pkg, folder)
	light(14.5, Color3.fromHex("#8a8a96"), Color3.fromHex("#9aa3b5"))
	ground(folder, Vector3.new(400, 2, 400), Enum.Material.Grass, Color3.fromHex("#6cc24a"))
	Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.2, 46, 46), CFrame = CFrame.new(0, 0.05, 0) * CFrame.Angles(0, 0, math.pi / 2),
		Material = Enum.Material.Cobblestone, Color = Color3.fromHex("#c9c3b8") }, folder)
	local fp = Util.place(pkg, "fountain")
	if fp then
		Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(1.6, 9, 9), CFrame = CFrame.new(fp + Vector3.new(0, 0.8, 0)) * CFrame.Angles(0, 0, math.pi / 2),
			Material = Enum.Material.Slate, Color = Color3.fromHex("#9aa0a6") }, folder)
		Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.3, 7.6, 7.6), CFrame = CFrame.new(fp + Vector3.new(0, 1.55, 0)) * CFrame.Angles(0, 0, math.pi / 2),
			Material = Enum.Material.Glass, Color = Color3.fromHex("#5ec8ff"), Transparency = 0.25 }, folder)
		Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(4, 1.2, 1.2), CFrame = CFrame.new(fp + Vector3.new(0, 3, 0)) * CFrame.Angles(0, 0, math.pi / 2),
			Material = Enum.Material.Slate, Color = Color3.fromHex("#9aa0a6") }, folder)
	end
	local dp = Util.place(pkg, "door") or Vector3.new(9, 0, -12)
	local shop = house(folder, dp + Vector3.new(0, 0, -5.6), 14, Color3.fromHex("#f1e3c6"), Color3.fromHex("#c0392b"), 0)
	local board = Util.part({ Size = Vector3.new(11, 2.2, 0.4), Position = dp + Vector3.new(0, 8.6, -0.3), Color = Color3.fromHex("#7b4fc9") }, shop)
	sign(board, "MERCADO DO BENTO", Enum.NormalId.Back, Color3.fromHex("#7b4fc9"))
	for i, h in { { -22, -20, "#ffd23f", "#2e86de" }, { -6, -26, "#ff9fb2", "#8e44ad" }, { 26, -18, "#9ff0d6", "#16a085" },
		{ -30, 2, "#36d6ff", "#e67e22" }, { 30, 4, "#ffb86b", "#c0392b" } } do
		house(folder, Vector3.new(h[1], 0, h[2]), 12, Color3.fromHex(h[3]), Color3.fromHex(h[4]), if i >= 4 then (if h[1] < 0 then 90 else -90) else 0)
	end
	local bp = Util.place(pkg, "bench")
	if bp then
		Util.part({ Size = Vector3.new(6, 0.5, 2), Position = bp + Vector3.new(0, 1.6, 0), Material = Enum.Material.WoodPlanks,
			Color = Color3.fromHex("#a0522d") }, folder)
		Util.part({ Size = Vector3.new(6, 2, 0.4), Position = bp + Vector3.new(0, 2.7, -0.9), Material = Enum.Material.WoodPlanks,
			Color = Color3.fromHex("#a0522d") }, folder)
		for s = -1, 1, 2 do
			Util.part({ Size = Vector3.new(0.4, 1.4, 2), Position = bp + Vector3.new(s * 2.6, 0.7, 0), Material = Enum.Material.Metal,
				Color = Color3.fromHex("#333333") }, folder)
		end
	end
	for _, p in { Vector3.new(-16, 0, -6), Vector3.new(16, 0, -4), Vector3.new(-14, 0, 14), Vector3.new(15, 0, 12) } do
		lamp(folder, p)
	end
	for _, p in { Vector3.new(-38, 0, -30), Vector3.new(40, 0, -32), Vector3.new(-44, 0, 20), Vector3.new(44, 0, 24) } do
		tree(folder, p, 1.6)
	end
end

function Set.workshop(pkg, folder)
	light(15, Color3.fromHex("#6e5a4a"), Color3.fromHex("#7a6a5c"))
	local S = pkg.studs
	local W, D, H = 14.4 * S, 11 * S, 4.8 * S
	local cz = -0.3 * S
	Util.part({ Name = "Floor", Size = Vector3.new(W, 1, 16 * S), Position = Vector3.new(0, -0.5, 1.8 * S), Material = Enum.Material.WoodPlanks,
		Color = Color3.fromHex("#c58a52") }, folder)
	Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.12, 5 * S, 5 * S), CFrame = CFrame.new(Util.P(pkg, 0.4, 0.8, 0.06)) * CFrame.Angles(0, 0, math.pi / 2),
		Material = Enum.Material.Fabric, Color = Color3.fromHex("#3f6fb5") }, folder)
	Util.part({ Name = "WallBack", Size = Vector3.new(W, H, 1), Position = Vector3.new(0, H / 2, -5.4 * S), Material = Enum.Material.WoodPlanks,
		Color = Color3.fromHex("#8b5a3c") }, folder)
	for s = -1, 1, 2 do
		Util.part({ Name = "WallSide", Size = Vector3.new(1, H, D), Position = Vector3.new(s * W / 2, H / 2, cz), Material = Enum.Material.Brick,
			Color = Color3.fromHex("#b8634a") }, folder)
	end
	Util.part({ Name = "Ceiling", Size = Vector3.new(W, 1, D), Position = Vector3.new(0, H, cz), Material = Enum.Material.WoodPlanks,
		Color = Color3.fromHex("#6b4226") }, folder)
	for _, x in { -2.6, 2.6 } do
		local b = Util.part({ Shape = Enum.PartType.Ball, Size = Vector3.one * 1.1, Position = Util.P(pkg, x, 1.6, 3.15 * S),
			Material = Enum.Material.Neon, Color = Color3.fromHex("#ffe2a8") }, folder)
		local l = Instance.new("PointLight")
		l.Range, l.Brightness, l.Color, l.Shadows = 30, 1.6, Color3.fromHex("#ffd09a"), true
		l.Parent = b
	end
	local dp = Util.place(pkg, "door")
	if dp then
		Util.part({ Size = Vector3.new(1.2 * S, 2.2 * S, 0.3), Position = Vector3.new(dp.X, 1.1 * S, -5.4 * S + 0.65),
			Material = Enum.Material.Wood, Color = Color3.fromHex("#5a3a22") }, folder)
	end
	local win = Util.part({ Size = Vector3.new(1.8 * S, 1.3 * S, 0.2), Position = Vector3.new(2.9 * S, 2.5 * S, -5.4 * S + 0.6),
		Material = Enum.Material.Neon, Color = Color3.fromHex("#cfeeff") }, folder)
	local sun = Instance.new("SurfaceLight")
	sun.Face, sun.Range, sun.Brightness, sun.Angle = Enum.NormalId.Back, 30, 1.5, 90
	sun.Parent = win
	local bp = Util.place(pkg, "bench")
	if bp then
		Util.part({ Size = Vector3.new(7, 0.6, 3), Position = bp + Vector3.new(0, 3, 0), Material = Enum.Material.WoodPlanks,
			Color = Color3.fromHex("#9c6b3f") }, folder)
		for sx = -1, 1, 2 do
			for sz = -1, 1, 2 do
				Util.part({ Size = Vector3.new(0.5, 3, 0.5), Position = bp + Vector3.new(sx * 3.1, 1.5, sz * 1.1), Material = Enum.Material.Wood,
					Color = Color3.fromHex("#6b4226") }, folder)
			end
		end
		for i, c in { "#e74c3c", "#3498db", "#f1c40f" } do
			Util.part({ Size = Vector3.new(0.8, 0.8, 0.8), Position = bp + Vector3.new(-2 + i * 1.1, 3.7, 0), Color = Color3.fromHex(c) }, folder)
		end
	end
	local rp = Util.place(pkg, "robot")
	if rp then   -- the robot Pip is building: unfinished, wires out
		local m = Instance.new("Model")
		m.Name = "Robot"
		m.Parent = folder
		Util.part({ Size = Vector3.new(3.4, 4, 2.4), Position = rp + Vector3.new(0, 3.2, 0), Material = Enum.Material.Metal, Color = Color3.fromHex("#b8bcc6") }, m)
		Util.part({ Size = Vector3.new(2.4, 2, 2), Position = rp + Vector3.new(-2.4, 1, 1.4), Material = Enum.Material.Metal, Color = Color3.fromHex("#d0d4dc") }, m)
		Util.part({ Size = Vector3.new(1.6, 0.5, 0.1), Position = rp + Vector3.new(-2.4, 1.2, 2.45), Material = Enum.Material.Neon, Color = Color3.fromHex("#36d6ff") }, m)
		for i, c in { "#ff4f8b", "#ffd23f", "#36d6ff", "#9ff0d6" } do
			Util.part({ Size = Vector3.new(0.25, 1.6, 0.25), Position = rp + Vector3.new(-0.9 + i * 0.4, 6, 0), Material = Enum.Material.Neon, Color = Color3.fromHex(c) }, m)
		end
		for l = -1, 1, 2 do
			Util.part({ Size = Vector3.new(1, 1.4, 1), Position = rp + Vector3.new(l * 1, 0.7, 0), Material = Enum.Material.Metal, Color = Color3.fromHex("#8a8f99") }, m)
		end
	end
	for i, x in { -4, 0, 4 } do   -- gears on the back wall (the Runner spins anything tagged Spin)
		local g = Util.part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.4, 2.6 + i * 0.4, 2.6 + i * 0.4),
			CFrame = CFrame.new(x * 1.2, 9 + (i % 2) * 2, -5.4 * S + 0.8) * CFrame.Angles(0, math.pi / 2, 0),
			Material = Enum.Material.Metal, Color = Color3.fromHex("#9aa0a6") }, folder)
		g:SetAttribute("Spin", if i % 2 == 0 then 1 else -1)
	end
end

function Set.edge(pkg, folder)
	light(17.6, Color3.fromHex("#8a6f5a"), Color3.fromHex("#c09a7a"))
	ground(folder, Vector3.new(120, 6, 60), Enum.Material.Grass, Color3.fromHex("#7cc55a"))
	Util.part({ Size = Vector3.new(120, 40, 60), Position = Vector3.new(0, -26, 0), Material = Enum.Material.Rock,
		Color = Color3.fromHex("#8d7b6a") }, folder)
	local tp = Util.place(pkg, "tree")
	if tp then
		tree(folder, tp, 2.2)
	end
	for i = 1, 8 do
		Util.part({ Shape = Enum.PartType.Ball, Size = Vector3.new(18, 8, 14), Position = Vector3.new(-80 + i * 22, -14, -80 - (i % 3) * 12),
			Material = Enum.Material.SmoothPlastic, Color = Color3.new(1, 1, 1), Transparency = 0.1 }, folder)
	end
end

function Set.glitch(pkg, folder)
	light(12, Color3.fromHex("#5a5a66"), Color3.fromHex("#6a6a78"))
	ground(folder, Vector3.new(200, 2, 200), Enum.Material.Concrete, Color3.fromHex("#8a8a8a"))
	local rp = Util.place(pkg, "rift")
	if rp then
		Util.part({ Size = Vector3.new(4, 9, 0.4), Position = rp + Vector3.new(0, 4.5, 0), Material = Enum.Material.Neon,
			Color = Color3.fromHex("#36d6ff"), Transparency = 0.2 }, folder)
	end
	local rng = Random.new(7)
	for i = 1, 24 do
		local c = Util.part({ Size = Vector3.one * rng:NextNumber(1, 3), Position = Vector3.new(rng:NextNumber(-50, 50), rng:NextNumber(6, 30), rng:NextNumber(-60, -10)),
			Material = Enum.Material.SmoothPlastic, Color = Color3.fromHex("#b0b0b0") }, folder)
		c:SetAttribute("Spin", if i % 2 == 0 then 1 else -1)
	end
end

function Set.build(pkg)
	local folder = Instance.new("Folder")
	folder.Name = "CubopolisSet"
	folder.Parent = workspace
	local f = Set[pkg.set] or Set.square
	f(pkg, folder)
	return folder
end

return Set
