--!nonstrict
-- Builds the cast: real R15 Roblox avatars from a HumanoidDescription (catalog hair/clothes once their ids are
-- filled in series/studio_cast.json, simple part hair until then), floating name tags like the niche's leaders,
-- and Bop as a native part with a face. Every rig's root is ANCHORED: walks, hops and turns are tweened on a fixed
-- clock, so a take is the same every time (physics only for knock-downs).

local Players = game:GetService("Players")
local Util = require(script.Parent.Util)

local Cast = {}

local function weld(part: BasePart, to: BasePart)
	part.Anchored = false
	part.CanCollide = false
	part.Massless = true
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = to, part
	w.Parent = part
end

local function partHair(head: BasePart, style: string, color: Color3)
	-- Roblox-ish blocky hair made of parts, welded to the head; replaced by catalog hair once ids are chosen
	local hs = head.Size
	local folder = Instance.new("Folder")
	folder.Name = "PartHair"
	folder.Parent = head.Parent
	local function add(size: Vector3, offset: CFrame, class: string?)
		local p = Instance.new(class or "Part")
		p.Size = size
		p.Color = color
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.CFrame = head.CFrame * offset
		p.Parent = folder
		weld(p, head)
		return p
	end
	add(Vector3.new(hs.X * 1.08, hs.Y * 0.32, hs.Z * 1.08), CFrame.new(0, hs.Y * 0.42, 0.02))   -- the cap
	if style == "spiky" then
		for i, o in { { -0.3, 0.08, -18 }, { 0, -0.08, 0 }, { 0.3, 0.02, 18 }, { -0.16, 0.3, -10 }, { 0.16, 0.3, 12 } } do
			add(Vector3.new(hs.X * 0.28, hs.Y * 0.5, hs.Z * 0.4),
				CFrame.new(o[1] * hs.X, hs.Y * 0.68, o[2] * hs.Z) * CFrame.Angles(math.rad(if i > 3 then 25 else -12), 0, math.rad(o[3])), "WedgePart")
		end
	elseif style == "long" then
		add(Vector3.new(hs.X * 1.05, hs.Y * 1.1, hs.Z * 0.22), CFrame.new(0, -hs.Y * 0.05, hs.Z * 0.5))
		for s = -1, 1, 2 do
			add(Vector3.new(hs.X * 0.14, hs.Y * 0.8, hs.Z * 0.55), CFrame.new(s * hs.X * 0.52, hs.Y * 0.05, hs.Z * 0.12))
		end
		add(Vector3.new(hs.X * 1.02, hs.Y * 0.16, hs.Z * 0.2), CFrame.new(0, hs.Y * 0.36, -hs.Z * 0.46))   -- bangs
	elseif style == "messy" then
		for i = -2, 2 do
			add(Vector3.new(hs.X * 0.22, hs.Y * 0.26, hs.Z * 0.22), CFrame.new(i * hs.X * 0.2, hs.Y * 0.62, (i % 2) * 0.1)
				* CFrame.Angles(0.3 * i, 0, 0.25 * i))
		end
	elseif style == "side_part" then
		add(Vector3.new(hs.X * 0.7, hs.Y * 0.14, hs.Z * 0.4), CFrame.new(hs.X * 0.12, hs.Y * 0.6, -hs.Z * 0.22) * CFrame.Angles(0, 0, -0.15))
	end
end

local function nameTag(head: BasePart, text: string)
	local g = Instance.new("BillboardGui")
	g.Name = "NameTag"
	g.Size = UDim2.new(4, 0, 1, 0)
	g.StudsOffset = Vector3.new(0, 2.4, 0)
	g.LightInfluence = 0
	g.MaxDistance = 80
	g.Parent = head
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = Color3.new(1, 1, 1)
	t.Parent = g
	local st = Instance.new("UIStroke")
	st.Thickness = 2.5
	st.Parent = t
end

local function avatar(pkg, c, parent)
	local look = c.look or {}
	local d = Instance.new("HumanoidDescription")
	local skin, shirt, pants = Util.color(look.skin), Util.color(look.shirt), Util.color(look.pants)
	d.HeadColor = skin
	d.TorsoColor = shirt
	d.LeftArmColor, d.RightArmColor = shirt, shirt
	d.LeftLegColor, d.RightLegColor = pants, pants
	local hscale = look.height or 1
	d.HeightScale = hscale
	d.WidthScale = 1
	d.HeadScale = 1
	d.BodyTypeScale = 0
	d.ProportionScale = 0
	if look.shirt_id then d.Shirt = look.shirt_id end
	if look.pants_id then d.Pants = look.pants_id end
	if look.face then d.Face = look.face end
	local acc = {}
	for _, a in look.accessories or {} do
		table.insert(acc, { AssetId = a.id, AccessoryType = Enum.AccessoryType[a.type or "Hair"], IsLayered = false })
	end
	if #acc > 0 then
		d:SetAccessories(acc, true)
	end
	local model = Players:CreateHumanoidModelFromDescriptionAsync(d, Enum.HumanoidRigType.R15)
	model.Name = c.id
	local hum = model:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.BreakJointsOnDeath = false
	local root = model:WaitForChild("HumanoidRootPart")
	root.Anchored = true
	model.Parent = parent
	local pos = Util.P(pkg, c.x, c.y)
	local up = hum.HipHeight + root.Size.Y / 2
	local dir = Util.faceDir(c.face)
	model:PivotTo(CFrame.lookAt(pos + Vector3.new(0, up, 0), pos + Vector3.new(0, up, 0) + dir))
	local head = model:WaitForChild("Head")
	if #acc == 0 then
		partHair(head, look.hair_style or "cap", Util.color(look.hair))
	end
	if c.id == "bento" and #acc == 0 then   -- the moustache is half of who Bento is
		local m = Instance.new("Part")
		m.Size = Vector3.new(head.Size.X * 0.5, head.Size.Y * 0.1, 0.12)
		m.Color = Util.color(look.hair)
		m.Material = Enum.Material.SmoothPlastic
		m.CFrame = head.CFrame * CFrame.new(0, -head.Size.Y * 0.12, -head.Size.Z * 0.52)
		m.Parent = model
		weld(m, head)
	end
	nameTag(head, look.name or c.id)
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	return { id = c.id, kind = "avatar", model = model, root = root, humanoid = hum, head = head, animator = animator,
		up = up, tracks = {}, busy_until = 0 }
end

local function prop(pkg, c, parent)
	local look = c.look or {}
	local S = pkg.studs
	local sz = look.size or { 0.6, 0.55, 0.5 }
	local size = Vector3.new(sz[1], sz[2], sz[3]) * S * 1.15
	local body = Instance.new("Part")
	body.Name = c.id
	body.Size = size
	body.Color = Util.color(look.color, Color3.fromHex("#9ff0d6"))
	body.Material = Enum.Material.SmoothPlastic
	body.TopSurface, body.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	body.Anchored = true
	local pos = Util.P(pkg, c.x, c.y, size.Y / 2)
	body.CFrame = CFrame.lookAt(pos, pos + Util.faceDir(c.face or 0))
	body.Parent = parent
	local g = Instance.new("SurfaceGui")   -- the face scales with the body when Bop puffs up
	g.Face = Enum.NormalId.Front
	g.CanvasSize = Vector2.new(400, 360)
	g.LightInfluence = 0.3
	g.Parent = body
	local belly = Instance.new("Frame")
	belly.AnchorPoint = Vector2.new(0.5, 1)
	belly.Position = UDim2.fromScale(0.5, 0.94)
	belly.Size = UDim2.fromScale(0.6, 0.42)
	belly.BackgroundColor3 = Util.color(look.belly, Color3.fromHex("#e8fff7"))
	belly.Parent = g
	Instance.new("UICorner", belly).CornerRadius = UDim.new(0.3, 0)
	for _, sx in { 0.32, 0.68 } do
		local eye = Instance.new("Frame")
		eye.AnchorPoint = Vector2.new(0.5, 0.5)
		eye.Position = UDim2.fromScale(sx, 0.36)
		eye.Size = UDim2.fromScale(0.17, 0.26)
		eye.BackgroundColor3 = Color3.fromHex("#1b1b1f")
		eye.Name = "Eye"
		eye.Parent = g
		Instance.new("UICorner", eye).CornerRadius = UDim.new(0.25, 0)
		local shine = Instance.new("Frame")
		shine.Position = UDim2.fromScale(0.52, 0.12)
		shine.Size = UDim2.fromScale(0.36, 0.3)
		shine.BackgroundColor3 = Color3.new(1, 1, 1)
		shine.Parent = eye
		Instance.new("UICorner", shine).CornerRadius = UDim.new(0.5, 0)
	end
	nameTag(body, look.name or c.id)
	body.NameTag.StudsOffset = Vector3.new(0, size.Y * 0.5 + 1.4, 0)
	return { id = c.id, kind = "prop", model = body, root = body, head = body, base_size = size, gui = g, tracks = {}, busy_until = 0 }
end

function Cast.build(pkg)
	local folder = Instance.new("Folder")
	folder.Name = "CubopolisCast"
	folder.Parent = workspace
	local actors = {}
	for _, c in pkg.cast do
		actors[c.id] = if c.kind == "prop" then prop(pkg, c, folder) else avatar(pkg, c, folder)
	end
	return actors
end

return Cast
