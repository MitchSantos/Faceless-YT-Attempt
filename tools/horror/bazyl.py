"""EP86: a bakery in an old town, the cellar under it, and what lives there.
x = 0 the cellar (you come down the steps from -Y, the vault runs to +Y), x = 1000 the bakery above, x = 2000 the street in front of it. Metres.
Sulphur yellow belongs to its eyes and to nothing else: no lamp, no cheese, no scarf."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import car as K
import detail as D
import eire as E
import gott as GT
import hag as H
import marche as MC
import mirador as MI
import murmur as MU
import ruban as RU
import salar as SA
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
RX, SX = 1000.0, 2000.0
BOY, GIRL = (0.50, 2.55, -0.12), (-0.58, 2.95, 0.20)            # where they stopped, and which way they were looking
FONT = VD.FONT


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _mat(name):
    """A plain material and everything needed to wire it up."""
    m = D.mat(name, (0.5, 0.5, 0.5), 0.8)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    for k in ("Base Color", "Normal"):
        for l_ in list(p.inputs[k].links):
            nt.links.remove(l_)
    return m, nt, p, nt.nodes.new("ShaderNodeTexCoord"), nt.links.new, nt.nodes.new


class Knob:
    """Something that takes a value and does nothing with it."""
    default_value = 0.0


# ---------------------------------------------------------------- what things are made of
def bricks(name, a, b_, mortar, damp=0.6, size=(0.235, 0.070), z0=0.0):
    """Old bricks, laid along the attributes su (metres round) and sv (metres along). Damp and pale with salt near the ground."""
    m, nt, p, tc, link, nn = _mat(name)
    at = []
    for k in ("su", "sv"):
        q = nn("ShaderNodeAttribute")
        q.attribute_name = k
        at.append(q)
    c = nn("ShaderNodeCombineXYZ")
    link(at[1].outputs["Fac"], c.inputs["X"]), link(at[0].outputs["Fac"], c.inputs["Y"])
    w = nn("ShaderNodeTexNoise")
    w.inputs["Scale"].default_value, w.inputs["Detail"].default_value = 7.0, 3
    link(c.outputs[0], w.inputs["Vector"])
    ad = nn("ShaderNodeVectorMath")
    ad.operation = "MULTIPLY_ADD"
    link(w.outputs["Color"], ad.inputs[0])
    ad.inputs[1].default_value = (0.022, 0.016, 0.0)
    link(c.outputs[0], ad.inputs[2])
    br = nn("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value, br.inputs["Mortar Smooth"].default_value = 0.0085, 0.35
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*a, 1), (*b_, 1), (*mortar, 1)
    link(ad.outputs[0], br.inputs["Vector"])
    n2 = nn("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 1.7, 6
    link(c.outputs[0], n2.inputs["Vector"])
    r2 = nn("ShaderNodeMapRange")
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value, r2.inputs["To Min"].default_value, r2.inputs["To Max"].default_value = 0.34, 0.66, 0.45, 1.25
    link(n2.outputs["Fac"], r2.inputs["Value"])
    mu = nn("ShaderNodeVectorMath")
    mu.operation = "SCALE"
    link(br.outputs["Color"], mu.inputs[0]), link(r2.outputs[0], mu.inputs["Scale"])
    geo, sep = nn("ShaderNodeNewGeometry"), nn("ShaderNodeSeparateXYZ")
    link(geo.outputs["Position"], sep.inputs[0])
    lo = nn("ShaderNodeMapRange")                               # salt and damp climb up from the floor
    lo.inputs["From Min"].default_value, lo.inputs["From Max"].default_value, lo.inputs["To Min"].default_value, lo.inputs["To Max"].default_value = z0 + 0.05, z0 + 1.0, damp, 0.0
    link(sep.outputs["Z"], lo.inputs["Value"])
    mm = nn("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    link(lo.outputs[0], mm.inputs[0]), link(n2.outputs["Fac"], mm.inputs[1])
    mx = nn("ShaderNodeMix")
    mx.data_type = "RGBA"
    link(mm.outputs[0], mx.inputs["Factor"]), link(mu.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.30, 0.31, 0.27, 1)
    link(mx.outputs[2], p.inputs["Base Color"])
    n3 = nn("ShaderNodeTexNoise")
    n3.inputs["Scale"].default_value, n3.inputs["Detail"].default_value = 46.0, 5
    link(c.outputs[0], n3.inputs["Vector"])
    h = nn("ShaderNodeMath")
    h.operation = "MULTIPLY_ADD"
    link(n3.outputs["Fac"], h.inputs[0])
    h.inputs[1].default_value = 0.35
    iv = nn("ShaderNodeMath")
    iv.operation = "SUBTRACT"
    iv.inputs[0].default_value = 1.0
    link(br.outputs["Fac"], iv.inputs[1]), link(iv.outputs[0], h.inputs[2])
    bu = nn("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.65, 0.010
    link(h.outputs[0], bu.inputs["Height"]), link(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.88
    return m


def feather(name, a, b_, tip):
    """A scruffy feather: uv x across, y along; attribute tint."""
    m, nt, p, tc, link, nn = _mat(name)
    uv = nn("ShaderNodeSeparateXYZ")
    link(tc.outputs["UV"], uv.inputs[0])
    at = nn("ShaderNodeAttribute")
    at.attribute_name = "tint"
    w = nn("ShaderNodeTexWave")
    w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value, w.inputs["Detail"].default_value = 9.0, 3.5, 2
    w.bands_direction = "DIAGONAL"
    link(tc.outputs["UV"], w.inputs["Vector"])
    r = nn("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*b_, 1), 1.0, (*tip, 1)
    e.new(0.55).color = (*a, 1)
    link(uv.outputs["Y"], r.inputs["Fac"])
    k = nn("ShaderNodeMath")
    k.operation = "MULTIPLY_ADD"
    link(w.outputs["Fac"], k.inputs[0])
    k.inputs[1].default_value = 0.45
    link(at.outputs["Fac"], k.inputs[2])
    mu = nn("ShaderNodeVectorMath")
    mu.operation = "SCALE"
    link(r.outputs[0], mu.inputs[0]), link(k.outputs[0], mu.inputs["Scale"])
    link(mu.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.62
    p.inputs["Sheen Weight"].default_value = 0.15
    return m


def peel(name, a, b_, red):
    """Plucked skin: goose bumps and wrinkles."""
    m, nt, p, tc, link, nn = _mat(name)
    n1, vo = nn("ShaderNodeTexNoise"), nn("ShaderNodeTexVoronoi")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 6.0, 5
    vo.inputs["Scale"].default_value = 95.0
    link(tc.outputs["Object"], n1.inputs["Vector"]), link(tc.outputs["Object"], vo.inputs["Vector"])
    r = nn("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.32, (*b_, 1), 0.70, (*red, 1)
    e.new(0.50).color = (*a, 1)
    link(n1.outputs["Fac"], r.inputs["Fac"]), link(r.outputs[0], p.inputs["Base Color"])
    h = nn("ShaderNodeMath")
    h.operation = "MULTIPLY_ADD"
    link(vo.outputs["Distance"], h.inputs[0])
    h.inputs[1].default_value = -0.8
    link(n1.outputs["Fac"], h.inputs[2])
    bu = nn("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.55, 0.004
    link(h.outputs[0], bu.inputs["Height"]), link(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.50
    return m


class Front:
    """Stone that spreads: everything nearer to a point than r is stone. Works on copies, so nobody else in town turns grey."""

    def __init__(self, tag, objs, grey=(0.300, 0.295, 0.275), keep=()):
        self.pt, self.r, done = [], [], {}
        for o in objs:
            if o.type not in ("MESH", "CURVE"):
                continue
            me = o.data
            for i, q in enumerate(me.materials):
                if q is None or q.name in keep or q.name.startswith("st_"):
                    continue
                if q.name not in done:
                    done[q.name] = self._turn(q, f"st_{tag}_{q.name}", grey)
                me.materials[i] = done[q.name]
        self.set(None)

    def _turn(self, old, name, grey):
        m = old.copy()
        m.name = name
        nt = m.node_tree
        nn, link = nt.nodes.new, nt.links.new
        out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL" and q.inputs["Surface"].links)
        src = out.inputs["Surface"].links[0].from_socket
        pr = next((q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"), None)
        geo, sub, ln = nn("ShaderNodeNewGeometry"), nn("ShaderNodeVectorMath"), nn("ShaderNodeVectorMath")
        sub.operation, ln.operation = "SUBTRACT", "LENGTH"
        pt = nn("ShaderNodeCombineXYZ")
        link(geo.outputs["Position"], sub.inputs[0]), link(pt.outputs[0], sub.inputs[1]), link(sub.outputs[0], ln.inputs[0])
        no = nn("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 17.0, 4
        link(geo.outputs["Position"], no.inputs["Vector"])
        wo = nn("ShaderNodeMath")
        wo.operation = "MULTIPLY_ADD"
        link(no.outputs["Fac"], wo.inputs[0])
        wo.inputs[1].default_value = 0.16
        link(ln.outputs["Value"], wo.inputs[2])
        r = nn("ShaderNodeValue")
        r.outputs[0].default_value = -10.0
        d = nn("ShaderNodeMath")
        d.operation = "SUBTRACT"
        link(r.outputs[0], d.inputs[0]), link(wo.outputs[0], d.inputs[1])
        f = nn("ShaderNodeMapRange")
        f.inputs["From Min"].default_value, f.inputs["From Max"].default_value = -0.012, 0.012
        link(d.outputs[0], f.inputs["Value"])
        st = nn("ShaderNodeBsdfPrincipled")
        n1, n2 = nn("ShaderNodeTexNoise"), nn("ShaderNodeTexNoise")
        tc = nn("ShaderNodeTexCoord")
        n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 120.0, 4
        n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 9.0, 6
        link(tc.outputs["Object"], n1.inputs["Vector"]), link(tc.outputs["Object"], n2.inputs["Vector"])
        a = nn("ShaderNodeMath")
        a.operation = "MULTIPLY_ADD"
        link(n1.outputs["Fac"], a.inputs[0])
        a.inputs[1].default_value = 0.55
        link(n2.outputs["Fac"], a.inputs[2])                    # about 0.78 in the middle
        bw = nn("ShaderNodeRGBToBW")
        if pr is not None and pr.inputs["Base Color"].links:
            link(pr.inputs["Base Color"].links[0].from_socket, bw.inputs[0])
        else:
            bw.inputs[0].default_value = tuple(pr.inputs["Base Color"].default_value) if pr is not None else (0.3, 0.3, 0.3, 1)
        sh = nn("ShaderNodeMapRange")                           # what was dark stays a little darker, as if it had been carved
        sh.inputs["From Min"].default_value, sh.inputs["From Max"].default_value, sh.inputs["To Min"].default_value, sh.inputs["To Max"].default_value = 0.0, 0.25, 0.62, 1.12
        link(bw.outputs[0], sh.inputs["Value"])
        k = nn("ShaderNodeMath")
        k.operation = "MULTIPLY"
        link(a.outputs[0], k.inputs[0]), link(sh.outputs[0], k.inputs[1])
        mu = nn("ShaderNodeVectorMath")
        mu.operation = "SCALE"
        mu.inputs[0].default_value = tuple(q * 1.25 for q in grey)
        link(k.outputs[0], mu.inputs["Scale"]), link(mu.outputs[0], st.inputs["Base Color"])
        st.inputs["Roughness"].default_value = 0.93
        bu = nn("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.50, 0.003
        link(a.outputs[0], bu.inputs["Height"]), link(bu.outputs[0], st.inputs["Normal"])
        mx = nn("ShaderNodeMixShader")
        link(f.outputs[0], mx.inputs[0]), link(src, mx.inputs[1]), link(st.outputs[0], mx.inputs[2]), link(mx.outputs[0], out.inputs["Surface"])
        self.pt.append(pt), self.r.append(r.outputs[0])
        return m

    def set(self, r=None, at=(0, 0, 0)):
        """r None: nobody is stone. r 99: all of it."""
        for q in self.pt:
            for i in range(3):
                q.inputs[i].default_value = at[i]
        for q in self.r:
            q.default_value = -10.0 if r is None else 1e6 if r >= 99 else r


def mats():
    m = VI.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["bz_brick"] = bricks("bz_brick", (0.200, 0.092, 0.060), (0.135, 0.064, 0.044), (0.150, 0.135, 0.115))
    m["bz_flag"] = K.wet(n("bz_flag", (0.120, 0.112, 0.100), 0.75, (0.072, 0.066, 0.060), 5, 0.5), 0.16, 0.60, 1.4)
    m["bz_stone"] = n("bz_stone", (0.260, 0.245, 0.215), 0.9, (0.170, 0.158, 0.138), 6, 0.45)
    m["bz_wood"], m["bz_woodx"], m["bz_woody"] = (U._wood("bz_wood" + a, (0.185, 0.110, 0.062), (0.095, 0.054, 0.030), a, 5.0, 0.35) for a in "zxy")
    m["bz_door"] = U._wood("bz_door", (0.095, 0.125, 0.095), (0.052, 0.072, 0.054), "z", 5.0, 0.35)
    m["bz_iron"] = g(met(n("bz_iron", (0.070, 0.068, 0.066), 0.5, (0.110, 0.066, 0.044), 24, 0.4), 0.7), 0.45, 0.5)
    m["bz_coat"] = n("bz_coat", (0.034, 0.040, 0.066), 0.95, (0.022, 0.026, 0.045), 300, 0.35)
    m["bz_cuff"] = n("bz_cuff", (0.330, 0.060, 0.090), 0.95, (0.245, 0.042, 0.066), 170, 0.6)
    m["bz_jean"], m["bz_boot"] = n("bz_jean", (0.070, 0.075, 0.090), 0.95, (0.048, 0.052, 0.064), 260, 0.3), g(n("bz_boot", (0.150, 0.066, 0.036), 0.45, (0.100, 0.044, 0.026), 12, 0.2), 0.40, 0.4)
    mir = m["bz_mirror"] = n("bz_mirror", (0.93, 0.94, 0.95), 0.03)
    q = mir.node_tree.nodes["Principled BSDF"]
    q.inputs["Metallic"].default_value, q.inputs["Roughness"].default_value = 1.0, 0.025
    for l_ in list(q.inputs["Normal"].links) + list(q.inputs["Base Color"].links):
        mir.node_tree.links.remove(l_)
    q.inputs["Base Color"].default_value = (0.93, 0.94, 0.95, 1)
    m["bz_copper"] = met(n("bz_copper", (0.560, 0.260, 0.130), 0.34, (0.380, 0.170, 0.085), 60, 0.2), 0.95)
    m["bz_thread"] = n("bz_thread", (0.420, 0.080, 0.110), 0.9)
    sk = lambda k, a: RU.skin(k, a, tuple(q * 0.86 for q in a), (a[0], a[1] * 0.62, a[2] * 0.60), tuple(q * 0.42 for q in a), 0.03)    # noqa: E731
    m["bz_sk"], m["bz_hd"], m["bz_nl"] = sk("bz_sk", (0.500, 0.325, 0.235)), sk("bz_hd", (0.500, 0.320, 0.230)), n("bz_nl", (0.600, 0.420, 0.340), 0.35)
    m["bz_sk2"], m["bz_hd2"], m["bz_nl2"] = sk("bz_sk2", (0.330, 0.190, 0.120)), sk("bz_hd2", (0.330, 0.190, 0.120)), n("bz_nl2", (0.470, 0.290, 0.220), 0.35)
    m["bz_sk3"], m["bz_hd3"] = sk("bz_sk3", (0.540, 0.365, 0.280)), sk("bz_hd3", (0.540, 0.360, 0.275))
    m["bz_hair"] = g(n("bz_hair", (0.110, 0.050, 0.022), 0.45, (0.165, 0.080, 0.036), 240, 0.05), 0.42, 0.4)
    m["bz_hair2"] = g(n("bz_hair2", (0.022, 0.015, 0.012), 0.45, (0.044, 0.030, 0.022), 240, 0.05), 0.42, 0.4)
    m["bz_hair3"] = g(n("bz_hair3", (0.260, 0.165, 0.085), 0.45, (0.340, 0.225, 0.120), 240, 0.05), 0.42, 0.4)
    m["bz_grn"], m["bz_iris"] = n("bz_grn", (0.075, 0.130, 0.090), 0.2, (0.040, 0.075, 0.055), 160), n("bz_iris", (0.080, 0.045, 0.024), 0.2, (0.045, 0.024, 0.013), 160)
    m["bz_jack"], m["bz_jackd"] = n("bz_jack", (0.050, 0.150, 0.120), 0.55, (0.038, 0.118, 0.094), 40, 0.10), n("bz_jackd", (0.022, 0.066, 0.054), 0.9, (0.016, 0.050, 0.041), 300, 0.3)
    m["bz_plum"], m["bz_plumd"] = n("bz_plum", (0.170, 0.055, 0.140), 0.9, (0.130, 0.042, 0.108), 300, 0.25), n("bz_plumd", (0.520, 0.500, 0.480), 0.95, (0.430, 0.410, 0.390), 200, 0.6)
    m["bz_ball"], m["bz_ballw"] = g(n("bz_ball", (0.560, 0.035, 0.030), 0.35, (0.480, 0.028, 0.026), 6, 0.03), 0.30, 0.45), g(n("bz_ballw", (0.640, 0.620, 0.580), 0.35), 0.30, 0.45)
    # the thing itself
    m["sa_pup"], m["bz_tooth"] = n("sa_pup", (0.004, 0.003, 0.003), 0.10), n("bz_tooth", (0.420, 0.370, 0.280), 0.5, (0.300, 0.250, 0.180), 60, 0.1)
    m["bz_fea"] = feather("bz_fea", (0.060, 0.046, 0.032), (0.120, 0.090, 0.060), (0.016, 0.026, 0.022))
    m["bz_skin"] = peel("bz_skin", (0.330, 0.175, 0.140), (0.240, 0.140, 0.120), (0.400, 0.120, 0.095))
    m["bz_comb"] = peel("bz_comb", (0.330, 0.026, 0.034), (0.200, 0.016, 0.030), (0.440, 0.050, 0.045))
    m["bz_beak"] = g(n("bz_beak", (0.110, 0.092, 0.070), 0.42, (0.050, 0.042, 0.034), 60, 0.3), 0.38, 0.5)
    m["bz_leg"] = g(n("bz_leg", (0.120, 0.125, 0.085), 0.55, (0.066, 0.070, 0.050), 80, 0.6), 0.50, 0.4)
    m["bz_scale"] = snake("bz_scale", (0.095, 0.105, 0.062), (0.040, 0.046, 0.030), (0.210, 0.190, 0.120))
    m["bz_eye"], q = V.emit("bz_eyem", (0.95, 0.53, 0.0), 1.0)
    q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.70, 0.52, 0.01, 1), 0.08
    m["bz_eyek"] = q.inputs["Emission Strength"]
    m["bz_eye2"], q = V.emit("bz_eyem2", (0.95, 0.53, 0.0), 1.0)
    q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.70, 0.52, 0.01, 1), 0.08
    m["bz_eyek2"] = q.inputs["Emission Strength"]
    return morefab(m)


def snake(name, a, dark, pale):
    """Scales along a tail: uv x round, y along."""
    m, nt, p, tc, link, nn = _mat(name)
    mp = nn("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (16, 60, 1)
    link(tc.outputs["UV"], mp.inputs["Vector"])
    vo = nn("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = 1.0, 0.35
    link(mp.outputs[0], vo.inputs["Vector"])
    r = nn("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.15, (*pale, 1), 0.62, (*dark, 1)
    e.new(0.35).color = (*a, 1)
    link(vo.outputs["Distance"], r.inputs["Fac"]), link(r.outputs[0], p.inputs["Base Color"])
    bu = nn("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.7, 0.006
    bu.invert = True
    link(vo.outputs["Distance"], bu.inputs["Height"]), link(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.42
    return m


# ---------------------------------------------------------------- the ugliest chicken there is
class Basil(SA.Bird):
    """A rooster's head on a plucked neck, eyes like a toad, half its feathers gone, and a snake where the tail should be. set() as in salar.Bird; .stone is its Front."""
    NT, NR = 90, 20

    def __init__(self, m, name="bz", seed=5, eye=""):
        mm = dict(m, sa_plate=m["bz_fea"], sa_core=m["bz_skin"], sa_corek=Knob(), sa_platek=Knob(), sa_eye=m["bz_eye" + eye], sa_eyek=m["bz_eyek" + eye], sa_beak=m["bz_beak"], sa_leg=m["bz_leg"], sa_claw=m["bz_beak"], sa_pup=m["sa_pup"],
                  sa_lid=m["bz_skin"], sa_nug=m["bz_beak"], sa_tongue=m["bz_comb"])
        r = np.random.default_rng(seed + 40)
        self.rg = r
        super().__init__(mm, name, seed)
        n = len(self.f)
        s_, a_ = self.f[:, 0], self.f[:, 1]
        bald = np.array([noise.noise((2.2 * C(a), 2.2 * S(a) + seed, 6.5 * s)) for s, a in zip(s_, a_)])
        self.gone = (s_ > 0.60) | (bald > 0.16 - 0.10 * (s_ > 0.52)) | (r.random(n) < 0.12)
        self.gone &= ~((s_ > 0.50) & (s_ < 0.585) & (bald < 0.30))      # a scruffy ruff where the neck begins
        self.up = np.where(r.random(n) < 0.16, r.uniform(0.25, 0.85, n), r.uniform(0.0, 0.10, n))       # some stand on end
        self.tw = r.normal(0, 0.22, n)
        self.wgone = [r.random(len(self.wf)) < np.array([0.42 if q[4] == 0 else 0.30 for q in self.wf]) for _ in range(2)]
        self.tgone = r.random(self.nt) < 0.45
        self.stone = Front(name, self.objs())
        bpy.data.objects.remove(self.nug)
        self.nug = H.empty(name + "_nug", self.head)
        self.hide()

    def _head(self):
        m, n, r = self.m, self.n, self.rg
        e = self.head = H.empty(n + "_head")
        prof = lambda y: np.interp(y, (-0.092, -0.080, -0.050, -0.010, 0.035, 0.066, 0.078), (0.018, 0.034, 0.048, 0.056, 0.050, 0.032, 0.008))    # noqa: E731
        rows = []
        for y in np.linspace(-0.092, 0.078, 40):
            w = float(prof(y))
            row = []
            for i in range(56):
                a = 2 * PI * i / 56
                q = 1 + 0.10 * noise.noise((3 * C(a), 3 * S(a), 40 * y)) + 0.05 * noise.noise((9 * C(a), 9 * S(a), 90 * y))
                row.append((C(a) * w * 0.94 * q, float(y), 0.010 * (1 - abs(y) / 0.09) + S(a) * w * q * (1.02 if S(a) > 0 else 0.96)))
            rows.append(row)
        D.loft(n + "_skull", rows, m["sa_lid"], e)
        for _ in range(26):                                     # warts
            a, y = r.uniform(-PI, PI), r.uniform(-0.07, 0.06)
            w = float(prof(y))
            q = SA.BY_ball(n + "_wart", r.uniform(0.0022, 0.0058), m["sa_lid"], e, 12, 8)
            q.location = (C(a) * w * 0.94, y, 0.008 + S(a) * w)

        def beak(nm, y0, L, h0, w0, hook, up, par, nseg=22):
            rows = []
            for j in range(nseg):
                u = j / (nseg - 1)
                w, h = w0 * (1 - u) ** 0.62 + 0.0018, h0 * (1 - u ** 1.5) ** 0.8 + 0.0018
                y, z = y0 - L * u, up * 0.002 - hook * u ** 2.6 + (0.012 * S(PI * min(1, u * 1.25)) if up > 0 else -0.003 * S(PI * u))
                sk = 0.012 * u ** 2 * (1 if up > 0 else -1.4)   # it does not close straight
                rows.append([(sk + C(a) * w * (1 + 0.05 * S(31 * u)), y, z + (S(a) * h if S(a) * up > 0 else S(a) * h * 0.16)) for a in [2 * PI * i / 28 for i in range(28)]])
            return D.loft(nm, rows, m["sa_beak"], par)
        beak(n + "_up", -0.070, 0.138, 0.034, 0.030, 0.034, 1, e)
        j_ = self.jaw = H.empty(n + "_jaw", e, (0, -0.052, -0.014))
        beak(n + "_lo", -0.020, 0.112, 0.018, 0.026, -0.010, -1, j_)
        for i, (u, s) in enumerate(((0.35, 1), (0.62, -1), (0.52, 1), (0.78, 1))):       # teeth nobody asked for
            q = lathe(n + "_tooth", [(0.0034, 0.0), (0.0030, 0.006), (0.0006, 0.014 + 0.003 * (i % 2))], m["bz_tooth"], j_ if i % 2 else e, (0, 0, 0), 12, True)
            y0, L = (-0.020, 0.112) if i % 2 else (-0.070, 0.138)
            q.location = (s * 0.026 * (1 - u) ** 0.62 * 0.85, y0 - L * u, (0.004 if i % 2 else -0.002 - 0.034 * u ** 2.6))
            q.rotation_euler = ((0.10 if i % 2 else PI - 0.10), 0.18 * s, 0)
        tng = []
        for u in np.linspace(0, 1, 26):                         # the tongue hangs out on one side
            w = 0.0130 * (1 - 0.35 * u) * math.sqrt(max(0.02, 1 - max(0, (u - 0.86) / 0.14) ** 2))
            x, y, z = 0.030 * sm((u - 0.40) / 0.4), -0.022 - 0.070 * sm(u / 0.6), 0.006 - 0.105 * max(0, u - 0.45) ** 1.3
            tng.append([(x + C(a) * w, y - (0.012 * u), z + S(a) * w * 0.35) for a in [2 * PI * i / 18 for i in range(18)]])
        self.tng = D.loft(n + "_tng", tng, m["sa_tongue"], j_)
        self.eyes, self.pup, self.lids = [], [], []
        for s in (-1, 1):                                       # toad eyes, on top and to the sides, one bigger than the other
            q = H.empty(n + "_eye", e, (s * 0.043, -0.034, 0.047))
            q.rotation_euler = (0.10, 0, s * (0.80 if s > 0 else 0.62))
            q.scale = (1.72,) * 3 if s > 0 else (1.42,) * 3
            SA.BY_ball(n + "_eyeb", 0.0205, m["sa_eye"], q)
            p = lathe(n + "_pup", [(0.0, 0.0012), (0.55, 0.0010), (0.98, 0.0), (1.0, -0.0008)], m["sa_pup"], q, (0, 0, 0), 32, False)
            self.pup.append(p)
            L_ = []
            for up in (1, -1):
                l_ = H.empty(n + "_lid", q)
                rows = [[(C(a) * 0.0222 * S(b_), -S(a) * 0.0222 * S(b_), up * 0.0222 * C(b_)) for a in [PI * (i / 24) for i in range(25)]] for b_ in np.linspace(0.05, PI / 2, 12)]
                D.loft(n + "_lidm", rows, m["sa_lid"], l_, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0012
                L_.append(l_)
            self.lids.append(L_)
            SA.BY_ring(n + "_brow", 0.0226, 0.0052, m["sa_lid"], q)
            SA.BY_ball(n + "_sock", 0.0245, m["sa_lid"], q, 24, 16).location = (0, 0.0105, -0.004)
            self.eyes.append(q)
        # the comb: too big, and it falls over
        cr = H.empty(n + "_cr", e, (0.0, 0.004, 0.050))
        nu, nv = 120, 26
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        hh = (0.030 + 0.062 * np.abs(np.sin(PI * np.clip(0.06 + 0.86 * u, 0, 1))) ** 0.8) * (0.50 + 0.50 * np.abs(np.sin(PI * (u * 5.0))) ** 0.55)
        L = hh * v
        th = (0.10 + 0.95 * u) * v ** 1.4                       # further back it falls further
        X = np.where(th > 1e-4, L * (1 - np.cos(th)) / np.maximum(th, 1e-4), 0)
        Z = np.where(th > 1e-4, L * np.sin(th) / np.maximum(th, 1e-4), L)
        Y = -0.075 + 0.150 * u + 0.030 * (u - 0.35) * v
        cg = SA.gridfast(n + "_comb", X + 0.0050 * np.sin(9 * u) * v, Y, Z - 0.004, m["bz_comb"], None)
        cg.parent = cr
        q = cg.modifiers.new("t", "SOLIDIFY")
        q.thickness, q.offset = 0.0095, 0.0
        self.crest = [cr]
        self.wat = []
        for s in (-1, 1):                                       # wattles
            w_ = H.empty(n + "_wt", e, (s * 0.016, -0.060, -0.030))
            rows = []
            for q in np.linspace(0, 1, 26):
                k = float(np.interp(q, (0, 0.15, 0.62, 0.88, 1.0), (0.006, 0.010, 0.021, 0.016, 0.002)))
                rows.append([(s * 0.012 * q + C(a) * k * 0.42, S(a) * k * (1 + 0.10 * S(20 * q)), -(0.112 if s > 0 else 0.090) * q) for a in [2 * PI * i / 24 for i in range(24)]])
            D.loft(n + "_wat", rows, m["bz_comb"], w_)
            self.wat.append(w_)
        P = []
        for _ in range(34):                                     # a few hairs that do not help
            a, y = r.uniform(0.2, PI - 0.2), r.uniform(-0.02, 0.066)
            w = float(prof(y))
            c = np.array((C(a) * w * 0.9, y, 0.008 + S(a) * w * 0.96))
            d = np.array((C(a) + 0.4 * r.normal(), 0.8 + 0.4 * r.normal(), S(a) + 0.3))
            d /= np.linalg.norm(d)
            q = np.linspace(0, 1, 7)[:, None]
            P.append(c + d * 0.045 * r.uniform(0.5, 1.3) * q + np.array((0, 0, -0.018)) * q ** 2)
        E.tubes(n + "_hairs", np.array(P), 0.00055, m["bz_fea"], e, 5)
        # the tail: a snake that got tired half way
        F = [(j * self.NR + i, j * self.NR + (i + 1) % self.NR, (j + 1) * self.NR + (i + 1) % self.NR, (j + 1) * self.NR + i) for j in range(self.NT - 1) for i in range(self.NR)]
        self.snk = E.solid(n + "_snake", np.zeros((self.NT * self.NR, 3)), F, m["bz_scale"], None)
        me = self.snk.data
        lay = me.uv_layers.new(name="UVMap")
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        lay.data.foreach_set("uv", np.stack([(idx % self.NR) / self.NR, (idx // self.NR) / self.NT], 1).astype(np.float32).ravel())
        self.nug = H.empty(n + "_nug", e)

    def objs(self):
        return [o for q in (self.root, self.head, self.snk, *[e for l_ in self.leg for e in l_]) for o in fam(q) if o.type != "EMPTY"]

    def hide(self):
        super().hide()
        self.snk.matrix_world = FAR

    def _co(self, o, X):
        if hasattr(self, "gone"):
            if o is self.coat:
                k = X.reshape(len(self.gone), -1, 3).copy()
                base = k[:, :5].mean(1, keepdims=True)          # its root
                d = k[:, -5:].mean(1, keepdims=True) - base
                sd = k[:, 4:5] - k[:, 0:1]
                nn = np.cross(sd, d)
                nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
                L = self.L_[None, :, None]
                ln = np.linalg.norm(d, axis=2, keepdims=True)
                sg = np.sign((nn * (base - np.array((0, -0.05, 0.62)))).sum(2, keepdims=True))
                k += nn * sg * (self.up[:, None, None] * ln * L ** 1.2) - d * (self.up[:, None, None] ** 2 * 0.45 * L)
                k += sd * (self.tw[:, None, None] * L * ln / (np.linalg.norm(sd, axis=2, keepdims=True) + 1e-9) * 0.6)
                k[self.gone] = base[self.gone]
                X = k.reshape(-1, 3)
            else:
                for i, q in enumerate(self.wing):
                    if o is q:
                        k = X.reshape(len(self.wf), -1, 3).copy()
                        k[self.wgone[i]] = k[self.wgone[i]][:, :1]
                        X = k.reshape(-1, 3)
                if o is self.tail:
                    k = X.reshape(self.nt, -1, 3).copy()
                    k[self.tgone] = k[self.tgone][:, :1]
                    X = k.reshape(-1, 3)
        super()._co(o, X)

    def set(self, M, t=0.0, pupil=0.8, eyes=1.0, curl=1.0, ground=None, slit=0.34, side=1, tuck=1.0, **kw):
        """As salar.Bird.set, with a snake behind it. eyes: how much they glow. side, tuck: where the snake lies, and how close."""
        glow_, eyes = eyes, eyes * 0.24
        kw.setdefault("glow", 0.0), kw.setdefault("power", 0.0), kw.setdefault("full", 0.42)
        super().set(M, t=t, pupil=pupil, eyes=eyes, **kw)
        self.lamp.data.energy = self.lamp2.data.energy = 0
        self.m["sa_eyek"].default_value = 0.55 * glow_
        for q in self.pup:                                      # a slit
            q.matrix_local = tr((0, -0.0202, 0)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((0.0125 * (slit + (1 - slit) * max(0.0, pupil - 1)), 0.0150, 1.0, 1))
        self.crest[0].rotation_euler = (0.05 * S(2.6 * t) + 0.12 * kw.get("jaw", 0.0), 0.10 * S(2.0 * t), 0)
        for i, q in enumerate(self.wat):
            q.rotation_euler = (0.10 * S(3.1 * t + i), 0.12 * S(2.4 * t + 2 * i), 0)
        P = self.tab[0]
        X_ = M.inverted() @ self.root.matrix_world
        p0 = X_ @ V3(P[0])
        q = np.linspace(0, 1, self.NT)
        pts = SA.catmull([tuple(p0 + V3((0, -0.12, 0.0))), tuple(p0 + V3((0.0, 0.06, -0.02))), (0.02, 0.62, 0.30), (0.10, 0.74, 0.085), (0.34, 0.86, 0.050), (0.62, 0.72, 0.046), (0.72, 0.42 + 0.06 * curl, 0.040), (0.56, 0.24, 0.036), (0.36, 0.30, 0.030)], self.NT)
        pts[:, 0] = side * tuck * pts[:, 0]
        pts[:, 0] += 0.030 * np.sin(9 * q - 2.6 * t * curl) * np.clip((q - 0.30) / 0.2, 0, 1)
        R = np.interp(q, (0, 0.10, 0.30, 0.55, 0.85, 1.0), (0.052, 0.062, 0.052, 0.040, 0.020, 0.004))
        T_ = np.gradient(pts, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        sd = np.cross(T_, (0, 0, 1.0))
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        for i in range(1, self.NT):
            if sd[i] @ sd[i - 1] < 0:
                sd[i] = -sd[i]
        up = np.cross(sd, T_)
        a = 2 * PI * np.arange(self.NR) / self.NR
        V_ = pts[:, None] + sd[:, None] * (np.cos(a)[None, :, None] * R[:, None, None]) + up[:, None] * (np.sin(a)[None, :, None] * R[:, None, None] * 0.92)
        self.snk.data.vertices.foreach_set("co", V_.reshape(-1, 3).astype(np.float32).ravel()), self.snk.data.update()
        self.snk.matrix_world = M


# ---------------------------------------------------------------- children, and the coat
TILE = 0.079


def _tile(size=TILE, th=0.007):
    """One mirror in a copper edge, face towards -Y, middle at the origin. One mesh, two materials."""
    a, b_ = size / 2, size / 2 - 0.0045
    P, F, M_ = [], [], []
    r0 = [(-a, th, -a), (a, th, -a), (a, th, a), (-a, th, a)]
    r1 = [(-a, 0.001, -a), (a, 0.001, -a), (a, 0.001, a), (-a, 0.001, a)]
    r2 = [(-b_, -0.0014, -b_), (b_, -0.0014, -b_), (b_, -0.0014, b_), (-b_, -0.0014, b_)]
    r3 = [(-b_, -0.0008, -b_), (b_, -0.0008, -b_), (b_, -0.0008, b_), (-b_, -0.0008, b_)]
    P = r0 + r1 + r2 + r3
    for k in range(3):
        for i in range(4):
            j = (i + 1) % 4
            F.append((4 * k + i, 4 * k + j, 4 * k + 4 + j, 4 * k + 4 + i)), M_.append(1)
    F.append((12, 13, 14, 15)), M_.append(0)
    F.append((3, 2, 1, 0)), M_.append(1)
    return P, F, M_


def tilemesh(m, name, places, size=TILE):
    """places: matrices; the tile looks along their -Y."""
    P, F, M_ = _tile(size)
    V_, F_, G_ = [], [], []
    for q in places:
        n = len(V_)
        V_ += [tuple(q @ V3(p)) for p in P]
        F_ += [tuple(n + i for i in f) for f in F]
        G_ += M_
    me = bpy.data.meshes.new(name)
    me.from_pydata(V_, [], F_)
    me.materials.append(m["bz_mirror"]), me.materials.append(m["bz_copper"])
    me.polygons.foreach_set("material_index", G_)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def _on(tab, a, z, out=0.004, folds=0.0):
    """A frame on the coat: -Y looks away from it, Z up along it."""
    c = VI._round(tab, a, z, folds)
    da = VI._round(tab, a + 0.02, z, folds) - VI._round(tab, a - 0.02, z, folds)
    dz = VI._round(tab, a, z + 0.01, folds) - VI._round(tab, a, z - 0.01, folds)
    n = da.cross(dz).normalized()
    if n.dot(V3((S(a), -C(a), 0))) < 0:
        n = -n
    up = (dz - n * dz.dot(n)).normalized()
    x = up.cross(n).normalized()                                # x, y = -n, z = up
    y = -n
    x = y.cross(up).normalized()
    p = c + n * out
    return Matrix(((x.x, y.x, up.x, p.x), (x.y, y.y, up.y, p.y), (x.z, y.z, up.z, p.z), (0, 0, 0, 1)))


def cap(m, p, key, pom=None, nm="bz_cap"):
    """A knitted hat with a rolled rim."""
    prof = [(0.1025 * C(a) ** 0.72, 0.020 + 0.112 * S(a)) for a in np.linspace(0, PI / 2 - 0.02, 18)]
    q = tr((0, 0.017, 0.022)) @ rot(-0.16, 4, "X") @ Matrix.Diagonal((1.05, 1.19, 1.05, 1))
    c = lathe(nm, prof, m[key], p.h.head, (0, 0, 0), 72, False)
    c.matrix_local = q
    c = lathe(nm + "r", [(0.099, 0.002), (0.108, 0.002), (0.1105, 0.020), (0.108, 0.043), (0.100, 0.045)], m[key], p.h.head, (0, 0, 0), 72, False)
    c.matrix_local = q
    if pom:
        r = np.random.default_rng(3)
        d = r.normal(size=(900, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        L = np.linspace(0, 1, 4)[None, :, None]
        E.tubes(nm + "p", np.array((0, 0.034, 0.158))[None, None] + d[:, None] * (0.008 + 0.022 * r.uniform(0.85, 1.1, (900, 1, 1)) * L), 0.0011, m[pom], p.h.head, 4)
    return p


def me_(m, k=0.80):
    """Me, the smallest one: a raspberry hat, and the coat. Forty mirrors on the front (28 on the coat, 6 on each sleeve). One on the back."""
    p = VI._kid(m, "me86", k, "bz_sk", "bz_hd", "bz_nl", "bz_grn", "bz_hair", "bz_coat", "bz_boot", "bz_jean", False)
    MC.boots(p, m, "bz_boot", 0.235), VI._dress(p, m, "bz_coat", VI.COAT, "bz_cuff", 0.0, 0.0, 1.0)
    g, zs = p.g.root, p.g.zs
    r = random.Random(4)
    at = []
    for z in [1.186 - 0.0905 * i for i in range(7)]:
        w = float(np.interp(z, [q[0] for q in VI.COAT[::-1]], [q[1] for q in VI.COAT[::-1]]))
        for c in (-1.5, -0.5, 0.5, 1.5):
            x = c * 0.0865
            a = math.asin(min(0.98, (abs(x) / w) ** (1 / 0.92))) * (1 if x > 0 else -1)
            at.append(_on(VI.COAT, a, z, 0.0085) @ rot(r.uniform(-0.05, 0.05), 4, "Y") @ rot(r.uniform(-0.05, 0.05), 4, "X") @ rot(r.uniform(-0.05, 0.05), 4, "Z"))
    p.front, p.at = tilemesh(m, "me86_front", at), at
    p.front.parent = g
    p.back = tilemesh(m, "me86_back", [_on(VI.COAT, PI, 1.060, 0.0085)], 0.128)
    p.back.parent = g
    p.backm = _on(VI.COAT, PI, 1.060, 0.0085)
    co = lathe("me86_coll", [(0.070, -0.030), (0.100, -0.034), (0.118, -0.022), (0.122, -0.002), (0.117, 0.018), (0.106, 0.034), (0.092, 0.043), (0.080, 0.042), (0.072, 0.030)], m["bz_cuff"], g, (0, 0.002, zs + 0.004), 60, False)
    co.scale = (1.06, 1.0, 1.0)
    p.tiles = [[tilemesh(m, f"me86_t{i}{j}", [Matrix()], TILE * 0.98) for j in range(6)] for i in range(2)]
    cap(m, p, "bz_cuff", "bz_cuff", "me86_cap")
    stand, hide = p.stand, p.hide

    def go(*a, **kw):
        M = stand(*a, **kw)
        R = M.to_3x3().normalized()
        for i, s in enumerate((-1, 1)):
            h = p.g.hands[i]
            sh, el, wb = M @ V3((s * 0.146, 0.0, 1.238)), p.g.arms[i][1].matrix_world.translation.copy(), h.root.matrix_world @ V3((0, 0, -0.060))
            sh2 = p.g.arms[i][0].matrix_world.translation.copy()
            P = [M @ V3((s * 0.100, 0.0, 1.236)), sh, sh2.lerp(el, 0.42) + R @ V3((s * 0.006 * k, 0, 0)), el, el.lerp(wb, 0.62), wb, h.root.matrix_world @ V3((0, 0, -0.006))]
            C_ = D.bez(P, 60)
            sg = [0.0]
            for b0, b1 in zip(C_, C_[1:]):
                sg.append(sg[-1] + (b1 - b0).length)
            want = [0.105 * k + 0.089 * k * j for j in range(6)]
            tot = sg[-1]
            pal = -(h.root.matrix_world.to_3x3().normalized() @ V3((0, 1, 0)))
            for j, w in enumerate(want):
                w = w * min(1.0, (tot - 0.062 * k) / want[-1])
                q = min(59, max(1, int(np.searchsorted(sg, w))))
                c, d = C_[q], (C_[min(60, q + 2)] - C_[max(0, q - 2)]).normalized()
                f = R @ V3((s * 0.42, -0.90, 0.10))             # outwards and to the front
                n_ = (f - d * f.dot(d))
                n_ = n_.normalized() if n_.length > 0.25 else (R @ V3((s, 0, 0.2)) - d * (R @ V3((s, 0, 0.2))).dot(d)).normalized()
                rad = float(np.interp(w / tot, (0, 0.25, 0.6, 1.0), (0.058, 0.063, 0.055, 0.042))) * k + 0.006
                z_, y_ = -d, -n_
                x_ = y_.cross(z_).normalized()
                pt = c + n_ * rad
                p.tiles[i][j].matrix_world = Matrix(((x_.x, y_.x, z_.x, pt.x), (x_.y, y_.y, z_.y, pt.y), (x_.z, y_.z, z_.z, pt.z), (0, 0, 0, 1))) @ Matrix.Scale(k, 4)
        p.pal = pal
        p.M = M
        return M
    p.stand = go

    def gone():
        hide()
        for q in p.tiles:
            for o in q:
                o.matrix_world = FAR
    p.hide = gone
    ob = p.objs
    p.objs = lambda: ob() + [o for q in p.tiles for o in q]
    p.hide()
    return p


def ball(m, nm="bz_ballo", r=0.115):
    """A rubber ball, red with one white band."""
    o = SA.BY_ball(nm, r, m["bz_ball"], None, 48, 32)
    o.data.materials.append(m["bz_ballw"])
    for q in o.data.polygons:
        if abs(q.center.z) < 0.17 * r:
            q.material_index = 1
    return o


def olek(m, k=0.84):
    """The boy with the two fingers: a bottle green jacket."""
    p = VI._kid(m, "ole", k, "bz_sk2", "bz_hd2", "bz_nl2", "bz_iris", "bz_hair2", "bz_jack", "vi_shoe", "bz_jean", False)
    VI._dress(p, m, "bz_jack", VI.PUFF, "bz_jackd", 0.0, 0.10, 1.02)
    g, zs = p.g.root, p.g.zs
    D.tube("ole_zip", [VI._round(VI.PUFF, 0.0, z, 0, 0.10) * 1.006 for z in np.linspace(1.28, 0.745, 60)], 0.0045, m["bz_jackd"], g)
    lathe("ole_coll", [(0.074, -0.034), (0.106, -0.034), (0.120, -0.010), (0.116, 0.020), (0.104, 0.046), (0.090, 0.050), (0.078, 0.036)], m["bz_jack"], g, (0, 0.002, zs + 0.004), 56, False)
    p.stone = Front("ole", p.objs())
    p.hide()
    return p


def zosia(m, k=0.80):
    """The girl with the ball: a plum coat."""
    p = VI._kid(m, "zos", k, "bz_sk3", "bz_hd3", "bz_nl", "bz_iris", "bz_hair3", "bz_plum", "bz_boot", "bz_jean", True)
    MC.boots(p, m, "bz_boot", 0.235), VI._dress(p, m, "bz_plum", VI.COAT, "bz_plumd", 0.035)
    g, zs = p.g.root, p.g.zs
    co = lathe("zos_coll", [(0.070, -0.030), (0.100, -0.034), (0.118, -0.022), (0.122, -0.002), (0.117, 0.018), (0.106, 0.034), (0.092, 0.043), (0.080, 0.042), (0.072, 0.030)], m["bz_plumd"], g, (0, 0.002, zs + 0.004), 60, False)
    co.scale = (1.06, 1.0, 1.0)
    p.ball = ball(m, "zos_ball")
    p.stone = Front("zos", p.objs() + [p.ball])
    old = p.hide

    def gone():
        old()
        p.ball.matrix_world = FAR
    p.hide = gone
    p.hide()
    return p


# how they were standing when it looked at them
SCARED, SCARED2 = dict(lids=1.30, smile=-0.55, jaw=1.45), dict(lids=1.25, smile=-0.35, jaw=0.60)


def stood(p, at):
    return tr((at[0], at[1], 0)) @ rot(at[2], 4, "Z") @ Matrix.Scale(p.k, 4)


def _own(M_, p, d, n):
    """A hand in somebody's own frame, but not smaller than it is."""
    R = M_.to_3x3().normalized()
    return B.grip(M_ @ V3(p), R @ V3(d), R @ V3(n))


def ballhands(z):
    r = 0.115 / z.k
    return tuple(_own(stood(z, GIRL), (s * (r + 0.012), -0.155, 0.94), (-s * 0.1, -1, 0.1), (-s, 0.1, 0)) for s in (-1, 1))


def petrify(o, z, face=None, hold=1.0):
    """Both children where they stopped. face: another one for the boy."""
    o.g.hands[0].sign("V")
    M_ = stood(o, BOY)
    o.stand(*BOY, face=face or SCARED, hands=(_own(M_, (-0.30, -0.20, 1.42), (-0.02, -0.10, 1), (0.05, -1, -0.1)), None), hint=(0.7, 0.2, -0.7))
    M_ = stood(z, GIRL)
    c, r = V3((0, -0.215, 0.96)), 0.115 / z.k
    z.stand(*GIRL, face=SCARED2, hands=ballhands(z))
    z.ball.matrix_world = M_ @ tr(c) @ rot(0.5, 4, "X") @ Matrix.Scale(1 / z.k, 4)


# ---------------------------------------------------------------- the two men
def man(m, name, k, skin, shirt, trous, hair, sculpt, warp, seed, hat="bz_white"):
    return BT.Homem(dict(m, leath=m["bz_boot"], menail=m["bz_nl"], iris=m["bz_grn"], bhair=m[hair], ivory=m["bz_ivory"]), name, k, skin, shirt, trous, hair, sculpt, warp, hat, seed, 0)


def nohat(p):
    for o in list(p.hat.children_recursive):
        bpy.data.objects.remove(o)


def apron(m, g, key, lo=0.42, wide=1.0):
    rows = []
    for z in np.linspace(lo, 1.18, 30):
        w = wide * float(np.interp(z, (0.42, 0.95, 1.0, 1.18), (0.228, 0.208, 0.155, 0.108)))
        rows.append([(w * q, -0.171 - 0.012 * C(q * 1.2) + 0.076 * abs(q) ** 2.4 + 0.005 * S(9 * q + 5 * z), z) for q in np.linspace(-1, 1, 34)])
    D.loft("apr", rows, m[key], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    for s in (-1, 1):
        D.tube("apr_s", D.bez([V3((s * 0.100, -0.170, 1.172)), V3((s * 0.104, -0.156, 1.24)), V3((s * 0.092, -0.108, 1.300)), V3((s * 0.076, -0.045, 1.330)), V3((s * 0.060, 0.02, 1.335))], 14), 0.0085, m[key], g.root)


class Baker:
    """The baker: flour to the elbows, a white cap like a pancake, cheeks from the oven."""

    def __init__(self, m):
        p = self.p = man(m, "bbk", 1.06, (0.500, 0.310, 0.225), "bz_white", "bz_check", "bz_hair3", "deacon", (((0.050, -0.055, -0.050), (0.012, -0.004, 0.0), 0.034), ((0.0, -0.105, -0.020), (0.0, -0.007, -0.002), 0.024), ((0.0, -0.080, -0.095), (0, -0.004, -0.004), 0.030)), 14)
        nohat(p)
        apron(m, p.g, "bz_apr", 0.44, 1.04)
        rows = []
        for q, z in ((0.0880, 0.030), (0.0915, 0.031), (0.0935, 0.060), (0.0990, 0.078), (0.1120, 0.094), (0.1140, 0.108), (0.1060, 0.119), (0.0750, 0.127), (0.0300, 0.131), (0.0001, 0.132)):
            w = 0.003 if q > 0.095 else 0
            rows.append([(C(a) * (q + w * S(11 * a)), 0.014 + S(a) * (q + w * S(11 * a)) * 1.12, z + 0.012 * S(a) * min(1, q / 0.09)) for a in [2 * PI * i / 88 for i in range(88)]])
        D.loft("bbk_cap", rows, m["bz_white"], p.h.head, cap=False)
        self.k, self.g, self.h = p.k, p.g, p.h
        self.hide()

    def pose(self, M, face=None, **kw):
        self.p.pose(M, face, None, **kw)
        self.eye = self.p.eye

    def hide(self):
        self.p.hide()

    def objs(self):
        return self.p.objs()


class Glazier:
    """The glazier: seventy, round glasses, a leather apron, four pins between his lips."""

    def __init__(self, m):
        p = self.p = man(m, "bgl", 1.00, (0.455, 0.290, 0.210), "bz_shirt", "bz_jean", "bz_grey", "gramps", (((0.0, -0.105, -0.020), (0, 0.003, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.003, -0.002, 0.0), 0.026)), 27)
        nohat(p)
        apron(m, p.g, "bz_leath", 0.36, 1.02)
        h = p.h.head
        for s in (-1, 1):
            q = SA.BY_ring("bgl_gl", 0.0245, 0.0016, m["bz_iron"], h, 44, 10)
            q.location, q.rotation_euler = (s * 0.0335, -0.1045, 0.004), (0, 0, s * 0.16)
            D.tube("bgl_arm", [V3((s * 0.057, -0.100, 0.007)), V3((s * 0.086, -0.060, 0.010)), V3((s * 0.092, 0.004, 0.012))], 0.0014, m["bz_iron"], h)
        D.tube("bgl_br", D.bez([V3((-0.0105, -0.108, 0.006)), V3((0, -0.1125, 0.010)), V3((0.0105, -0.108, 0.006))], 8), 0.0014, m["bz_iron"], h)
        self.pins = H.empty("bgl_pins", h)
        for i in range(4):
            x = -0.011 + 0.0072 * i
            a, b_ = V3((x, -0.092, -0.0455)), V3((x * 1.9, -0.124, -0.0490 - 0.0015 * (i % 2)))
            D.tube("bgl_pin", [a, b_], 0.00062, m["bz_steel"], self.pins)
            SA.BY_ball("bgl_pinh", 0.0021, m["bz_ball" if i % 2 else "bz_ballw"], self.pins, 14, 10).location = b_
        rows = []                                               # a tape measure round his neck
        P = D.bez([V3((-0.078, -0.166, 1.02)), V3((-0.088, -0.160, 1.20)), V3((-0.085, -0.080, 1.350)), V3((-0.020, 0.055, 1.395)), V3((0.060, 0.030, 1.385)), V3((0.088, -0.090, 1.345)), V3((0.092, -0.160, 1.20)), V3((0.086, -0.168, 1.08))], 60)
        for i, c in enumerate(P):
            t = (P[min(60, i + 1)] - P[max(0, i - 1)]).normalized()
            n_ = V3((c.x * 0.3, c.y - 0.02, 0.35 if c.z > 1.3 else 0.0)).normalized()
            w = t.cross(n_).normalized() * 0.0085
            rows.append([tuple(c + n_ * 0.006 - w), tuple(c + n_ * 0.006 + w)])
        D.loft("bgl_tape", rows, m["bz_tape"], p.g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0015
        self.k, self.g, self.h = p.k, p.g, p.h
        self.hide()

    def pose(self, M, face=None, **kw):
        self.p.pose(M, face, None, **kw)
        self.eye = self.p.eye

    def hide(self):
        self.p.hide()

    def objs(self):
        return self.p.objs()


def tourist(m, name, k, skin, shirt, trous, hair, sculpt, warp, seed):
    """Somebody on a city trip: a hand that knows the sign."""
    p = man(m, name, k, skin, shirt, trous, hair, sculpt, warp, seed)
    nohat(p)
    old = p.g.hands[0]
    sk = p.h_skin = [q for q in bpy.data.materials if q.name.startswith(name + "_skin")][0]
    for o in fam(old.root):
        bpy.data.objects.remove(o)
    if old in B.Hand.ALL:
        B.Hand.ALL.remove(old)
    q = p.g.hands[0] = VI.Sign(name + "_v", sk, m["bz_nl"], s=1, size=1.04, knob=0.03, arm=0.05)
    q.sign("V")
    return p


# ---------------------------------------------------------------- the cellar
W2, SPR, CRN = 2.1, 1.0, 1.55                                  # half the width, where the vault begins, how far it rises
Y0, Y1 = -1.6, 7.0
STEP = (0.28, 0.20)                                             # tread, riser: ten of them


def vault(s):
    """The profile of the vault: metres along it -> x, z. 0 is the floor on the left."""
    n = 400
    p = [(-W2, 0.0), (-W2, SPR)] + [(-W2 * C(a), SPR + CRN * S(a)) for a in np.linspace(0, PI, n)] + [(W2, 0.0)]
    p = np.array(p)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    return np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1]), d[-1]


def bumpy(X, Y, Z, amp, f=2.2, seed=0.0):
    q = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1) * f
    return amp * np.array([noise.noise((a + seed, b_, c)) + 0.4 * noise.noise((3 * a, 3 * b_ + seed, 3 * c)) for a, b_, c in q]).reshape(X.shape)


def barrel(m, par, at, r=0.30, h=0.78, tilt=None, nm="bz_bar"):
    e = H.empty(nm, par, at)
    if tilt:
        e.rotation_euler = tilt
    pr = lambda z: r * (0.84 + 0.16 * abs(S(PI * z / h)) ** 0.8)    # noqa: E731
    rows = []
    for z in np.linspace(0, h, 22):
        rows.append([(C(a) * pr(z) * (1 - 0.018 * (abs(S(11 * a)) < 0.10)), S(a) * pr(z) * (1 - 0.018 * (abs(S(11 * a)) < 0.10)), z) for a in [2 * PI * i / 132 for i in range(132)]])
    D.loft(nm + "b", rows, m["bz_wood"], e, cap=False)
    lathe(nm + "t", [(0.0001, h - 0.035), (pr(h) * 0.95, h - 0.035), (pr(h) * 0.96, h - 0.004), (pr(h) * 1.0, h)], m["bz_woodx"], e, (0, 0, 0), 60, False)
    for z in (0.035, 0.18, h - 0.18, h - 0.035):
        q = pr(z) + 0.003
        lathe(nm + "h", [(q, z - 0.022), (q + 0.004, z - 0.020), (q + 0.004, z + 0.020), (q, z + 0.022)], m["bz_iron"], e, (0, 0, 0), 60, False)
    return e


class Cellar:
    """The vault under the bakery, ten steps down from a lit door."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("bz_cel")
        _, _, L = vault(0.0)
        s, y = np.meshgrid(np.linspace(0, L, 150), np.linspace(Y0, Y1, 130))
        X, Z, _ = vault(s)
        b_ = bumpy(X, y, Z, 0.020)
        nx, nz = X / W2, np.clip((Z - SPR) / CRN, 0, 1)
        SA.gridfast("bc_vault", X + nx * b_, y, Z + nz * b_, m["bz_brick"], dict(su=s, sv=y)).parent = r
        x, y = np.meshgrid(np.linspace(-W2 - 0.05, W2 + 0.05, 130), np.linspace(-1.72, Y1 + 0.05, 220))
        SA.gridfast("bc_floor", x, y, bumpy(x, y, 0 * x, 0.012, 1.6, 7.0) - 0.004, m["bz_flag"]).parent = r
        for nm, y0, holes in (("bc_end", Y1, None), ("bc_front", Y0, True)):
            parts = [(-W2, W2, 0.0, 2.6)] if not holes else [(-W2, -0.62, 0.0, 2.6), (0.62, W2, 0.0, 2.6), (-0.62, 0.62, 1.98, 2.6)]
            for x0, x1, z0, z1 in parts:
                x, z = np.meshgrid(np.linspace(x0, x1, max(4, int((x1 - x0) / 0.05))), np.linspace(z0, z1, max(4, int((z1 - z0) / 0.05))))
                SA.gridfast(nm, x, y0 + bumpy(x, 0 * x + y0, z, 0.012) * (1 if y0 > 0 else -1), z, m["bz_brick"], dict(su=z, sv=x)).parent = r
        # the shaft of the stairs
        n, (tr_, ri) = 10, STEP
        ye, zt = -1.70 - n * tr_, n * ri
        for sx in (-1, 1):
            y, z = np.meshgrid(np.linspace(Y0 + 0.02, ye - 0.9, 70), np.linspace(0.0, zt + 2.2, 80))
            SA.gridfast("bc_shaft", sx * (0.62 + 0 * y) + sx * 0.4 * bumpy(y, z, 0 * y + sx, 0.012), y, z, m["bz_brick"], dict(su=z, sv=y)).parent = r
        x, y = np.meshgrid(np.linspace(-0.66, 0.66, 12), np.linspace(Y0 + 0.02, ye, 50))
        SA.gridfast("bc_slope", x, y, 1.98 + np.clip((Y0 - 0.04 - y) / (n * tr_ - 0.04), 0, 1) * zt, m["bz_brick"], dict(su=y, sv=x)).parent = r
        for i in range(n):
            z1, y0 = (i + 1) * ri, -1.70 - i * tr_
            bx("bc_step", (0, y0 - tr_ / 2 - 0.02, z1 - ri / 2 - 0.05), (1.26, tr_ + 0.06, ri + 0.10), m["bz_stone"], r, 0.018)
        bx("bc_land", (0, ye - 0.55, zt - 0.05), (1.26, 1.1, 0.10), m["bz_stone"], r, 0.01)
        mt, k = V.emit("bz_uplight", (1.0, 0.58, 0.28), 1.0)
        self.up = k.inputs["Emission Strength"]
        bx("bc_beyond", (0, ye - 0.95, zt + 1.05), (1.30, 0.02, 2.15), mt, r, 0.0)
        for sx in (-1, 1):
            bx("bc_jamb", (sx * 0.555, ye - 0.05, zt + 1.0), (0.13, 0.16, 2.0), m["bz_wood"], r, 0.012)
        bx("bc_lint", (0, ye - 0.05, zt + 1.98), (1.24, 0.16, 0.16), m["bz_woodx"], r, 0.012)
        for z0, z1 in ((0.35, zt + 0.75),):                     # an iron rail on the wall
            D.tube("bc_rail", [V3((0.560, -1.75, z0 + 0.55)), V3((0.560, ye + 0.1, z1 + 0.15))], 0.016, m["bz_iron"], r)
        # a window at the far end, under the ceiling
        mt, k = V.emit("bz_moonpane", (0.20, 0.36, 0.72), 1.0)
        self.win = k.inputs["Emission Strength"]
        bx("bc_pane", (0.0, Y1 - 0.022, 1.86), (0.74, 0.02, 0.44), mt, r, 0.0)
        for a in (-0.40, 0.40):
            bx("bc_wfr", (a, Y1 - 0.05, 1.86), (0.09, 0.12, 0.56), m["bz_stone"], r, 0.012)
        for z in (1.60, 2.12):
            bx("bc_wfr", (0, Y1 - 0.05, z), (0.89, 0.12, 0.09), m["bz_stone"], r, 0.012)
        for i in range(5):
            D.tube("bc_bar", [V3((-0.24 + 0.12 * i, Y1 - 0.06, 1.62)), V3((-0.24 + 0.12 * i, Y1 - 0.06, 2.10))], 0.010, m["bz_iron"], r)
        # things people keep down here
        barrel(m, r, (-1.62, -0.95, 0)), barrel(m, r, (-1.66, -0.10, 0), 0.27, 0.70), barrel(m, r, (1.60, 4.55, 0)), barrel(m, r, (1.58, 5.35, 0), 0.28, 0.74)
        for y, z in ((3.6, 0.55), (3.6, 1.02)):
            bx("bc_shelf", (-1.83, y, z), (0.36, 1.9, 0.035), m["bz_woody"], r, 0.006)
            for i in range(9):
                yy = y - 0.80 + 0.20 * i + rng.uniform(-0.02, 0.02)
                h = rng.uniform(0.15, 0.21)
                lathe("bc_jar", MI.round6([(0.0001, 0), (0.055, 0.0), (0.060, 0.02), (0.060, h - 0.04), (0.045, h - 0.012), (0.045, h)], 3), m["bz_jar%d" % (i % 3)], r, (-1.83 + rng.uniform(-0.03, 0.03), yy, z + 0.018), 26, False)
                lathe("bc_lid", [(0.0001, 0.030), (0.047, 0.030), (0.050, 0.024), (0.050, 0.0)], m["bz_iron"], r, (-1.83 + 0 * i, yy, z + 0.018 + h - 0.006), 26, False)
        for y in (2.72, 4.48):
            for x in (-1.98, -1.68):
                bx("bc_leg", (x, y, 0.55), (0.05, 0.05, 1.10), m["bz_wood"], r, 0.004)
        for i, (x, y, a) in enumerate(((1.55, 1.05, 0.2), (1.62, 1.75, -0.3), (1.50, 1.42, 0.8))):
            rows = []
            k_ = 0.52 if i < 2 else 0.40
            for u in np.linspace(0, 1, 22):
                w = float(np.interp(u, (0, 0.06, 0.4, 0.75, 0.86, 0.93, 1.0), (0.13, 0.20, 0.235, 0.20, 0.075, 0.085, 0.115)))
                rows.append([(C(q) * w * (1 + 0.04 * S(5 * q + 7 * u)), S(q) * w * 0.80 * (1 + 0.05 * S(4 * q + 5 * u + 1)), u * k_ * 1.5) for q in [2 * PI * j / 40 for j in range(40)]])
            o = D.loft("bc_sack", rows, m["bz_sack"], r, cap=False)
            o.location, o.rotation_euler = (x, y, 0.46 if i == 2 else 0.0), (0, 0, a)
            if i == 2:
                o.location.x = 1.60
        # its nest
        g = np.random.default_rng(8)
        P = []
        for _ in range(1500):
            a, q = g.uniform(0, 2 * PI), 0.42 + g.normal() * 0.10
            c = np.array((1.25 + q * C(a), 6.30 + q * S(a) * 0.85, 0.03 + 0.17 * max(0, 1 - abs(q - 0.42) / 0.22) * g.random()))
            d = np.array((-S(a), C(a), 0.0)) + g.normal(0, 0.35, 3) * (1, 1, 0.5)
            d /= np.linalg.norm(d)
            l_ = g.uniform(0.08, 0.20)
            P.append([c - d * l_, c + np.array((0, 0, 0.012)), c + d * l_])
        P = np.maximum(np.array(P), (-9, -9, 0.004))
        E.tubes("bc_straw", P, 0.0026, m["bz_straw"], r, 4)
        for i, (x, y, a, b_) in enumerate(((1.16, 6.22, 0.5, 2.6), (1.38, 6.42, 2.2, 0.5))):
            q = lathe("bc_shell", [(0.105 * S(v) , -0.140 * C(v)) for v in np.linspace(0.02, PI * 0.52, 16)], m["bz_egg"], r, (0, 0, 0), 40, False)
            for v in q.data.vertices:
                if v.co.z > -0.03:
                    v.co.z += 0.022 * S(7 * math.atan2(v.co.y, v.co.x)) + 0.012 * S(17 * math.atan2(v.co.y, v.co.x))
            q.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            q.matrix_local = tr((x, y, 0.17)) @ rot(a, 4, "Z") @ rot(b_ * 0.35, 4, "X")
        # a crate for the mouse
        c = self.crate = H.empty("bz_crate", r, (-1.45, 1.00, 0))
        for z in (0.06, 0.19, 0.32):
            for sx in (-1, 1):
                bx("bc_cr", (0, sx * 0.20, z), (0.62, 0.018, 0.095), m["bz_woodx"], c, 0.004)
                bx("bc_cr", (sx * 0.30, 0, z), (0.018, 0.40, 0.095), m["bz_woody"], c, 0.004)
        for i in range(5):
            bx("bc_crt", (0, -0.168 + 0.084 * i, 0.378), (0.64, 0.076, 0.016), m["bz_woodx"], c, 0.003)
        self.stair = BZ.lamp("bc_stairl", "AREA", (1.0, 0.68, 0.40), 0, 1.0)
        self.stair.matrix_world = tr((0, ye - 0.55, zt + 1.75)) @ (V3((0, 0.2, 0.4)) - V3((0, ye - 0.55, zt + 1.75))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.moon = BZ.lamp("bc_moonl", "AREA", (0.42, 0.60, 1.0), 0, 0.6)
        self.moon.matrix_world = tr((0.0, Y1 - 0.18, 1.90)) @ (V3((0.0, 1.0, 0.7)) - V3((0.0, Y1 - 0.18, 1.90))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.moon.visible_glossy = self.stair.visible_glossy = False
        self.set(False)

    def set(self, on=True, stair=60.0, moon=22.0, up=1.0, win=1.0):
        self.root.location = (0, 0, 0) if on else (0, 0, -300)
        self.stair.data.energy, self.moon.data.energy = (stair, moon) if on else (0, 0)
        self.up.default_value, self.win.default_value = 1.6 * up, 0.9 * win


class Dots:
    """The light that jumps off forty mirrors: a lamp that throws small squares in every direction. set(at, turn, e)."""

    def __init__(self, name="bz_dots", scale=4.2, size=0.115, col=(1.0, 0.84, 0.62)):
        o = self.o = BZ.lamp(name, "POINT", col, 0, 0.006)
        li = o.data
        li.use_nodes = True
        nt = li.node_tree
        em = next(q for q in nt.nodes if q.type == "EMISSION")
        geo, mp, vo, cr = (nt.nodes.new("ShaderNode" + q) for q in ("NewGeometry", "Mapping", "TexVoronoi", "MapRange"))
        self.rot = mp.inputs["Rotation"]
        vo.distance, vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = "CHEBYCHEV", scale, 0.85
        cr.inputs["From Min"].default_value, cr.inputs["From Max"].default_value, cr.inputs["To Min"].default_value, cr.inputs["To Max"].default_value = size, size * 1.22, 1.0, 0.0
        nt.links.new(geo.outputs["Incoming"], mp.inputs["Vector"]), nt.links.new(mp.outputs[0], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Distance"], cr.inputs["Value"]), nt.links.new(cr.outputs[0], em.inputs["Strength"])
        self.set()

    def spare(self, objs):
        """No spots on these (a face with a square of light across the eye looks broken)."""
        co = bpy.data.collections.new(self.o.name + "_not")
        for o in objs:
            co.objects.link(o)
        for q in co.collection_objects:
            q.light_linking.link_state = "EXCLUDE"
        self.o.light_linking.receiver_collection = co

    def set(self, at=(0, 0, -300), turn=(0, 0, 0), e=0.0):
        self.o.location, self.o.data.energy = at, e
        for i in range(3):
            self.rot.default_value[i] = turn[i]


class Mouse:
    """A mouse that sits up with a crust in its paws."""

    def __init__(self, m):
        e = self.root = H.empty("bz_mou")
        tab = ((0.0, 0.004, 0.030, 0.012), (0.006, 0.026, 0.034, 0.010), (0.022, 0.034, 0.038, 0.006), (0.045, 0.031, 0.034, 0.0), (0.066, 0.024, 0.026, -0.006), (0.082, 0.019, 0.021, -0.012), (0.094, 0.017, 0.019, -0.016), (0.100, 0.006, 0.008, -0.016))
        D.loft("mo_b", [[(C(a) * w, y + S(a) * d, z) for a in [2 * PI * i / 34 for i in range(34)]] for z, w, d, y in [tuple(np.interp(u, np.linspace(0, 1, 8), [q[k] for q in tab]) for k in range(4)) for u in np.linspace(0, 1, 40)]], m["bz_mouse"], e)
        h = self.head = H.empty("mo_h", e, (0, -0.018, 0.104))
        D.loft("mo_hd", [[(C(a) * w, y, z + S(a) * w * 0.95) for a in [2 * PI * i / 30 for i in range(30)]] for y, w, z in ((0.020, 0.002, 0.002), (0.016, 0.012, 0.002), (0.004, 0.0195, 0.002), (-0.012, 0.0185, 0.0), (-0.026, 0.0125, -0.003), (-0.036, 0.0065, -0.005), (-0.040, 0.0030, -0.005), (-0.0415, 0.0004, -0.005))], m["bz_mouse"], h)
        SA.BY_ball("mo_n", 0.0034, m["bz_comb"], h, 14, 10).location = (0, -0.0410, -0.0045)
        for s in (-1, 1):
            D.loft("mo_ear", [[(s * (0.0165 + 0.0135 * C(a) * q), 0.008 + 0.005 * (1 - q), 0.024 + 0.0145 * S(a) * q) for a in [2 * PI * i / 26 for i in range(26)]] for q in (1.0, 0.7, 0.35, 0.01)], m["bz_mousee"], h, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0014
            SA.BY_ball("mo_e", 0.0041, m["bz_bead"], h, 16, 12).location = (s * 0.0125, -0.0200, 0.0075)
            D.tube("mo_arm", D.bez([V3((s * 0.020, -0.024, 0.066)), V3((s * 0.024, -0.042, 0.052)), V3((s * 0.013, -0.054, 0.062))], 10), 0.0044, m["bz_mouse"], e)
            D.tube("mo_ft", D.bez([V3((s * 0.024, -0.010, 0.005)), V3((s * 0.024, -0.030, 0.006)), V3((s * 0.025, -0.046, 0.0035))], 8), 0.0050, m["bz_mousee"], e)
            SA.BY_ball("mo_ft", 0.0054, m["bz_mousee"], e, 16, 12).location = (s * 0.0250, -0.0460, 0.0046)
            SA.BY_ball("mo_ft", 0.0048, m["bz_mousee"], e, 14, 10).location = (s * 0.0130, -0.0540, 0.0620)
            for k in (-1, 0, 1):
                SA.BY_ball("mo_ft", 0.0026, m["bz_mousee"], e, 12, 8).location = (s * 0.0250 + 0.0036 * k, -0.0505 + 0.0012 * abs(k), 0.0034)
        D.tube("mo_t", D.bez([V3((0, 0.040, 0.008)), V3((0.02, 0.085, 0.005)), V3((0.080, 0.090, 0.004)), V3((0.120, 0.050, 0.004)), V3((0.150, 0.065, 0.003))], 30), 0.0026, m["bz_mousee"], e)
        r = np.random.default_rng(2)
        P = []
        for s in (-1, 1):
            for i in range(6):
                P.append([(s * 0.007, -0.034, -0.004), (s * 0.026, -0.036 + 0.004 * r.normal(), -0.003 + 0.007 * (i - 2.5) / 2.5), (s * 0.042, -0.030 + 0.006 * r.normal(), -0.006 + 0.016 * (i - 2.5) / 2.5)])
        E.tubes("mo_w", np.array(P), 0.00028, m["bz_mousee"], h, 4)
        P = []
        for _ in range(9000):                                   # its fur
            u, a = r.uniform(0.03, 0.97), r.uniform(0, 2 * PI)
            z, w, d, y = (np.interp(u, np.linspace(0, 1, 8), [q[k] for q in tab]) for k in range(4))
            c = np.array((C(a) * w, y + S(a) * d, z))
            v = np.array((0.5 * C(a), 0.5 * S(a), -0.9)) + 0.2 * r.normal(size=3)
            P.append(c + v / np.linalg.norm(v) * 0.0062 * np.linspace(0, 1, 3)[:, None] + np.array((C(a), S(a), 0)) * 0.0004)
        E.tubes("mo_f", np.array(P), 0.00026, m["bz_mouse"], e, 3)
        self.stone = Front("mou", [o for o in fam(e)])
        self.crust = SA.BY_ball("mo_c", 0.013, m["bz_crust"], e, 20, 14)
        self.crust.location, self.crust.scale = (0, -0.060, 0.066), (1.25, 0.75, 0.95)
        self.set()

    def set(self, M=None, nib=0.0):
        self.root.matrix_world = FAR if M is None else M
        self.head.rotation_euler = (0.28 + 0.10 * nib, 0, 0)


# ---------------------------------------------------------------- the bakery
def loaf(m, kind, par, at, turn=0.0, k=1.0):
    """0 a round loaf with a cross, 1 a long one with cuts, 2 a bun."""
    r = (0.125, 0.080, 0.048)[kind] * k
    n, q_ = 26, 60
    rows = []
    for j in range(n):
        v = PI / 2 * j / (n - 1)
        rows.append([])
        for i in range(q_):
            a = 2 * PI * i / q_
            x, y, z = C(a) * C(v) * r, S(a) * C(v) * r, S(v) ** 0.9 * r * 0.72
            if kind == 1:
                y *= 2.3
            if kind == 0:
                z -= 0.012 * k * math.exp(-(min(abs(x), abs(y)) / (0.007 * k)) ** 2) * (v > 0.5)
            if kind == 1:
                z -= 0.013 * k * math.exp(-((((y + 0.7 * x) / (0.055 * k) + 0.5) % 1.0 - 0.5) / 0.13) ** 2) * (v > 0.55)
            rows[-1].append((x, y, z))
    o = D.loft("bz_loaf", rows, m["bz_loaf%d" % kind], par, cap=False)
    o.location, o.rotation_euler = at, (0, 0, turn)
    return o


def shade(m, par, at, r=0.17, key="bz_enam"):
    """An enamel lamp shade on a cord."""
    lathe("bz_shd", MI.round6([(0.022, 0.120), (0.030, 0.115), (0.045, 0.085), (0.110, 0.050), (r, 0.0), (r + 0.004, -0.004), (r - 0.002, -0.002), (0.106, 0.044), (0.040, 0.078)], 4), m[key], par, at, 60, False)
    D.tube("bz_cord", [V3(at) + V3((0, 0, 0.12)), V3(at) + V3((0, 0, 1.6))], 0.0045, m["bz_iron"], par)
    SA.BY_ball("bz_bulb", 0.036, m["bz_bulb"], par, 24, 16).location = V3(at) + V3((0, 0, 0.012))


class Bakery:
    """The shop floor, after closing: shelves of bread, a warm lamp, and the door to the cellar standing open."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("bz_bak")
        Q.plane("bk_floor", -2.8, 2.8, -4.4, 1.7, 0.0, m["bz_tile"], 2, 2, r)
        E.wall("bk_back", -2.8, 2.8, 3.0, [(0.42, 1.50, -0.05, 2.06)], m["bz_wall"], r, 0.004, 3).matrix_local = tr((0, 1.60, 0))
        bx("bk_dado", (-1.21, 1.585, 0.55), (3.18, 0.03, 1.10), m["bz_dado"], r, 0.0), bx("bk_dado", (2.17, 1.585, 0.55), (1.26, 0.03, 1.10), m["bz_dado"], r, 0.0)
        bx("bk_rail", (-1.21, 1.565, 1.115), (3.18, 0.06, 0.05), m["bz_woodx"], r, 0.004), bx("bk_rail", (2.17, 1.565, 1.115), (1.26, 0.06, 0.05), m["bz_woodx"], r, 0.004)
        for s in (-1, 1):
            q = Q.plane("bk_side", -3.2, 3.2, 0, 3.0, 0.0, m["bz_wall"], 2, 2, r)
            q.matrix_local = tr((s * 2.8, -1.5, 0)) @ rot(PI / 2, 4, "Z") @ rot(PI / 2, 4, "X")
        q = Q.plane("bk_ceil", -2.8, 2.8, -4.4, 1.7, 0.0, m["bz_wall"], 2, 2, r)
        q.location.z = 3.0
        for y in (-0.6, 0.5, -2.0):
            bx("bk_beam", (0, y, 2.90), (5.6, 0.18, 0.22), m["bz_woodx"], r, 0.015)
        # the cellar door: frame, a leaf that stands open into the room, the dark behind it
        for x in (0.37, 1.55):
            bx("bk_jamb", (x, 1.555, 1.03), (0.12, 0.16, 2.12), m["bz_wood"], r, 0.012)
        bx("bk_lint", (0.96, 1.555, 2.13), (1.30, 0.16, 0.14), m["bz_woodx"], r, 0.012)
        d = self.door = H.empty("bk_door", r, (1.50, 1.50, 0))
        for i in range(6):
            bx("bk_plank", (-0.0875 - 0.175 * i, 0.0, 1.02), (0.170, 0.045, 2.00), m["bz_door"], d, 0.006)
        for z in (0.40, 1.62):
            bx("bk_strap", (-0.46, -0.028, z), (0.86, 0.010, 0.060), m["bz_iron"], d, 0.003)
        q = SA.BY_ring("bk_pull", 0.055, 0.008, m["bz_iron"], d, 36, 10)
        q.location, q.rotation_euler = (-0.95, -0.040, 1.02), (0.10, 0, 0)
        for x0 in (0.42, 1.50):                                 # the first steps down
            q = Q.plane("bk_sh", 0, 2.4, -1.8, 2.1, 0.0, m["bz_brickp"], 2, 2, r)
            q.matrix_local = tr((x0, 1.62, 0)) @ rot(PI / 2, 4, "Z") @ rot(PI / 2, 4, "X")
        for i in range(7):
            bx("bk_step", (0.96, 1.72 + 0.28 * i, -0.06 - 0.20 * i), (1.06, 0.30, 0.12), m["bz_stone"], r, 0.012)
        bx("bk_dark", (0.96, 4.0, 0.0), (1.4, 0.02, 4.6), m["bz_black"], r, 0.0)
        bx("bk_dark", (0.96, 2.86, 2.22), (1.4, 2.40, 0.02), m["bz_black"], r, 0.0)       # and over it: no sky in a stairwell
        # bread
        for j, z in enumerate((1.36, 1.76, 2.16)):
            bx("bk_shelf", (-1.25, 1.42, z), (2.60, 0.34, 0.035), m["bz_woodx"], r, 0.006)
            x = -2.42
            while x < -0.12:
                kd = (0, 1, 2)[(j + int(rng.random() * 1.6)) % 3]
                w = (0.27, 0.20, 0.115)[kd]
                loaf(m, kd, r, (x + w / 2, 1.42, z + 0.018), rng.uniform(-0.3, 0.3) if kd != 1 else rng.uniform(-0.1, 0.1), 0.72 if kd == 1 else 0.95)
                x += w + 0.02
        for x in (-2.40, -1.25, -0.10):
            bx("bk_brk", (x, 1.50, 1.70), (0.035, 0.12, 0.98), m["bz_wood"], r, 0.005)
        # a table at the left with flour on it
        t = self.table = H.empty("bk_tab", r, (-1.75, 0.35, 0))
        bx("bk_top", (0, 0, 0.86), (1.35, 0.72, 0.05), m["bz_woodx"], t, 0.01)
        for sx in (-0.60, 0.60):
            for sy in (-0.28, 0.28):
                bx("bk_leg", (sx, sy, 0.42), (0.075, 0.075, 0.84), m["bz_wood"], t, 0.006)
        shade(m, r, (0.05, -0.15, 2.18), 0.20)
        self.lamp = BZ.lamp("bk_lampl", "POINT", (1.0, 0.70, 0.40), 0, 0.10)
        # what the mirrors see, and nobody else: bright windows of light all round
        self.cards = []
        for i, (x, y, z, w, h, c) in enumerate(((-1.9, -4.2, 1.6, 1.1, 1.5, "bz_cardw"), (0.1, -4.2, 2.1, 0.5, 0.7, "bz_cardw"), (1.7, -4.2, 1.5, 1.2, 1.7, "bz_cardb"), (-2.7, -2.4, 1.9, 0.02, 0.8, "bz_cardw"), (2.7, -2.2, 1.7, 0.02, 1.0, "bz_cardb"), (0.7, -4.2, 0.7, 0.5, 0.5, "bz_cardw"))):
            q = bx("bk_card", (x, y, z), (w, 0.02 if w > 0.1 else h, h), m[c], r, 0.0)
            q.visible_camera = q.visible_diffuse = q.visible_shadow = False
            self.cards.append(q)
        self.set(False)

    def set(self, on=True, e=60.0, door=1.25):
        self.root.location = (RX, 0, 0) if on else (0, 0, -300)
        self.lamp.data.energy = e if on else 0
        self.lamp.location = (RX + 0.05, -0.15, 2.10) if on else (0, 0, -300)
        self.door.rotation_euler.z = door


def morefab(m):
    """Everything else that is made of something."""
    n, g, met = D.mat, Q.gloss, BI._metal
    m["bz_white"], m["bz_apr"], m["bz_check"] = n("bz_white", (0.560, 0.545, 0.510), 0.95, (0.470, 0.455, 0.420), 260, 0.2), n("bz_apr", (0.600, 0.580, 0.540), 0.95, (0.500, 0.480, 0.440), 240, 0.25), n("bz_check", (0.120, 0.125, 0.135), 0.95, (0.075, 0.080, 0.090), 200, 0.3)
    m["bz_shirt"], m["bz_leath"] = n("bz_shirt", (0.105, 0.150, 0.185), 0.95, (0.078, 0.115, 0.145), 280, 0.25), g(n("bz_leath", (0.140, 0.076, 0.042), 0.55, (0.088, 0.048, 0.028), 14, 0.35), 0.5, 0.35)
    m["bz_grey"] = n("bz_grey", (0.480, 0.470, 0.450), 0.6, (0.330, 0.320, 0.305), 200, 0.1)
    m["bz_ivory"], m["bz_steel"] = n("bz_ivory", (0.620, 0.580, 0.500), 0.4), met(n("bz_steel", (0.700, 0.710, 0.730), 0.22), 1.0)
    m["bz_tape"] = VD.stripes("bz_tape", [(0.520, 0.500, 0.455), (0.520, 0.500, 0.455), (0.520, 0.500, 0.455), (0.060, 0.050, 0.050)], 0.024, "Z", 0.0, 0.0)
    m["bz_jar0"], m["bz_jar1"], m["bz_jar2"] = (g(n("bz_jar" + str(i), c, 0.16, tuple(0.7 * q for q in c), 26, 0.0), 0.10, 0.6) for i, c in enumerate(((0.085, 0.100, 0.034), (0.170, 0.036, 0.026), (0.110, 0.064, 0.034))))
    m["bz_sack"], m["bz_straw"] = n("bz_sack", (0.330, 0.270, 0.190), 0.95, (0.240, 0.190, 0.130), 90, 0.6), n("bz_straw", (0.250, 0.175, 0.085), 0.85, (0.165, 0.110, 0.052), 12, 0.1)
    m["bz_egg"] = g(n("bz_egg", (0.420, 0.440, 0.400), 0.45, (0.250, 0.275, 0.240), 34, 0.12), 0.40, 0.4)
    m["bz_mouse"], m["bz_mousee"], m["bz_bead"] = n("bz_mouse", (0.170, 0.118, 0.080), 0.8, (0.110, 0.074, 0.050), 90, 0.2), n("bz_mousee", (0.420, 0.240, 0.200), 0.6), g(n("bz_bead", (0.006, 0.005, 0.005), 0.1), 0.05, 0.8)
    m["bz_crust"] = n("bz_crust", (0.420, 0.230, 0.090), 0.8, (0.260, 0.120, 0.045), 60, 0.4)
    for i, (a, b_) in enumerate((((0.300, 0.135, 0.048), (0.470, 0.300, 0.165)), ((0.400, 0.205, 0.078), (0.260, 0.110, 0.038)), ((0.360, 0.165, 0.056), (0.250, 0.100, 0.034)))):
        m["bz_loaf%d" % i] = n("bz_loaf%d" % i, a, 0.62, b_, 7, 0.25)
    m["bz_enam"], m["bz_bulb"] = g(n("bz_enam", (0.050, 0.100, 0.080), 0.3), 0.2, 0.6), V.emit("bz_bulb", (1.0, 0.66, 0.34), 7.0)[0]
    m["bz_tile"] = Q.tiles("bz_tile", (0.230, 0.200, 0.170), (0.110, 0.054, 0.040), 0.24, 0.32)
    m["bz_wall"], m["bz_dado"] = n("bz_wall", (0.420, 0.335, 0.255), 0.92, (0.350, 0.270, 0.200), 3, 0.18), g(n("bz_dado", (0.100, 0.140, 0.120), 0.35, (0.078, 0.112, 0.096), 6, 0.05), 0.25, 0.5)
    m["bz_brickp"], m["bz_black"] = n("bz_brickp", (0.110, 0.055, 0.040), 0.9, (0.060, 0.034, 0.028), 9, 0.6), n("bz_black", (0.002, 0.002, 0.003), 1.0)
    m["bz_case"] = D.mat("bz_case", (0.560, 0.300, 0.250), 0.55, (0.700, 0.560, 0.500), 9.0)      # a pink case, floury
    m["bz_cardw"], m["bz_cardb"] = V.emit("bz_cardw", (1.0, 0.70, 0.40), 1.5)[0], V.emit("bz_cardb", (0.42, 0.60, 1.0), 1.1)[0]
    m["bz_facade"], m["bz_facade2"], m["bz_facade3"] = n("bz_facade", (0.400, 0.190, 0.150), 0.92, (0.320, 0.145, 0.115), 2.5, 0.22), n("bz_facade2", (0.180, 0.230, 0.235), 0.92, (0.140, 0.185, 0.190), 2.5, 0.22), n("bz_facade3", (0.420, 0.375, 0.320), 0.92, (0.340, 0.300, 0.255), 2.5, 0.22)
    m["bz_trim"], m["bz_shop"] = n("bz_trim", (0.460, 0.440, 0.400), 0.8, (0.380, 0.360, 0.325), 8, 0.2), g(n("bz_shop", (0.038, 0.085, 0.066), 0.38, (0.028, 0.064, 0.050), 10, 0.06), 0.30, 0.45)
    m["bz_snow"] = n("bz_snow", (0.700, 0.740, 0.800), 0.75, (0.610, 0.660, 0.740), 5, 0.35)
    m["bz_glass"], m["bz_shine"] = Q.pane("bz_glass", 0.02)
    m["bz_warmw"], q = V.emit("bz_warmw", (1.0, 0.62, 0.30), 1.0)
    m["bz_wk"] = q.inputs["Emission Strength"]
    m["bz_gold"] = met(n("bz_gold", (0.560, 0.380, 0.210), 0.35, (0.420, 0.270, 0.140), 40, 0.2), 0.9)
    m["bz_cob"] = K.wet(n("bz_cob", (0.110, 0.112, 0.120), 0.6, (0.068, 0.070, 0.078), 9, 0.4), 0.10, 0.5, 0.8)
    m["bz_red"], m["bz_teal"], m["bz_sand"] = n("bz_red", (0.330, 0.048, 0.050), 0.9, (0.255, 0.036, 0.038), 260, 0.25), n("bz_teal", (0.034, 0.120, 0.130), 0.9, (0.026, 0.094, 0.102), 260, 0.25), n("bz_sand", (0.330, 0.260, 0.190), 0.9, (0.260, 0.205, 0.150), 260, 0.25)
    m["bz_phone"], m["bz_scr"] = g(n("bz_phone", (0.020, 0.021, 0.024), 0.25), 0.15, 0.6), V.emit("bz_scrm", (0.60, 0.74, 1.0), 1.0)
    m["bz_scrk"] = m["bz_scr"][1].inputs["Emission Strength"]
    m["bz_scr"] = m["bz_scr"][0]
    m["bz_nightp"], m["bz_flake"] = g(n("bz_nightp", (0.020, 0.030, 0.050), 0.15), 0.08, 0.6), V.emit("bz_flake", (0.80, 0.88, 1.0), 0.55)[0]
    m["bz_led"], q = V.emit("bz_led", (1.0, 0.97, 0.90), 0.0)
    m["bz_ledk"] = q.inputs["Emission Strength"]
    f = Path(FONT).parents[1] / "horror" / "bazyl_photo.jpg"
    if f.exists():
        m["bz_photo"] = VD.printed("bz_photo", "bazyl_photo.jpg", 1.0)[0]
    else:
        m["bz_photo"] = V.emit("bz_photo", (0.4, 0.4, 0.4), 1.0)[0]
    m["bz_photok"] = m["bz_photo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    return m


# ---------------------------------------------------------------- the street
class Flocks:
    """Snowflakes: little round clots. set(places)."""

    def __init__(self, name, n, m, r, seed):
        g, k = np.random.default_rng(seed), 9
        self.n, self.k = n, k
        a, b = g.normal(size=(n, 3)), g.normal(size=(n, 3))
        a[:, 1] *= 0.35                                         # most of them show their face to the street
        a /= np.linalg.norm(a, axis=1)[:, None]
        b -= a * (a * b).sum(1)[:, None]
        b /= np.linalg.norm(b, axis=1)[:, None]
        w = 2 * PI * np.arange(k) / k
        q = r * g.uniform(0.40, 1.0, (n, 1, 1)) * g.uniform(0.80, 1.12, (n, k, 1))
        self.v = q * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
        self.o = E.solid(name, np.zeros((n * k, 3)), [tuple(range(j * k, j * k + k)) for j in range(n)], m, None, False)

    def set(self, P=None):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is not None:
            self.o.data.vertices.foreach_set("co", (P[:, None] + self.v).reshape(-1, 3).astype(np.float32).ravel()), self.o.data.update()


class Street:
    """The bakery from outside in the snow: a shop front with two warm windows, a door in the middle, a step, a plinth on each side."""
    PX = 1.02                                                   # how far left and right the plinths stand
    PH = 0.46

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("bz_str")
        g = np.random.default_rng(5)
        # cobbles where people walk, snow everywhere else
        B_ = []
        for j in range(74):
            for i in range(88):
                x, y = -6.6 + 0.15 * i + 0.075 * (j % 2), -0.62 - 0.135 * j
                if abs(x) < 6.5:
                    B_.append((tr((x + g.uniform(-0.008, 0.008), y, -0.05 + g.uniform(-0.007, 0.007))) @ rot(g.uniform(-0.05, 0.05), 4, "Z"), (0.137, 0.122, 0.10)))
        BZ.boxes("bs_cob", B_, m["bz_cob"], r)
        x, y = np.meshgrid(np.linspace(-9, 9, 230), np.linspace(-12, 0.4, 170))
        way = np.exp(-((y + 2.6 + 0.35 * np.sin(0.7 * x)) / 1.25) ** 2)
        dr = np.exp(-(x / 0.75) ** 2) * np.clip((y + 3.2) / 1.0, 0, 1)
        z = 0.105 * (1 - np.clip(1.25 * np.maximum(way, dr), 0, 1)) - 0.030 + bumpy(x, y, 0 * x, 0.045, 1.3) * (1 - 0.5 * way)
        wl = np.exp(-((y + 0.45) / 0.35) ** 2) * (1 - np.exp(-(x / 0.9) ** 2))
        SA.gridfast("bs_snow", x, y, z + 0.13 * wl, m["bz_snow"]).parent = r
        # houses
        self.panes = []
        for k, (cx, w, h, mt, seed) in enumerate(((0.0, 5.0, 6.4, "bz_facade", 3), (-4.75, 4.5, 7.4, "bz_facade2", 4), (4.65, 4.3, 6.9, "bz_facade3", 5))):
            holes = [(-2.12, -0.98, 0.72, 2.18), (0.98, 2.12, 0.72, 2.18), (-0.50, 0.50, 0.0, 2.22)] if k == 0 else [(-1.35, -0.45, 0.95, 2.35), (0.55, 1.45, 0.95, 2.35)]
            holes += [(x_ - 0.40, x_ + 0.40, z_, z_ + 1.30) for z_ in (3.35,) + ((5.15,) if k else ()) for x_ in ((-1.5, 0, 1.5) if k == 0 else (-1.2, 0, 1.2))]
            q = E.wall("bs_wall", -w / 2, w / 2, h, holes, m[mt], r, 0.004, seed)
            q.matrix_local = tr((cx, 0, 0))
            for i, (x0, x1, z0, z1) in enumerate(holes):
                lit = (k == 0 and i != 3) or (k > 0 and (i + k) % 3 == 0)
                if k == 0 and i < 3:
                    continue
                for sx in (x0 - 0.04, x1 + 0.04):
                    bx("bs_fr", (cx + sx, -0.015, (z0 + z1) / 2), (0.09, 0.06, z1 - z0 + 0.16), m["bz_trim"], r, 0.006)
                bx("bs_fr", (cx + (x0 + x1) / 2, -0.015, z1 + 0.05), (x1 - x0 + 0.17, 0.07, 0.10), m["bz_trim"], r, 0.006), bx("bs_sill", (cx + (x0 + x1) / 2, -0.05, z0 - 0.04), (x1 - x0 + 0.24, 0.16, 0.08), m["bz_trim"], r, 0.006)
                bx("bs_ssn", (cx + (x0 + x1) / 2, -0.055, z0 + 0.018), (x1 - x0 + 0.20, 0.15, 0.045), m["bz_snow"], r, 0.02)
                bx("bs_mul", (cx + (x0 + x1) / 2, 0.05, (z0 + z1) / 2), (0.05, 0.04, z1 - z0), m["bz_trim"], r, 0.003), bx("bs_mul", (cx + (x0 + x1) / 2, 0.05, z0 + 0.62 * (z1 - z0)), (x1 - x0, 0.04, 0.045), m["bz_trim"], r, 0.003)
                q = bx("bs_pane", (cx + (x0 + x1) / 2, 0.085, (z0 + z1) / 2), (x1 - x0, 0.012, z1 - z0), m["bz_warmw" if lit else "bz_nightp"], r, 0.0)
                q.visible_shadow = False
            bx("bs_corn", (cx, -0.09, h - 0.10), (w + 0.05, 0.24, 0.20), m["bz_trim"], r, 0.02), bx("bs_cs", (cx, -0.10, h + 0.045), (w + 0.02, 0.28, 0.11), m["bz_snow"], r, 0.05)
            if k:
                bx("bs_plinth", (cx, -0.03, 0.30), (w, 0.09, 0.60), m["bz_trim"], r, 0.01)
        # the shop front, painted green
        for x in (-2.28, -0.74, 0.74, 2.28):
            bx("bs_pil", (x, -0.045, 1.25), (0.26 if abs(x) > 1 else 0.36, 0.11, 2.50), m["bz_shop"], r, 0.012)
        bx("bs_fas", (0, -0.075, 2.62), (4.86, 0.16, 0.44), m["bz_shop"], r, 0.012), bx("bs_fas2", (0, -0.14, 2.88), (4.98, 0.30, 0.08), m["bz_shop"], r, 0.012), bx("bs_fsn", (0, -0.15, 2.955), (4.92, 0.30, 0.085), m["bz_snow"], r, 0.04)
        K.text("bs_name", "BAKERY", 0.31, m["bz_gold"], (0, -0.162, 2.62), (PI / 2, 0, 0), r, 0.008)
        for s in (-1, 1):
            bx("bs_low", (s * 1.55, -0.03, 0.36), (1.20, 0.08, 0.72), m["bz_shop"], r, 0.012), bx("bs_lowp", (s * 1.55, -0.075, 0.38), (0.94, 0.02, 0.44), m["bz_shop"], r, 0.012)
            bx("bs_wsill", (s * 1.55, -0.07, 0.735), (1.20, 0.16, 0.05), m["bz_shop"], r, 0.008)
            q = bx("bs_glass", (s * 1.55, 0.02, 1.45), (1.14, 0.008, 1.46), m["bz_glass"], r, 0.0)
            q.visible_shadow = False
            bx("bs_mulh", (s * 1.55, 0.015, 1.86), (1.14, 0.04, 0.04), m["bz_shop"], r, 0.004)
            for j, z_ in enumerate((0.86, 1.32)):
                bx("bs_shelf", (s * 1.55, 0.40, z_), (1.16, 0.42, 0.03), m["bz_woodx"], r, 0.004)
                x_ = -0.50
                while x_ < 0.42:
                    kd = int(g.integers(0, 3)) if j else int(g.integers(0, 2))
                    w = (0.25, 0.20, 0.11)[kd]
                    loaf(m, kd, r, (s * 1.55 + x_ + w / 2, 0.36, z_ + 0.015), g.uniform(-0.3, 0.3), 0.85 if kd != 1 else 0.70)
                    x_ += w + 0.03
        # the room behind the windows
        for c, sz in (((0, 1.35, 1.5), (4.8, 0.03, 3.0)), ((-2.42, 0.7, 1.5), (0.03, 1.4, 3.0)), ((2.42, 0.7, 1.5), (0.03, 1.4, 3.0)), ((0, 0.7, 2.6), (4.8, 1.4, 0.03))):
            bx("bs_room", c, sz, m["bz_wall"], r, 0.0)
        # the door
        for s in (-1, 1):
            bx("bs_ds", (s * 0.44, 0.04, 1.10), (0.13, 0.05, 2.20), m["bz_shop"], r, 0.006)
        bx("bs_dr", (0, 0.04, 2.15), (0.80, 0.05, 0.12), m["bz_shop"], r, 0.006), bx("bs_dl", (0, 0.04, 0.42), (0.80, 0.05, 0.76), m["bz_shop"], r, 0.006), bx("bs_dlp", (0, 0.008, 0.42), (0.58, 0.02, 0.50), m["bz_shop"], r, 0.01)
        q = bx("bs_dg", (0, 0.05, 1.44), (0.78, 0.008, 1.32), m["bz_glass"], r, 0.0)
        q.visible_shadow = False
        D.tube("bs_dh", [V3((0.355, -0.010, 0.98)), V3((0.355, -0.045, 1.02)), V3((0.355, -0.045, 1.22)), V3((0.355, -0.010, 1.26))], 0.011, m["bz_gold"], r)
        bx("bs_stp", (0, -0.24, 0.055), (1.30, 0.50, 0.15), m["bz_stone"], r, 0.02)
        for s in (-1, 1):                                       # the plinths
            x_ = s * self.PX
            bx("bs_pl", (x_, -0.62, 0.05), (0.56, 0.56, 0.14), m["bz_stone"], r, 0.015), bx("bs_pl", (x_, -0.62, 0.26), (0.46, 0.46, 0.34), m["bz_stone"], r, 0.012), bx("bs_pl", (x_, -0.62, self.PH - 0.035), (0.53, 0.53, 0.07), m["bz_stone"], r, 0.015)
        # snow on the step, melted where the egg lies
        x, y = np.meshgrid(np.linspace(-0.66, 0.66, 100), np.linspace(-0.50, 0.0, 44))
        d = np.hypot(x - 0.02, (y + 0.24) * 1.1)
        k_ = np.clip((d - 0.125 - 0.012 * np.sin(5 * np.arctan2(y + 0.24, x - 0.02))) / 0.055, 0, 1) ** 0.6
        ed_ = np.clip(np.minimum(np.minimum(0.66 - np.abs(x), 0.5 + y) / 0.05, 1), 0, 1) ** 0.5
        SA.gridfast("bs_ssnow", x, y, 0.126 + 0.040 * k_ * ed_ + bumpy(x, y, 0 * x, 0.006, 6.0) * k_ - 0.008 * (1 - k_ * ed_), m["bz_snow"]).parent = r
        for s in (-1, 1):
            SO.lamppost(r, m, (s * 3.15, -3.35, 0)) if s > 0 else None
        self.glow = [BZ.lamp("bs_g%d" % i, "POINT", (1.0, 0.66, 0.34), 0, 0.10) for i in range(2)]
        for s, o in zip((-1, 1), self.glow):
            o.location = (SX + s * 1.35, 0.52, 2.18)
        self.lamp = BZ.lamp("bs_lamp", "POINT", (1.0, 0.70, 0.40), 0, 0.10)
        self.lamp.location = (SX + 3.15, -3.35, 2.75)
        self.fl = [Flocks("bs_fa", 700, m["bz_flake"], 0.0105, 21), Flocks("bs_fb", 1300, m["bz_flake"], 0.016, 22)]
        self.fr = [np.random.default_rng(31 + i).random((f.n, 3)) for i, f in enumerate(self.fl)]
        for f in self.fl:
            f.o.visible_shadow = False
        self.set(False)

    def set(self, on=True, glow=26.0, lamp=60.0, win=1.0, t=0.0, snow=1.0, cam=None, lane=None):
        self.root.location = (SX, 0, 0) if on else (0, 0, -300)
        for o in self.glow:
            o.data.energy = glow if on else 0
        self.lamp.data.energy = lamp if on else 0
        self.m["bz_wk"].default_value = win if on else 0.0
        for f, q, box, c in zip(self.fl, self.fr, ((5.0, 4.0, 4.0), (13.0, 5.0, 7.0)), ((0, -3.3, 1.9), (0, -4.2, 3.4))):
            if not on or snow <= 0:
                f.set(None)
                continue
            b_ = np.array(box)
            p = (q * b_ + np.array((0.16, 0.05, -0.62)) * t * (0.75 + 0.5 * q[:, :1]) + 0.07 * np.sin(1.6 * t + 9 * q[:, [1, 2, 0]]) * (1, 1, 0)) % b_ - b_ / 2 + np.array(c) + np.array((SX, 0, 0))
            p[np.arange(f.n) > snow * f.n] = (0, 0, -300)
            if lane is not None:                                # and none across a face: (x from, x to, y behind which it may fall, middle of the shot)
                h = (q[:, :2] * b_[:2] + np.array((0.16, 0.05)) * lane[3] * (0.75 + 0.5 * q[:, :1])) % b_[:2] - b_[:2] / 2 + np.array(c[:2])
                p[(h[:, 0] > lane[0]) & (h[:, 0] < lane[1]) & (h[:, 1] < lane[2])] = (0, 0, -300)
            if cam is not None:                                 # none right in front of the lens
                p[np.linalg.norm(p - np.array(tuple(cam)), axis=1) < 1.0] = (0, 0, -300)
            f.set(p)


class Egg:
    """The egg: grey green, as big as a loaf. set(M, rock): stands on its fat end; steam above it is for the staging."""

    def __init__(self, m):
        self.root = H.empty("bz_eggr")
        rows = []
        for v in np.linspace(0.001, PI - 0.001, 40):
            z = 0.105 * (1 - C(v))
            w = 0.076 * S(v) * (1 + 0.16 * C(v))
            rows.append([(C(a) * w, S(a) * w, z) for a in [2 * PI * i / 60 for i in range(60)]])
        self.o = D.loft("bz_eggo", rows, m["bz_egg"], self.root, cap=False)
        self.set()

    def set(self, M=None, rock=0.0):
        self.root.matrix_world = FAR if M is None else M @ rot(rock, 4, "Y")


class Phone:
    """The baker's telephone. set(M, picture 0..1): the photograph on its screen; M is the middle of the screen, facing -Y."""

    def __init__(self, m):
        r = self.root = H.empty("bz_ph")
        bx("bp_b", (0, 0.0048, 0), (0.0750, 0.0088, 0.1560), m["bz_case"], r, 0.0040)
        self.pic = VD.leaflet("bp_pic", [(-0.0345, -0.0004, -0.0613), (0.0345, -0.0004, -0.0613), (0.0345, -0.0004, 0.0613), (-0.0345, -0.0004, 0.0613)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["bz_photo"], r)
        self.off = bx("bp_s", (0, 0.0002, 0), (0.0705, 0.0006, 0.1500), m["bz_black"], r, 0.0)
        for x, y in ((-0.022, 0.058), (-0.022, 0.044)):
            lathe("bp_cam", [(0.0001, 0.0018), (0.0055, 0.0018), (0.0062, 0.0), (0.0062, -0.001)], m["bz_iron"], r, (0, 0, 0), 24, False).matrix_local = tr((x, 0.0100, y)) @ rot(-PI / 2, 4, "X")
        self.led = SA.BY_ball("bp_led", 0.0034, m["bz_led"], r, 16, 12)
        self.led.location = (-0.008, 0.0095, 0.054)
        self.k = m["bz_photok"]
        self.set()

    def set(self, M=None, pic=0.0):
        self.root.matrix_world = FAR if M is None else M
        self.k.default_value = pic


# ---------------------------------------------------------------- small things for single shots
class Eyelets:
    """The same eye in every mirror. set(matrices of the tiles, open 0..1, where it looks, how wide the slit)."""
    N = 28

    def __init__(self, m, name, n, r=0.026):
        self.n, self.r, k = n, r, self.N
        mk = lambda nm, mt: E.solid(nm, np.zeros((n * (k + 1), 3)), [(j * (k + 1) + k, j * (k + 1) + i, j * (k + 1) + (i + 1) % k) for j in range(n) for i in range(k)], mt, None, False)    # noqa: E731
        self.a, self.b = mk(name + "_y", m["bz_eye"]), mk(name + "_s", m["bz_bead"])
        g = np.random.default_rng(12)
        self.o = g.normal(0, 0.0030, (n, 2))
        self.set()

    def set(self, Ms=None, k=1.0, gx=0.0, gz=0.0, slit=0.30, tw=0.0):
        for o in (self.a, self.b):
            o.hide_render = o.hide_viewport = Ms is None or k < 0.02
        if Ms is None or k < 0.02:
            return
        c = 2 * PI * np.arange(self.N) / self.N
        for o, out, fx, fz, dx, dz in ((self.a, 0.0011, 1.0, k, 0.0, 0.0), (self.b, 0.0019, 0.55 * slit, min(1.0, k) * 0.86, gx, gz)):
            v = np.zeros((self.n, self.N + 1, 3))
            for j, q in enumerate(Ms):
                x, z = self.r * fx * np.cos(c), self.r * fz * np.sin(c)
                p = np.stack([np.append(x, 0) + self.o[j, 0] + dx * self.r, np.full(self.N + 1, -out), np.append(z, 0) + self.o[j, 1] + dz * self.r * k], 1)
                q = np.array(q)
                v[j] = p @ q[:3, :3].T + q[:3, 3]
            o.data.vertices.foreach_set("co", v.reshape(-1, 3).astype(np.float32).ravel())
            o.data.update()


def tileframes(p):
    """All forty mirrors of the coat, as matrices in the world."""
    G_ = p.M
    return [G_ @ q @ tr((0, -0.0045, 0)) for q in p.at] + [o.matrix_world @ tr((0, -0.0045, 0)) for q in p.tiles for o in q]


class Feather:
    """One feather that comes down. set(M)."""

    def __init__(self, m):
        self.root = H.empty("bz_fth")
        r = np.random.default_rng(4)
        P, W_ = [], []
        for s in (-1, 1):
            for i in range(130):
                u = i / 129
                y = 0.010 + 0.105 * u
                L = 0.017 * S(PI * min(1, 0.12 + 0.86 * u)) ** 0.7 * (0.55 if 40 < i < 47 and s > 0 else 1.0)
                q = np.linspace(0, 1, 6)[:, None]
                P.append(np.array((0, y, 0.10 * y * 0)) + q * np.array((s * L, 0.010, 0.0)) + q ** 2 * np.array((0, 0.006, -0.004 + 0.0008 * r.normal())))
                W_.append(np.full(6, 0.0011))
        P = np.array(P)
        P[..., 2] += 0.018 * ((P[..., 1] - 0.05) / 0.06) ** 2
        E.tubes("bz_fb", P, 0.00060, D.mat("bz_feal", (0.360, 0.290, 0.210), 0.8, (0.200, 0.150, 0.110), 40.0), self.root, 4)
        a = np.linspace(-0.030, 0.118, 24)
        D.tube("bz_fq", [V3((0, y, 0.018 * ((y - 0.05) / 0.06) ** 2)) for y in a], 0.0009, m["bz_ivory"], self.root)
        self.set()

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


class Shovel:
    """The long wooden shovel for the oven, with a string on its end. set(hand, tip)."""

    def __init__(self, m):
        e = self.root = H.empty("bz_shv")
        D.tube("bz_shh", [V3((0, 0, -0.35)), V3((0, 0, 1.0)), V3((0, 0, 2.5))], 0.0145, m["bz_wood"], e)
        rows = []
        for z, w in ((2.44, 0.020), (2.50, 0.060), (2.58, 0.125), (2.70, 0.150), (2.92, 0.150), (2.99, 0.135), (3.02, 0.100)):
            rows.append([(C(a) * w * abs(C(a)) ** -0.35 if abs(C(a)) > 0.05 else 0.0, S(a) * 0.009, z) for a in [2 * PI * i / 32 for i in range(32)]])
        D.loft("bz_shb", rows, m["bz_woodx"], e)
        self.set()

    def set(self, a=None, b_=None):
        if a is None:
            self.root.matrix_world = FAR
            return
        d = V3(b_) - V3(a)
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.root.matrix_world = tr(a) @ q @ Matrix.Diagonal((1, 1, d.length / 2.95, 1))


def needle(m):
    e = H.empty("bz_ndl")
    D.tube("bz_nd", [V3((0, 0, 0)), V3((0, 0, 0.045)), V3((0, 0, 0.085))], 0.0011, m["bz_steel"], e)
    e.matrix_world = FAR
    return e


def sleeve(m, name, s):
    """My own arm from my own side: the navy sleeve with its raspberry cuff."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd"], nnail=m["bz_nl"], pyj=m["bz_coat"], pyja=m["bz_coat"], band_=m["bz_cuff"]), s)


def lady(m):
    """The other half of the couple with the telephone: a teal coat."""
    import fuente as FU
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    return FU.Mama(dict(f, fu_wool=m["bz_teal"]))
