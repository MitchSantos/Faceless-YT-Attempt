--!nonstrict
-- Shared helpers for the Cubópolis Studio runtime (server Runner and client Camera both require this).
-- Coordinates: the package uses our Blender units on the ground plane (x, y), with -y toward the audience.
-- In Roblox that becomes X = x * studs, Z = -y * studs, so the audience side is +Z.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Util = {}

local cached = nil
function Util.package()
	if cached then
		return cached
	end
	local folder = ReplicatedStorage:WaitForChild("Cubopolis")
	local raw = require(folder:WaitForChild("Package"))
	cached = HttpService:JSONDecode(raw)
	return cached
end

function Util.P(pkg, x: number, y: number, height: number?): Vector3
	local s = pkg.studs
	return Vector3.new(x * s, height or 0, -y * s)
end

-- facing in degrees (0 = toward the audience, +Z) -> a unit look vector
function Util.faceDir(deg: number): Vector3
	local r = math.rad(deg or 0)
	return Vector3.new(math.sin(r), 0, math.cos(r))
end

function Util.color(hex: string?, fallback: Color3?): Color3
	if type(hex) ~= "string" then
		return fallback or Color3.new(1, 1, 1)
	end
	local ok, c = pcall(Color3.fromHex, hex)
	return if ok then c else (fallback or Color3.new(1, 1, 1))
end

function Util.part(props: { [string]: any }, parent: Instance?): BasePart
	local cls = props.Class or "Part"
	local p = Instance.new(cls)
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props do
		if k ~= "Class" then
			p[k] = v
		end
	end
	p.Parent = parent
	return p
end

-- where a place name (or [x, y] pair, or cast id) is, in studs
function Util.place(pkg, name): Vector3?
	if type(name) == "table" then
		return Util.P(pkg, name[1], name[2])
	end
	local p = pkg.places[name]
	if p then
		return Util.P(pkg, p[1], p[2])
	end
	return nil
end

function Util.flat(v: Vector3): Vector3
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 1e-4 then f.Unit else Vector3.new(0, 0, 1)
end

return Util
