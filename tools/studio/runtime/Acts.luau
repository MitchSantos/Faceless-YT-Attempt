--!nonstrict
-- Every act a stage can ask for, on real R15 rigs. Real Roblox animations for idle / walk / jump; poses
-- (point, shrug, arms up...) tween the shoulder and elbow joints directly, so they work even if an animation id
-- fails to load; knock-downs are real physics (the rig goes stiff and topples, the classic Roblox fall).
-- Every act is wrapped in pcall by Acts.run: one broken act never ruins a take.

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local Util = require(script.Parent.Util)
local Fx = require(script.Parent.Fx)

local Acts = {}
local pkg, actors

local function tween(inst, t, props, style, dir)
	local tw = TweenService:Create(inst, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

-- run fn(alpha) every frame for dur seconds (alpha 0..1), then fn(1)
local function over(dur: number, fn)
	local t0 = os.clock()
	local conn
	conn = RunService.Heartbeat:Connect(function()
		local a = math.clamp((os.clock() - t0) / math.max(dur, 1e-3), 0, 1)
		fn(a)
		if a >= 1 then
			conn:Disconnect()
		end
	end)
end

local function motor(model: Model, part: string, name: string): Motor6D?
	local p = model:FindFirstChild(part)
	return p and p:FindFirstChild(name)
end

local function setupRig(a)
	local m = a.model
	a.motors = {
		rs = motor(m, "RightUpperArm", "RightShoulder"), ls = motor(m, "LeftUpperArm", "LeftShoulder"),
		re = motor(m, "RightLowerArm", "RightElbow"), le = motor(m, "LeftLowerArm", "LeftElbow"),
		neck = motor(m, "Head", "Neck"), waist = motor(m, "UpperTorso", "Waist"),
	}
	a.c0 = {}
	for k, mo in a.motors do
		a.c0[k] = mo.C0
	end
	local anims = {}
	local list = {}
	for key, id in pkg.anims do
		if type(id) == "string" and string.sub(id, 1, 13) == "rbxassetid://" then
			local an = Instance.new("Animation")
			an.AnimationId = id
			anims[key] = an
			table.insert(list, an)
		end
	end
	pcall(ContentProvider.PreloadAsync, ContentProvider, list)
	for key, an in anims do
		local ok, track = pcall(a.animator.LoadAnimation, a.animator, an)
		if ok and track then
			a.tracks[key] = track
		end
	end
	if a.tracks.idle then
		a.tracks.idle.Looped = true
		a.tracks.idle:Play(0)
	end
end

-- joint offsets for each pose, as rotations on top of the rest C0 (rig faces -Z; +Z-rotation swings the right arm out)
local POSES = {
	rest = {},
	point = { rs = CFrame.Angles(1.45, 0, 0.12) },
	present = { rs = CFrame.Angles(1.0, 0, 0.45), ls = CFrame.Angles(1.0, 0, -0.45), re = CFrame.Angles(0.5, 0, 0), le = CFrame.Angles(0.5, 0, 0) },
	hold_out = { rs = CFrame.Angles(1.4, 0, 0.15), ls = CFrame.Angles(1.4, 0, -0.15) },
	arms_up = { rs = CFrame.Angles(0, 0, 2.7), ls = CFrame.Angles(0, 0, -2.7), re = CFrame.Angles(0.2, 0, 0), le = CFrame.Angles(0.2, 0, 0) },
	shrug = { rs = CFrame.Angles(0.2, 0, 0.45), ls = CFrame.Angles(0.2, 0, -0.45), re = CFrame.Angles(1.3, 0, 0), le = CFrame.Angles(1.3, 0, 0),
		neck = CFrame.Angles(0, 0, 0.18) },
	flinch = { rs = CFrame.Angles(0.9, 0, 0.6), ls = CFrame.Angles(0.9, 0, -0.6), re = CFrame.Angles(1.2, 0, 0), le = CFrame.Angles(1.2, 0, 0),
		waist = CFrame.Angles(-0.2, 0, 0) },
	explain = { rs = CFrame.Angles(0.6, 0, 0.2), re = CFrame.Angles(0.9, 0, 0) },
}

local function pose(a, name: string, hold: number?, t: number?)
	if not a.motors then
		return
	end
	local p = POSES[name] or {}
	for k, mo in a.motors do
		tween(mo, t or 0.22, { C0 = a.c0[k] * (p[k] or CFrame.new()) }, Enum.EasingStyle.Back)
	end
	if hold and name ~= "rest" then
		local token = {}
		a.pose_token = token
		a.pose_until = os.clock() + hold
		task.delay(hold, function()
			if a.pose_token == token then
				pose(a, "rest", nil, 0.3)
			end
		end)
	end
end

local function targetPos(arg): Vector3?
	if type(arg) == "string" and actors[arg] then
		return actors[arg].root.Position
	end
	return Util.place(pkg, arg)
end

local function faceTo(a, pos: Vector3, t: number?)
	local r = a.root
	if not r.Anchored then
		return
	end
	local here = r.Position
	local dir = Util.flat(pos - here)
	tween(r, t or 0.25, { CFrame = CFrame.lookAt(here, here + dir) })
end

local function ground(a, xz: Vector3): Vector3
	local h = if a.kind == "avatar" then a.up else a.root.Size.Y / 2
	return Vector3.new(xz.X, h, xz.Z)
end

function Acts.init(p, acts)
	pkg, actors = p, acts
	for _, a in actors do
		if a.kind == "avatar" then
			setupRig(a)
		end
	end
end

local H = {}

function H.pose(a, x)
	pose(a, x.arg or "rest", x.hold or 1.2)
end

function H.look(a, x)
	local p = targetPos(x.arg)
	if p then
		faceTo(a, p)
	end
end

function H.turn(a, x)
	local r = a.root
	if r.Anchored then
		tween(r, 0.3, { CFrame = r.CFrame * CFrame.Angles(0, math.rad(tonumber(x.arg) or 0), 0) })
	end
end

function H.walk(a, x)
	if not x._to then
		return
	end
	local r = a.root
	local from = r.Position
	local to = ground(a, Util.P(pkg, x._to[1], x._to[2]))
	local dur = math.max(x._dur or 1, 0.2)
	local dir = Util.flat(to - from)
	r.CFrame = CFrame.lookAt(from, from + dir)
	local tr = a.tracks.walk
	if tr then
		tr.Looped = true
		tr:Play(0.15)
		tr:AdjustSpeed(math.clamp(((to - from).Magnitude / dur) / 10, 0.6, 1.8))
	end
	tween(r, dur, { CFrame = CFrame.lookAt(to, to + dir) }, Enum.EasingStyle.Linear)
	a.busy_until = os.clock() + dur
	task.delay(dur, function()
		if tr then
			tr:Stop(0.2)
		end
	end)
end

function H.step_back(a, x)
	local r = a.root
	if not r.Anchored then
		return
	end
	local to = x._to and ground(a, Util.P(pkg, x._to[1], x._to[2])) or (r.Position - r.CFrame.LookVector * 1.2)
	tween(r, x._dur or 0.3, { CFrame = CFrame.lookAt(to, to + r.CFrame.LookVector) })
	if a.kind == "avatar" then
		pose(a, "flinch", 0.5, 0.12)
	end
end

function H.jump(a, x)
	local r = a.root
	if not r.Anchored then
		return
	end
	local base = r.CFrame
	if a.tracks.jump then
		a.tracks.jump:Play(0.05)
	end
	over(0.62, function(t)
		r.CFrame = base + Vector3.new(0, 4.2 * 4 * t * (1 - t), 0)
	end)
	task.delay(0.62, function()
		Fx.dust(base.Position - Vector3.new(0, a.up or 1, 0))
	end)
	a.busy_until = os.clock() + 0.7
end

function H.knocked_over(a, x)
	if a.kind ~= "avatar" or a.lying then
		return
	end
	local r = a.root
	local away = -r.CFrame.LookVector
	local src = x.from and actors[x.from]
	if src then
		away = Util.flat(r.Position - src.root.Position)
	end
	a.lying = true
	a.pre_look = Util.flat(r.CFrame.LookVector)
	a.humanoid.PlatformStand = true
	r.Anchored = false
	r.AssemblyLinearVelocity = away * 22 + Vector3.new(0, 16, 0)
	r.AssemblyAngularVelocity = away:Cross(Vector3.new(0, 1, 0)) * -9
	pose(a, "flinch", 0.8, 0.08)
	task.delay(0.55, function()
		Fx.dust(r.Position)
	end)
	a.busy_until = os.clock() + 1.2
end

function H.get_up(a, x)
	if a.kind ~= "avatar" or not a.lying then
		return
	end
	local r = a.root
	r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	r.Anchored = true
	local look = a.pre_look or Vector3.new(0, 0, 1)
	local stand = ground(a, r.Position)
	tween(r, 0.45, { CFrame = CFrame.lookAt(stand, stand + look) }, Enum.EasingStyle.Back)
	a.humanoid.PlatformStand = false
	a.lying = false
	a.busy_until = os.clock() + 0.5
end

local function nod(a, axis: string, n: number)
	local mo = a.motors and a.motors.neck
	if not mo then
		return
	end
	local c0 = a.c0.neck
	over(0.18 * n * 2, function(t)
		local s = math.sin(t * math.pi * 2 * n) * 0.28 * (1 - t)
		mo.C0 = c0 * (if axis == "x" then CFrame.Angles(s, 0, 0) else CFrame.Angles(0, s, 0))
	end)
end

function H.nod(a)
	nod(a, "x", 2)
end

function H.shake_head(a)
	nod(a, "y", 3)
end

function H.talk(a, x)
	-- a speaking head bobs a little, and on longer lines the speaker gestures (unless walking, falling, posing)
	if a.kind ~= "avatar" or a.lying then
		return
	end
	local mo = a.motors and a.motors.neck
	local dur = x.dur or 1
	if mo then
		local c0 = a.c0.neck
		over(dur, function(t)
			if not a.lying then
				mo.C0 = c0 * CFrame.Angles(math.sin(t * dur * 9) * 0.05 * (1 - t * 0.3), math.sin(t * dur * 4) * 0.06, 0)
			end
		end)
	end
	if dur > 0.8 and os.clock() > a.busy_until and os.clock() > (a.pose_until or 0) then
		pose(a, "explain", dur * 0.6, 0.3)
	end
end

-- Bop
function H.puff(a, x)
	if a.kind ~= "prop" then
		return
	end
	local b, base = a.root, a.base_size
	local dur = x.dur or 1
	local bottom = b.Position.Y - b.Size.Y / 2
	over(dur, function(t)
		local s = 1 + 0.9 * t ^ 1.6
		local j = 0.06 * t * (if math.floor(t * dur / 0.06) % 2 == 0 then 1 else -1)
		b.Size = Vector3.new(base.X * (s + j), base.Y * (s - j), base.Z * (s + j))
		b.CFrame = CFrame.new(b.Position.X, bottom + b.Size.Y / 2, b.Position.Z) * b.CFrame.Rotation
	end)
end

function H.deflate(a, x)
	if a.kind ~= "prop" then
		return
	end
	local b, base = a.root, a.base_size
	local bottom = b.Position.Y - b.Size.Y / 2
	local from = b.Size
	local dur = x.dur or 0.5
	over(dur, function(t)
		local k = 1 - (1 - t) ^ 3
		local s = from:Lerp(base * (1 + 0.08 * math.sin(t * math.pi * 3) * (1 - t)), k)
		b.Size = s
		b.CFrame = CFrame.new(b.Position.X, bottom + s.Y / 2, b.Position.Z) * b.CFrame.Rotation
	end)
end

function H.pop(a, x)
	if a.kind ~= "prop" then
		return
	end
	local b, base = a.root, a.base_size
	local center = b.Position
	Fx.burst(center, b.Color, math.max(b.Size.X, b.Size.Y))
	Fx.confetti(center + Vector3.new(0, 0.5, 0), 70, math.floor(x.t * 100))
	Fx.ring(center, "white")
	b.Transparency = 1
	a.gui.Enabled = false
	b.NameTag.Enabled = false
	b.Size = base
	b.CFrame = CFrame.new(center.X, base.Y / 2, center.Z) * b.CFrame.Rotation
	if x.back then
		task.delay(x.back, function()   -- the poof rule: back, unharmed, smug
			b.Transparency = 0
			a.gui.Enabled = true
			b.NameTag.Enabled = true
			b.Size = Vector3.new(base.X * 1.25, base.Y * 0.8, base.Z * 1.25)
			tween(b, 0.25, { Size = base }, Enum.EasingStyle.Back)
		end)
	end
end

function H.hop(a, x)
	local b = a.root
	if a.kind ~= "prop" then
		H.jump(a, x)
		return
	end
	local from = b.CFrame
	local to = if x._to then Util.P(pkg, x._to[1], x._to[2], from.Position.Y) else from.Position
	local dir = Util.flat(to - from.Position)
	local rot = if (to - from.Position).Magnitude > 0.2 then CFrame.lookAt(Vector3.zero, dir) else from.Rotation
	local base = a.base_size
	over(0.38, function(t)
		local p = from.Position:Lerp(to, math.clamp((t - 0.15) / 0.7, 0, 1))
		b.CFrame = CFrame.new(p + Vector3.new(0, 2.2 * 4 * t * (1 - t), 0)) * rot
		local sq = if t < 0.15 then 1 - t * 1.3 elseif t < 0.8 then 1.12 else 1 - (1 - t) * 0.8
		b.Size = Vector3.new(base.X / math.sqrt(sq), base.Y * sq, base.Z / math.sqrt(sq))
	end)
	task.delay(0.4, function()
		b.Size = base
	end)
end

-- effects
function H.aura(a, x)
	Fx.aura(a.root, x.arg, x.dur)
end

function H.sparkle(a, x)
	Fx.sparkle(a.head, x.arg)
end

function H.ring(a, x)
	Fx.ring(a.root.Position, x.arg)
end

function H.beam(a, x)
	Fx.beam(a.root.Position, x.arg, x.dur)
end

-- faces are decals in Roblox: blinks/brows/winks/frazzles are not acted (the client does flashes)
function H.blink() end
function H.brows() end
function H.wink() end
function H.frazzle() end
function H.flash() end

function Acts.run(x)
	local a = actors[x.who]
	local h = H[x["do"]]
	if not (a and h) then
		return
	end
	local ok, err = pcall(h, a, x)
	if not ok then
		warn(`[cubopolis] act {x["do"]} by {x.who} at {x.t}: {err}`)
	end
end

return Acts
