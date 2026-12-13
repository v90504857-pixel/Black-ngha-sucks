"""Costumes, props, monuments and set builders for the Ghost Army film."""
import math, random
import bpy
from mathutils import Vector, Euler
from . import gfx, util, chars, props
from .gfx import mat

PI = math.pi
def V(*a):
    return Vector(a[0] if len(a) == 1 else a)
HR = chars.HEAD_R
BH = chars.BODY_H


# ---------------------------------------------------------------- costumes ----
def _ink():
    return gfx.ink_mat()


def _c_gi(self):
    oliv = mat("helmet", "#5f6b36", rough=0.55, spec=0.3)
    d = gfx.dome("helm", HR * 1.1, (1.0, 1.08, 0.7), (0, 0.02, HR * 0.43), m=oliv, parent=self.headc, seg=36)
    gfx.outline(d, 0.025)
    gfx.cyl("brim", HR * 1.28, 0.05, (0, -0.02, HR * 0.43), m=oliv, parent=self.headc, seg=36, r2=HR * 1.2, sc=(1, 1.12, 1))
    gfx.mesh_poly("strap", gfx.ribbon_pts([(-HR * 0.9, -0.1), (-HR * 0.9, -0.5)], 0.05), (0, 0, 0), m=mat("strap", "#2b2e1b", rough=0.8), parent=self.headc).hide_render = True
    kh = mat("khaki", "#d6c89a", rough=0.8)
    gfx.mesh_poly("tshirt", [(-0.2, 0.0), (0.2, 0.0), (0.0, -0.45)], (0, -0.332, BH * 0.96), m=kh, parent=self.torso)
    belt = mat("gibelt", "#3a2f1c", rough=0.7)
    gfx.torus("gibelt", 0.4, 0.04, (0, 0, 0.3), m=belt, parent=self.torso, seg=32, rseg=8, sc=(1, 0.8, 1))
    for sx in (1, -1):
        gfx.box("pocket", (0.2, 0.04, 0.2), (sx * 0.2, -0.33, 0.62), m=mat("pocket", "#556030", rough=0.8), parent=self.torso)


def _c_radio(self):
    _c_gi(self)
    hp = mat("hphone", "#1b1b1f", rough=0.4, metal=0.4)
    gfx.torus("hpband", HR * 1.12, 0.028, (0, 0, HR * 0.1), (PI / 2, 0, 0), m=hp, parent=self.headc, seg=30, rseg=6, sc=(1, 1, 1)).hide_render = False
    for sx in (1, -1):
        gfx.sphere("cup", 0.17, (0.6, 1.0, 1.0), (sx * (HR + 0.06), 0, 0.02), m=hp, parent=self.headc, seg=14)


def _c_general(self):
    gold = mat("gengold", "#f1c232", rough=0.3, metal=0.8)
    olive = mat("genolive", "#4f5b2f", rough=0.6)
    crown = gfx.cyl("gcrown", HR * 1.0, 0.26, (0, 0.0, HR * 0.62), m=olive, parent=self.headc, seg=36, r2=HR * 1.12)
    gfx.outline(crown, 0.022)
    gfx.cyl("gband", HR * 1.03, 0.08, (0, 0, HR * 0.5), m=mat("gband", "#1d2210", rough=0.6), parent=self.headc, seg=36)
    gfx.box("visor", (0.76, 0.46, 0.04), (0, -HR * 0.92, HR * 0.5), (math.radians(-10), 0, 0), m=mat("gvisor", "#1b1d12", rough=0.35, spec=0.6), parent=self.headc, bevel=0.02)
    gfx.sphere("gbadge", 0.09, (1, 0.4, 1), (0, -HR * 1.1, HR * 0.64), m=gold, parent=self.headc, seg=12)
    mus = mat("genmus", "#cfd0d4", rough=0.8)
    for sx in (1, -1):
        gfx.sphere("must", 0.12, (1.6, 0.6, 0.8), (sx * 0.13, -HR + 0.03, -0.11), (0, 0, math.radians(-sx * 12)), m=mus, parent=self.headc, seg=16)
    for sx in (1, -1):
        for i in range(2):
            gfx.sphere("star", 0.045, (1, 0.5, 1), (sx * 0.34, -0.335, 0.95 + i * 0.12), m=gold, parent=self.torso, seg=8)
    for i in range(4):
        gfx.box("medal", (0.07, 0.03, 0.09), (0.18 - i * 0.075, -0.335, 0.78), m=mat("medal%d" % i, ["#c8202c", "#f1c232", "#1f5fc4", "#c8202c"][i], rough=0.4), parent=self.torso)
    gfx.mesh_poly("gcollar", [(-0.26, 0.0), (0.26, 0.0), (0.0, -0.5)], (0, -0.328, BH * 0.96), m=mat("gcol", "#e9e5d4", rough=0.7), parent=self.torso)
    gfx.torus("gbelt", 0.4, 0.045, (0, 0, 0.32), m=mat("gbelt", "#2c2013", rough=0.6), parent=self.torso, seg=32, rseg=8, sc=(1, 0.8, 1))


def _c_german(self):
    grey = mat("gercap", "#5d6269", rough=0.6)
    crown = gfx.cyl("ccrown", HR * 1.0, 0.3, (0, 0, HR * 0.64), m=grey, parent=self.headc, seg=36, r2=HR * 1.16)
    gfx.outline(crown, 0.022)
    gfx.cyl("cband", HR * 1.03, 0.08, (0, 0, HR * 0.5), m=mat("gerband", "#15171a", rough=0.6), parent=self.headc, seg=36)
    gfx.box("visor", (0.7, 0.4, 0.04), (0, -HR * 0.92, HR * 0.5), (math.radians(-10), 0, 0), m=mat("gvis2", "#101114", rough=0.35, spec=0.6), parent=self.headc, bevel=0.02)
    gfx.sphere("badge", 0.08, (1, 0.4, 1), (0, -HR * 1.1, HR * 0.62), m=mat("silver", "#d8dde6", rough=0.3, metal=0.9), parent=self.headc, seg=12)
    gfx.mesh_poly("gcol", [(-0.26, 0.0), (0.26, 0.0), (0.0, -0.5)], (0, -0.328, BH * 0.96), m=mat("gercol", "#3c4047", rough=0.7), parent=self.torso)
    gfx.torus("gbelt", 0.4, 0.045, (0, 0, 0.32), m=mat("gerbelt", "#141414", rough=0.5), parent=self.torso, seg=32, rseg=8, sc=(1, 0.8, 1))
    for sx in (1, -1):
        gfx.box("epaulet", (0.2, 0.1, 0.04), (sx * 0.34, 0, BH * 0.87), (0, math.radians(sx * 20), 0), m=mat("silver", "#d8dde6", rough=0.3, metal=0.9), parent=self.torso)


def _c_artist(self):
    red = mat("beret", "#b3262c", rough=0.8)
    b = gfx.dome("beret", HR * 1.12, (1.0, 1.0, 0.42), (0.1, 0.0, HR * 0.5), (math.radians(-6), math.radians(8), 0), m=red, parent=self.headc, seg=32)
    gfx.outline(b, 0.02)
    gfx.sphere("stalk", 0.05, m=red, loc=(0.1, 0, HR * 0.5 + HR * 0.46), parent=self.headc, seg=8)
    rnd = random.Random(7)
    for i, c in enumerate(["#e04a3a", "#3a8fe0", "#f1c232", "#3aa65a", "#9a4ad9", "#f08a2a"]):
        gfx.sphere("paint%d" % i, 0.07, (1, 0.3, 1), (rnd.uniform(-0.25, 0.25), -0.335, rnd.uniform(0.25, 0.95)), m=mat("paintdab" + c, c, rough=0.5), parent=self.torso, seg=10)
    gfx.box("scarf", (0.46, 0.2, 0.12), (0, -0.2, BH * 0.97), m=mat("scarf", "#c6342b", rough=0.9), parent=self.torso, bevel=0.04)


def _c_sculptor(self):
    cap = mat("flatcap", "#7a6a50", rough=0.9)
    d = gfx.dome("flatcap", HR * 1.1, (1.0, 1.05, 0.38), (0, 0.04, HR * 0.52), m=cap, parent=self.headc, seg=32)
    gfx.outline(d, 0.02)
    gfx.box("capvisor", (0.6, 0.3, 0.03), (0, -HR * 0.95, HR * 0.5), (math.radians(-8), 0, 0), m=cap, parent=self.headc, bevel=0.015)
    gfx.mesh_poly("apron", [(-0.32, 0.0), (0.32, 0.0), (0.38, -0.95), (-0.38, -0.95)], (0, -0.335, BH * 0.92), m=mat("apron", "#8b7355", rough=0.9), parent=self.torso)


for _n, _f in (("gi", _c_gi), ("radio", _c_radio), ("general", _c_general), ("german", _c_german),
               ("artist", _c_artist), ("sculptor", _c_sculptor)):
    setattr(chars.Char, "_costume_" + _n, _f)

TORSO = dict(gi="#68733f", radio="#68733f", general="#566535", german="#656a72", artist="#d9c9a8", sculptor="#8d6b49")

# arm presets used in the story
chars.Char.ARMS["salute"] = lambda s: (V((s * 0.35, -0.35, 0.95)), V((s * 1.0, 0.4, 0.0)))
chars.Char.ARMS["lift"] = lambda s: (V((s * 0.5, -0.45, 1.35)), V((s * 1.0, 0.3, 0.0)))
chars.Char.ARMS["bino"] = lambda s: (V((s * 0.12, -0.55, 0.9)), V((s * 1.0, 0.2, 0.0)))
chars.Char.ARMS["shh"] = lambda s: (V((s * 0.05, -0.45, 0.65)), V((s * 1.0, 0.3, 0.0)))
chars.Char.ARMS["paint"] = lambda s: (V((s * 0.2, -0.95, 0.35)), V((s * 0.6, 0.0, -1.0)))
chars.Char.ARMS["chisel"] = lambda s: (V((s * 0.3, -0.85, 0.15)), V((s * 0.5, 0.0, -1.0)))
chars.Char.ARMS["pump"] = lambda s: (V((s * 0.3, -0.85, -0.1)), V((s * 0.5, 0.0, -1.0)))


# ------------------------------------------------------------------ props ----
RUB = dict(color="#6c7b3a", rough=0.32, spec=0.65, coat=0.4)


def rubber(color="#6c7b3a"):
    return mat("rubber" + color, color, rough=0.3, spec=0.7, coat=0.5, bump=0.05, bump_scale=60)


def inflatable_tank(name, loc=(0, 0, 0), yaw=0.0, s=1.0, color="#6c7b3a", parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    m = rubber(color)
    dk = rubber("#3f4a28")
    hull = gfx.box(name + "_h", (4.6 * s, 2.4 * s, 1.0 * s), (0, 0, 1.05 * s), m=m, parent=r, bevel=0.38 * s)
    gfx.outline(hull, 0.05 * s)
    for sy in (1, -1):
        t = gfx.box(name + "_t", (5.0 * s, 0.78 * s, 0.95 * s), (0, sy * 1.32 * s, 0.58 * s), m=dk, parent=r, bevel=0.3 * s)
        gfx.outline(t, 0.04 * s)
    tur = gfx.sphere(name + "_u", 1.0, (1.15 * s, 0.95 * s, 0.55 * s), (-0.2 * s, 0, 1.75 * s), m=m, parent=r, seg=24)
    gfx.outline(tur, 0.05 * s)
    gfx.cyl(name + "_b", 0.17 * s, 2.7 * s, (1.9 * s, 0, 1.9 * s), (0, PI / 2 - 0.06, 0), m=dk, parent=r, seg=12)
    gfx.cyl(name + "_v", 0.07 * s, 0.35 * s, (-1.2 * s, 1.15 * s, 1.55 * s), m=mat("valve", "#d8d8d8", rough=0.3, metal=0.9), parent=r, seg=8)
    return r


def inflatable_truck(name, loc=(0, 0, 0), yaw=0.0, s=1.0, color="#6c7b3a", parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    m = rubber(color)
    dk = rubber("#3f4a28")
    cab = gfx.box(name + "_c", (1.7 * s, 2.0 * s, 1.5 * s), (1.9 * s, 0, 1.5 * s), m=m, parent=r, bevel=0.3 * s)
    gfx.outline(cab, 0.045 * s)
    bed = gfx.box(name + "_bed", (3.4 * s, 2.2 * s, 1.7 * s), (-0.7 * s, 0, 1.65 * s), m=m, parent=r, bevel=0.32 * s)
    gfx.outline(bed, 0.045 * s)
    for x in (1.9, -0.2, -1.5):
        for sy in (1, -1):
            gfx.cyl(name + "_w", 0.55 * s, 0.4 * s, (x * s, sy * 1.12 * s, 0.55 * s), (PI / 2, 0, 0), m=dk, parent=r, seg=16)
    return r


def inflatable_cannon(name, loc=(0, 0, 0), yaw=0.0, s=1.0, color="#6c7b3a", parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    m = rubber(color)
    dk = rubber("#3f4a28")
    gfx.cyl(name + "_b", 0.28 * s, 3.4 * s, (1.1 * s, 0, 1.3 * s), (0, PI / 2 - 0.25, 0), m=m, parent=r, seg=14)
    sh = gfx.box(name + "_s", (0.3 * s, 1.7 * s, 1.5 * s), (0.2 * s, 0, 1.0 * s), m=m, parent=r, bevel=0.14 * s)
    gfx.outline(sh, 0.04 * s)
    for sy in (1, -1):
        gfx.cyl(name + "_w", 0.7 * s, 0.35 * s, (-0.2 * s, sy * 1.1 * s, 0.7 * s), (PI / 2, 0, 0), m=dk, parent=r, seg=16)
    return r


def panzer(name, loc=(0, 0, 0), yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    g = mat("panzer", "#575c63", rough=0.55, metal=0.4)
    dk = mat("panzertrack", "#26282c", rough=0.7, metal=0.3)
    hull = gfx.box(name + "_h", (5.0 * s, 2.5 * s, 0.9 * s), (0, 0, 1.0 * s), m=g, parent=r, bevel=0.06 * s)
    gfx.outline(hull, 0.045 * s)
    for sy in (1, -1):
        t = gfx.box(name + "_t", (5.4 * s, 0.7 * s, 0.9 * s), (0, sy * 1.35 * s, 0.55 * s), m=dk, parent=r, bevel=0.2 * s)
        gfx.outline(t, 0.035 * s)
    tur = gfx.box(name + "_u", (2.0 * s, 1.8 * s, 0.9 * s), (-0.3 * s, 0, 1.85 * s), m=g, parent=r, bevel=0.12 * s)
    gfx.outline(tur, 0.045 * s)
    gfx.cyl(name + "_b", 0.15 * s, 3.4 * s, (2.0 * s, 0, 1.9 * s), (0, PI / 2, 0), m=dk, parent=r, seg=12)
    cr = [(-0.1, 0.35), (0.1, 0.35), (0.1, 0.1), (0.35, 0.1), (0.35, -0.1), (0.1, -0.1), (0.1, -0.35), (-0.1, -0.35), (-0.1, -0.1), (-0.35, -0.1), (-0.35, 0.1), (-0.1, 0.1)]
    cr = [(x * s, z * s) for x, z in cr]
    c = gfx.mesh_poly(name + "_x", cr, (-0.3 * s, -0.92 * s, 1.85 * s), m=mat("panzercross", "#f0f0f0", rough=0.6), parent=r)
    return r


def speaker_horn(name, loc, rot=(0, 0, 0), s=1.0, parent=None):
    r = gfx.empty(name, loc, rot, parent)
    m = mat("horn", "#c9ced6", rough=0.3, metal=0.9)
    dk = mat("horndark", "#22262c", rough=0.6)
    gfx.cyl(name + "_c", 0.55 * s, 1.1 * s, (0, 0, 0.55 * s), m=m, parent=r, seg=24, r2=0.12 * s)
    gfx.torus(name + "_r", 0.55 * s, 0.05 * s, (0, 0, 1.1 * s), m=m, parent=r, seg=24, rseg=8)
    gfx.cyl(name + "_in", 0.45 * s, 0.05 * s, (0, 0, 1.08 * s), m=dk, parent=r, seg=24)
    return r


def sound_truck(name, loc=(0, 0, 0), yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    oliv = mat("truckoliv", "#59673a", rough=0.5, spec=0.4)
    can = mat("canvas", "#a9a07d", rough=0.95)
    dk = mat("truckdark", "#222428", rough=0.6)
    cab = gfx.box(name + "_cab", (2.0 * s, 2.5 * s, 2.0 * s), (2.6 * s, 0, 1.9 * s), m=oliv, parent=r, bevel=0.12 * s)
    gfx.outline(cab, 0.05 * s)
    gfx.box(name + "_win", (0.05 * s, 1.9 * s, 0.8 * s), (3.62 * s, 0, 2.2 * s), m=mat("truckglass", "#9ec7e8", rough=0.1, spec=0.9), parent=r)
    bed = gfx.box(name + "_bed", (4.4 * s, 2.6 * s, 2.5 * s), (-0.7 * s, 0, 2.1 * s), m=can, parent=r, bevel=0.1 * s)
    gfx.outline(bed, 0.05 * s)
    gfx.box(name + "_ch", (7.8 * s, 2.3 * s, 0.3 * s), (0.2 * s, 0, 0.8 * s), m=dk, parent=r)
    for x in (2.6, -0.2, -1.9):
        for sy in (1, -1):
            w = gfx.cyl(name + "_w", 0.8 * s, 0.55 * s, (x * s, sy * 1.3 * s, 0.8 * s), (PI / 2, 0, 0), m=dk, parent=r, seg=18)
            gfx.outline(w, 0.03 * s)
    horns = []
    for i, (hx, hy) in enumerate([(-2.2, 0.8), (-2.2, -0.8), (-0.4, 0.8), (-0.4, -0.8)]):
        horns.append(speaker_horn(name + "_hn%d" % i, (hx * s, hy * s, 3.4 * s), (0, math.radians(75), math.radians(0)), 1.1 * s, r))
    return r


def pump(name, loc, yaw=0.0, parent=None, s=1.0):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    red = mat("pumpred", "#c4312b", rough=0.4, spec=0.5)
    gfx.box(name + "_b", (0.9 * s, 0.7 * s, 0.6 * s), (0, 0, 0.3 * s), m=red, parent=r, bevel=0.08 * s)
    gfx.cyl(name + "_s", 0.06 * s, 1.1 * s, (0, 0, 0.9 * s), m=mat("pumprod", "#cfd3d8", rough=0.3, metal=0.9), parent=r, seg=8)
    h = gfx.box(name + "_hd", (0.7 * s, 0.1 * s, 0.1 * s), (0, 0, 1.45 * s), m=mat("pumpgrip", "#222", rough=0.7), parent=r)
    r["handle"] = h.name
    return r


def hose(name, a, b, r=0.07, color="#1f2226"):
    h = gfx.cyl(name, 1.0, 1.0, m=mat("hose", color, rough=0.5), seg=8)
    gfx.stick(h, a, b, r)
    return h


def tree(name, loc, s=1.0, kind="round", parent=None, seed=0):
    r = gfx.empty(name, loc, (0, 0, 0), parent)
    rnd = random.Random(seed)
    trunk = mat("trunk", "#5a3c24", rough=0.9)
    if kind == "pine":
        g = mat("pine", "#1f4d34", rough=0.85)
        gfx.cyl(name + "_t", 0.22 * s, 1.4 * s, (0, 0, 0.7 * s), m=trunk, parent=r, seg=8)
        for i in range(4):
            gfx.cyl(name + "_c%d" % i, (1.5 - i * 0.28) * s, 1.5 * s, (0, 0, (1.4 + i * 0.95) * s), m=g, parent=r, seg=12, r2=0.02)
    else:
        g = mat("leaf%d" % (seed % 3), ["#3f7a3a", "#4a8a3c", "#35693a"][seed % 3], rough=0.85)
        gfx.cyl(name + "_t", 0.28 * s, 2.2 * s, (0, 0, 1.1 * s), m=trunk, parent=r, seg=8)
        for i in range(3):
            gfx.sphere(name + "_l%d" % i, (1.5 - i * 0.2) * s, (1, 1, 0.9), (rnd.uniform(-0.6, 0.6) * s, rnd.uniform(-0.6, 0.6) * s, (3.0 + i * 0.7) * s), m=g, parent=r, seg=14)
    return r


def farmhouse(name, loc, yaw=0.0, s=1.0, lit_windows=False, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    wall = mat("farmwall", "#d9c9a3", rough=0.9)
    roof = mat("farmroof", "#9a3b2e", rough=0.8)
    gfx.box(name + "_w", (7 * s, 5 * s, 3.2 * s), (0, 0, 1.6 * s), m=wall, parent=r, bevel=0.05)
    gfx.prism(name + "_r", 8 * s, 6 * s, 3.2 * s, 5.6 * s, (0, 0, 0), m=roof, parent=r)
    gfx.box(name + "_ch", (0.8 * s, 0.8 * s, 2 * s), (2.2 * s, 0, 5.2 * s), m=mat("chim", "#7a4a3a", rough=0.9), parent=r)
    wm = mat("winlit", "#ffd27a", rough=0.5, emit=(7.0 if lit_windows else 0.0)) if lit_windows else mat("windark", "#38455e", rough=0.3, spec=0.8)
    for x in (-2, 2):
        gfx.box(name + "_win", (0.9 * s, 0.1 * s, 1.1 * s), (x * s, -2.52 * s, 1.9 * s), m=wm, parent=r)
    gfx.box(name + "_door", (1.0 * s, 0.1 * s, 2.0 * s), (0, -2.52 * s, 1.0 * s), m=mat("door", "#5b3d25", rough=0.8), parent=r)
    return r


def church(name, loc, s=1.0, parent=None, color="#cfc7b8"):
    r = gfx.empty(name, loc, parent=parent)
    w = mat("church" + color, color, rough=0.9)
    gfx.box(name + "_n", (5 * s, 9 * s, 4 * s), (0, 0, 2 * s), m=w, parent=r)
    gfx.prism(name + "_r", 5.4 * s, 9.4 * s, 4 * s, 6 * s, (0, 0, 0), (0, 0, 0), m=mat("churchroof", "#59463a", rough=0.8), parent=r)
    gfx.box(name + "_tw", (2.4 * s, 2.4 * s, 9 * s), (0, -5 * s, 4.5 * s), m=w, parent=r)
    gfx.cyl(name + "_sp", 1.6 * s, 5 * s, (0, -5 * s, 11.5 * s), m=mat("spire", "#4a4a55", rough=0.7), parent=r, seg=4, r2=0.02)
    return r


def haybale(name, loc, yaw=0.0, s=1.0, parent=None):
    return gfx.cyl(name, 0.9 * s, 1.2 * s, (loc[0], loc[1], loc[2] + 0.9 * s), (PI / 2, 0, yaw), m=mat("hay", "#d6b04a", rough=0.95, bump=0.2, bump_scale=60), parent=parent, seg=20)


def fence(name, p0, p1, parent=None, post_every=2.0):
    a, b = V(p0), V(p1)
    d = b - a
    n = max(2, int(d.length / post_every))
    wood = mat("fencewood", "#7a5836", rough=0.9)
    for i in range(n + 1):
        p = a + d * (i / n)
        gfx.box(name + "_p", (0.14, 0.14, 1.2), (p.x, p.y, 0.6), m=wood, parent=parent)
    for z in (0.5, 0.95):
        r = gfx.box(name + "_r", (1, 0.08, 0.08), m=wood, parent=parent)
        r.scale = (d.length, 1, 1)
        r.location = ((a + b) / 2) + V((0, 0, z))
        r.rotation_euler = (0, 0, math.atan2(d.y, d.x))


def sandbags(name, loc, yaw=0.0, n=6, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    m = mat("sandbag", "#b9a57a", rough=0.95, bump=0.2, bump_scale=40)
    for row in range(2):
        for i in range(n - row):
            gfx.sphere(name + "_s", 0.5, (1.0, 0.6, 0.45), ((i - n / 2 + 0.5 * row) * 0.95, 0, 0.25 + row * 0.42), m=m, parent=r, seg=12)
    return r


def moon(loc, r=6.0):
    m = gfx.sphere("moon", r, m=mat("moon", "#fffbe8", rough=1.0, emit=3.2, emit_color="#fff4d0"), loc=loc, seg=32)
    m.visible_shadow = False
    return m


def terrain(kind="dusk", hill_color="#4c7a3a"):
    """Rolling ground + hill ring. Ground at z=0."""
    g = mat("grass" + hill_color, hill_color, rough=0.95, bump=0.25, bump_scale=18)
    gfx.box("ground", (400, 400, 0.4), (0, 60, -0.2), m=g)
    hills = [((-70, 120, 0), (55, 30, 14)), ((40, 150, 0), (70, 30, 20)), ((-10, 190, 0), (110, 30, 26)), ((110, 90, 0), (40, 28, 12)),
             ((-120, 80, 0), (45, 28, 12))]
    for i, (p, s) in enumerate(hills):
        c = ["#3f6a33", "#36602f", "#2f5629", "#44703a", "#3b6633"][i]
        gfx.sphere("hill%d" % i, 1.0, s, (p[0], p[1], -4), m=mat("hillc" + c, c, rough=0.95), seg=28)


def sky(time):
    if time == "dusk":
        gfx.world_gradient("#26306a", "#ff9a5a", "#ff9a5a", strength=0.85, power=0.55)
    elif time == "dawn":
        gfx.world_gradient("#7a96d6", "#ffd2a6", "#ffd2a6", strength=0.95, power=0.5)
    elif time == "night":
        gfx.world_gradient("#050a1c", "#1d2d63", "#0c1330", strength=0.6, power=0.6)
    else:
        gfx.world_gradient("#8fb2e8", "#e6eef7", "#cbd6e2", strength=1.0, power=0.6)


# ------------------------------------------------------------ monuments ----
def brandenburg_gate(name, loc, yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    st = mat("sandstone", "#d4c7a0", rough=0.85, bump=0.1, bump_scale=30)
    for i in range(6):
        x = (i - 2.5) * 2.2 * s
        c = gfx.cyl(name + "_c%d" % i, 0.7 * s, 9 * s, (x, 0, 4.5 * s), m=st, parent=r, seg=18)
        gfx.outline(c, 0.06 * s)
    gfx.box(name + "_b", (14.5 * s, 3.8 * s, 1.3 * s), (0, 0, 9.65 * s), m=st, parent=r, bevel=0.05)
    gfx.box(name + "_a", (14.5 * s, 3.2 * s, 1.7 * s), (0, 0, 11.2 * s), m=st, parent=r)
    gfx.box(name + "_q", (3.0 * s, 1.6 * s, 1.4 * s), (0, 0, 12.7 * s), m=mat("bronze", "#6b8f6a", rough=0.5, metal=0.5), parent=r, bevel=0.2)
    gfx.sphere(name + "_h", 0.9 * s, (1, 1, 1.2), (0, 0, 14.2 * s), m=mat("bronze", "#6b8f6a", rough=0.5, metal=0.5), parent=r)
    return r


def us_capitol(name, loc, yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    st = mat("marble", "#ece8de", rough=0.7)
    gfx.box(name + "_base", (22 * s, 6 * s, 3 * s), (0, 0, 1.5 * s), m=st, parent=r)
    for i in range(10):
        gfx.cyl(name + "_c%d" % i, 0.35 * s, 3.4 * s, ((i - 4.5) * 1.2 * s, -3.2 * s, 4.7 * s), m=st, parent=r, seg=12)
    gfx.box(name + "_r", (22 * s, 6 * s, 0.6 * s), (0, 0, 6.7 * s), m=st, parent=r)
    gfx.cyl(name + "_dr", 3.8 * s, 3 * s, (0, 0, 8.5 * s), m=st, parent=r, seg=32)
    d = gfx.dome(name + "_d", 4.2 * s, (1, 1, 0.95), (0, 0, 10 * s), m=st, parent=r, seg=32)
    gfx.outline(d, 0.08 * s)
    gfx.cyl(name + "_t", 0.5 * s, 1.5 * s, (0, 0, 14.5 * s), m=st, parent=r, seg=12, r2=0.2 * s)
    return r


def flag_us(name, loc, yaw=0.0, s=1.0, parent=None):
    return props.flag(name, "usa", loc, yaw, parent, s)


# --------------------------------------------------------- interior sets ----
def tent_interior(lit_k=1.0):
    """Big canvas tent, we look from inside. Floor z=0. Back wall at y=+8, front open (camera side)."""
    gfx.world_gradient("#0b0f1e", "#1d2540", "#0b0f1e", strength=0.35, power=0.6)
    can = mat("tentcanvas", "#b4a982", rough=0.95, bump=0.15, bump_scale=60)
    can2 = mat("tentcanvas2", "#8f855f", rough=0.95)
    gfx.box("tfloor", (30, 30, 0.3), (0, 4, -0.15), m=mat("tentfloor", "#5b4a33", rough=0.95, bump=0.2, bump_scale=30))
    gfx.prism("troof", 24, 19, 8.5, 13, (0, -3, 0), (0, 0, PI / 2), m=can)   # ridge along y, y in [-15, 9], back wall at y=9
    # roof ridge pole + posts
    gfx.cyl("pole", 0.16, 13, (0, 8.4, 6.5), m=mat("pole", "#5b3d25", rough=0.8), seg=10)
    for sx in (-1, 1):
        gfx.cyl("pole2", 0.14, 8.5, (sx * 9.3, 8.4, 4.2), m=mat("pole", "#5b3d25", rough=0.8), seg=8)
    # clutter: crates, cot, radio, flag, lanterns
    crate = mat("crate", "#8a6a3d", rough=0.85, bump=0.15, bump_scale=30)
    for i, (x, y, z, w) in enumerate([(-7.0, 7.6, 0.6, 1.6), (-5.6, 7.7, 0.6, 1.5), (-6.3, 7.6, 1.8, 1.4), (7.0, 7.4, 0.7, 1.8), (5.2, 7.7, 0.6, 1.5)]):
        c = gfx.box("crate%d" % i, (w, w, w), (x, y, z), (0, 0, 0.1 * i), m=crate, bevel=0.05)
        gfx.outline(c, 0.04)
    cot = gfx.box("cot", (1.6, 4.0, 0.5), (-7.8, 3.5, 0.55), m=mat("cot", "#6a7442", rough=0.9), bevel=0.05)
    props.flag("usflag", "usa", (-4.6, 8.5, 0.0), 0.0, None, 1.0)
    gfx.mesh_poly("poster", [(-1.0, 0), (1.0, 0), (1.0, 1.5), (-1.0, 1.5)], (6.0, 8.8, 3.2), m=mat("poster", "#d9c9a3", rough=0.9))
    for x in (-3.0, 3.2):
        lm = gfx.sphere("lant", 0.35, (1, 1, 1.3), (x, 4.0, 7.2), m=mat("lantern", "#ffcf86", rough=0.5, emit=14.0), seg=12)
        gfx.cyl("lantcage", 0.38, 0.7, (x, 4.0, 7.2), m=mat("lcage", "#2a2a2a", rough=0.5), seg=8).hide_render = True
        gfx.cyl("lantcord", 0.03, 2.0, (x, 4.0, 8.4), m=mat("lcord", "#222", rough=0.6), seg=6)
        gfx.point("lantlight", (x, 3.7, 7.0), 3500 * lit_k, "#ffb86a", 0.35)


def map_table(loc=(0, 4.0, 0), s=1.0):
    t = gfx.empty("maptable", loc)
    wood = mat("tablewood", "#7b5a36", rough=0.7, bump=0.1, bump_scale=30)
    top = gfx.box("ttop", (6.4, 3.8, 0.28), (0, 0, 2.1), m=wood, parent=t, bevel=0.05)
    gfx.outline(top, 0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            gfx.box("tleg", (0.28, 0.28, 2.0), (sx * 2.9, sy * 1.6, 1.0), m=wood, parent=t)
    mp = mat("mappaper", "#e6d9b0", rough=0.9)
    gfx.flat_poly("map", [(-3.0, -1.7), (3.0, -1.7), (3.0, 1.7), (-3.0, 1.7)], (0, 0, 2.26), m=mp, parent=t)
    gfx.flat_poly("river", gfx.ribbon_pts([(-3.0, 0.9), (-1.0, 0.3), (1.0, 0.8), (3.0, 0.1)], 0.22), (0, 0, 2.27), m=mat("maprive", "#5e9bd6", rough=0.6), parent=t)
    return t


# --------------------------------------------------------- archive room ----
def archive_room():
    gfx.world_gradient("#080a12", "#151a2c", "#080a12", strength=0.3, power=0.6)
    gfx.box("afloor", (30, 30, 0.3), (0, 6, -0.15), m=mat("afloor", "#3a3328", rough=0.4, spec=0.5))
    gfx.box("awall", (30, 0.3, 12), (0, 10, 6), m=mat("awall", "#2a3a3a", rough=0.9))
    box_m = mat("bankerbox", "#c9b48a", rough=0.9)
    shelf = mat("shelf", "#4a4f55", rough=0.6, metal=0.5)
    rnd = random.Random(3)
    for sx in (-6.5, 6.5):
        for z in (1.0, 3.0, 5.0, 7.0):
            gfx.box("shelfb", (5.0, 1.2, 0.12), (sx, 9.2, z - 0.55), m=shelf)
            for i in range(5):
                col = rnd.choice(["#c9b48a", "#b9a47a", "#d3c096", "#a99468"])
                b = gfx.box("bk", (0.8, 1.0, 0.85), (sx - 2.0 + i * 0.98, 9.2, z), m=mat("bankerbox" + col, col, rough=0.9), bevel=0.03)
    for sx in (-1, 1):
        gfx.box("shelfpost", (0.14, 1.2, 8.0), (sx * 9.0, 9.2, 4.0), m=shelf)
    gfx.box("desk", (7, 3, 0.3), (0, 3.0, 2.2), m=mat("deskw", "#5a3f27", rough=0.6), bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            gfx.box("dleg", (0.3, 0.3, 2.1), (sx * 3.2, 3.0 + sy * 1.2, 1.05), m=mat("deskw", "#5a3f27", rough=0.6))
    gfx.box("cab", (2.2, 1.4, 4.0), (-9.0, 7.0, 2.0), m=mat("cabinet", "#5d6670", rough=0.5, metal=0.5), bevel=0.05)
    gfx.cyl("lampbase", 0.35, 0.12, (-2.4, 3.2, 2.4), m=mat("lampb", "#222", rough=0.5), seg=14)
    gfx.sphere("lampbulb", 0.28, (1, 1, 0.8), (-2.4, 3.2, 4.0), m=mat("lampglow", "#fff0c0", emit=18.0), seg=12)
    gfx.cyl("lamparm", 0.05, 1.6, (-2.4, 3.2, 3.2), m=mat("lampb", "#222", rough=0.5), seg=8)


chars.Char.EXPR["talk"] = ("open", 0.1, ("open",), 0.03, 4.0)
chars.Char.EXPR["talkb"] = ("open", 0.1, ("flat",), 0.02, 4.0)


def jeep(name, loc, yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    oliv = mat("jeepoliv", "#5d6b38", rough=0.5, spec=0.4)
    dk = mat("jeepdark", "#1f2124", rough=0.7)
    b = gfx.box(name + "_b", (3.0 * s, 1.5 * s, 0.7 * s), (0, 0, 1.0 * s), m=oliv, parent=r, bevel=0.1 * s)
    gfx.outline(b, 0.04 * s)
    h = gfx.box(name + "_h", (1.1 * s, 1.4 * s, 0.5 * s), (1.5 * s, 0, 1.15 * s), m=oliv, parent=r, bevel=0.1 * s)
    gfx.box(name + "_ws", (0.05 * s, 1.3 * s, 0.7 * s), (0.5 * s, 0, 1.7 * s), (0, math.radians(-12), 0), m=mat("jeepglass", "#9ec7e8", rough=0.1, spec=0.9), parent=r)
    for x in (1.0, -1.0):
        for sy in (1, -1):
            gfx.cyl(name + "_w", 0.45 * s, 0.35 * s, (x * s, sy * 0.85 * s, 0.45 * s), (PI / 2, 0, 0), m=dk, parent=r, seg=16)
    return r


def army_tent(name, loc, yaw=0.0, s=1.0, parent=None):
    r = gfx.empty(name, loc, (0, 0, yaw), parent)
    m = mat("armytent", "#6f7a48", rough=0.95)
    t = gfx.prism(name + "_p", 8 * s, 5.5 * s, 2.2 * s, 4.4 * s, (0, 0, 0), m=m, parent=r)
    gfx.outline(t, 0.05 * s)
    gfx.box(name + "_d", (1.4 * s, 0.1 * s, 2.4 * s), (0, -2.78 * s, 1.2 * s), m=mat("tentdoor", "#2a2d1c", rough=0.9), parent=r)
    return r


def mist(n=6, z=0.9, spread=40, y0=10, alpha=0.16, color="#dfe6f2", seed=2):
    rnd = random.Random(seed)
    m = mat("mist" + color, color, rough=1.0, alpha=alpha)
    out = []
    for i in range(n):
        o = gfx.sphere("mist%d" % i, 1.0, (rnd.uniform(9, 16), rnd.uniform(5, 9), 0.9), (rnd.uniform(-spread, spread), y0 + rnd.uniform(-8, 30), z), m=m, seg=16)
        o.visible_shadow = False
        out.append(o)
    return out


def ghostify(root, glow="#7fb8ff", alpha=0.55, keep_face=True):
    gm = mat("ghostmat", glow, rough=0.5, emit=1.6, emit_color=glow, alpha=alpha)
    for ob in root.children_recursive:
        if ob.type != "MESH":
            continue
        nm = ob.name
        if nm.endswith("_ink"):
            ob.hide_render = True
            continue
        if keep_face and (ob.parent is not None and ob.parent.name.startswith(("eye", "brow", "mouth"))):
            continue
        if keep_face and ob.name.startswith(("m_", "ring", "sclera", "pupil", "dot", "lid", "lidline", "happy", "closed", "hearteye", "xeye", "brow")):
            continue
        ob.data.materials.clear()
        ob.data.materials.append(gm)
        ob.visible_shadow = False
