"""The 13 shots of the Ghost Army film. Each shot fn(ctx) builds a dressed set + lights and returns update(t)."""
import math
import bpy
from mathutils import Vector
from lib import gfx, util, chars, props, ww2
from lib.util import K, S, wob, lerp, smooth, pulse, path, yaw_to, ease_out, back_out
from lib.gfx import mat

PI = math.pi
def V(*a):
    return Vector(a[0] if len(a) == 1 else a)
C = chars.Char
T = ww2.TORSO


def shake(t, amp=0.03, f=1.3, seed=0.0):
    return V((wob(t, f, seed), wob(t, f * 1.13, seed + 3), wob(t, f * 0.87, seed + 7))) * amp


def set_cam(cam, t, keys, shake_amp=0.02, seed=0.0):
    p = path(t, keys)
    gfx.aim(cam, V(p[0:3]) + shake(t, shake_amp, 1.1, seed), V(p[3:6]) + shake(t, shake_amp * 0.5, 0.9, seed + 11),
            lens=p[6], roll=(p[7] if len(p) > 7 else 0.0))


def A(a, b, f, side):
    s = 1 if side == "R" else -1
    oa, pa = C.ARMS[a](s) if isinstance(a, str) else a
    ob, pb = C.ARMS[b](s) if isinstance(b, str) else b
    return (oa.lerp(ob, f), pa.lerp(pb, f))


def person(name, costume, loc, target, **kw):
    return C(name, costume, loc, yaw_to(loc, target), torso_color=kw.pop("color", T[costume]), **kw)


def pop(t, t0, dur=0.3):
    return back_out((t - t0) / dur)


def inflate(t, t0, dur=0.55):
    """0 -> 1 with overshoot and a little wobble: air filling a rubber tank."""
    f = (t - t0) / dur
    if f <= 0:
        return 0.02
    base = back_out(f, 2.2)
    return max(0.02, base + 0.05 * math.sin(f * 14) * max(0.0, 1 - f))


def walk(t, t0, t1, p0, p1):
    f = util.clamp((t - t0) / max(t1 - t0, 1e-3))
    moving = 0.0 < f < 1.0
    return V(p0).lerp(V(p1), f), ((t * 9.0, 0.34, 0.2) if moving else None)


def lights(key, fill=None, rim=None, tgt=(0, 0, 2.5)):
    """key/fill/rim = (pos, k, color[, size]) ; power scales with distance^2 so exposure is predictable."""
    gfx.lit("key", key[0], tgt, key[1], key[2], key[3] if len(key) > 3 else 8)
    if fill:
        gfx.lit("fill", fill[0], tgt, fill[1], fill[2], fill[3] if len(fill) > 3 else 9)
    if rim:
        gfx.lit("rim", rim[0], tgt, rim[1], rim[2], rim[3] if len(rim) > 3 else 6)


def setting_field(time, farm=True, lit=False):
    ww2.sky(time)
    ww2.terrain(time)
    if farm:
        ww2.farmhouse("farm", (-18, 40, 0), 0.25, 1.5, lit)
    ww2.church("church", (30, 80, 0), 1.3)
    for i, (x, y) in enumerate([(-8, 34), (-3, 38), (10, 31), (15, 36), (22, 29), (-24, 28), (-13, 26)]):
        ww2.tree("tree%d" % i, (x, y, 0), 1.7, "pine" if i % 2 else "round", seed=i)
    ww2.fence("fence", (-22, 18, 0), (26, 18, 0))
    for i, (x, y) in enumerate([(-9, 24), (-7.2, 25.2), (12, 22), (13.8, 23.4)]):
        ww2.haybale("hay%d" % i, (x, y, 0), 0.3 * i)


# ---------------------------------------------------------------- shot 0 ----
def shot_tank(ctx):
    setting_field("dusk", True, True)
    ww2.army_tent("ptent", (-14, 14, 0), 0.5, 1.0)
    ww2.jeep("jeep", (13, 12, 0), -0.4, 1.2)
    gfx.sun("sunset", (-34, 30, 9), (0, 0, 0), 4.5, "#ff9c5a", 2.0)
    lights(key=((-8, -12, 6), 11, "#ffd7a0"), fill=((9, -9, 3), 2.5, "#7f9cff"), rim=((10, 14, 6), 6, "#ff9a60"), tgt=(0, 0, 2))
    sol = person("gi", "gi", (-9, 0, 0), (2.5, -8))
    tank = ww2.inflatable_tank("tank", (1.4, 1.2, 0), 0.5, 0.5)
    cam = gfx.camera(28)
    tw = ctx.tw
    cur = [0.0]
    ctx.watch(lambda: sol.head_world() if cur[0] > tw(9) else None, "soldier", head=True)
    ctx.watch(lambda: tank.location + V((0, 0, 1.0)), "tank")

    def update(t):
        cur[0] = t
        p, st = walk(t, tw(7), tw(10) - 0.1, (-9, 0.0, 0), (-1.2, 0.0, 0))
        sol.place(p, yaw_to(p, (2.5, -8)))
        f = smooth((t - tw(10)) / 0.55)
        lift = ("lift", ) and A("rest", "lift", f, "R")
        sol.pose(face=S(t, [(0, "neutral"), (tw(10), "grin"), (tw(14), "smug")]), armR=lift, armL=A("rest", "hip", f, "L"),
                 step=st, crouch=0.35 * pulse(t, tw(10) - 0.25, tw(10) + 0.1, 0.12), t=t)
        hp = sol.hand_world("R")
        tank.location = V((1.4, 1.2, 0)).lerp(hp + V((0.35, 0.25, 0.25)), f)
        tank.rotation_euler = (0, 0, 0.5 * (1 - f) + wob(t, 2.0) * 0.03 * f)
        set_cam(cam, t, [(0, (7, -15, 4.2, 0.5, 0, 1.8, 28)), (tw(9), (3.4, -11.5, 3.2, 0.0, 0, 2.2, 32)),
                         (ctx.dur, (1.2, -9.4, 3.7, 0.1, 0, 3.0, 34))], 0.02)
    return update


# ---------------------------------------------------------------- shot 1 ----
def shot_map(ctx):
    ww2.tent_interior()
    t_ = ww2.map_table((0, 4.2, 0))
    gfx.lit("tablelight", (0, 0.5, 10.5), (0, 4.2, 2.3), 13, "#ffd29a", kind="SPOT", angle=55, blend=0.7)
    gfx.lit("fill", (0, -10, 4), (0, 4.2, 3), 2.2, "#7f9cff", 10)
    gen = person("general", "general", (0.9, 6.6, 0), (0.5, -8))
    aide = person("aide", "gi", (-2.4, 6.3, 0), (0.5, -8))
    blue = mat("usblue", "#2a6df0", rough=0.4, emit=0.3)
    red = mat("gerred", "#e5242c", rough=0.4, emit=0.4)
    for i in range(10):
        a = i * 2.4
        gfx.cyl("us%d" % i, 0.12, 0.16, (0.2 + math.cos(a) * (0.15 + 0.1 * (i % 3)), 0.1 + math.sin(a) * (0.15 + 0.1 * (i % 3)), 2.4), m=blue, seg=8)
    ar = [(-3, 4.4), (3, 4.4), (-3, 4.4)]
    arrows = []
    pts = [(0, -0.16), (1.1, -0.16), (1.1, -0.38), (1.9, 0), (1.1, 0.38), (1.1, 0.16), (0, 0.16)]
    starts = [(-2.4, 1.25, 0.0), (2.4, 1.25, PI), (-2.4, -1.25, 0.0), (2.4, -1.25, PI)]
    for i, (sx, sy, yw) in enumerate(starts):
        a = gfx.flat_poly("arrow%d" % i, pts, (0, 0, 2.3), yw + (0.4 if sy > 0 else -0.4) * (1 if yw == 0 else -1), m=red, parent=t_)
        arrows.append((a, sx, sy, yw))
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: gen.head_world(), "general", head=True)
    ctx.watch(lambda: aide.head_world(), "aide", head=True)

    def update(t):
        for i, (a, sx, sy, yw) in enumerate(arrows):
            f = smooth((t - tw(19) - i * 0.12) / 1.0)
            ang = math.atan2(-sy, -sx)
            a.rotation_euler = (-PI / 2, 0, ang)
            a.location = V((sx * (1 - f * 0.7) + (0 if False else 0), sy * (1 - f * 0.7), 2.3)) - V((math.cos(ang), math.sin(ang), 0)) * 0.0
        gen.pose(face=S(t, [(0, "think"), (tw(22), "worry"), (tw(27), "scared")]), armR=A("hip", "point", smooth((t - tw(18)) / 0.4), "R"),
                 armL="hip", head=(0, 8 * smooth(t / 1.0), 0), t=t)
        aide.pose(face=S(t, [(0, "neutral"), (tw(21), "scared")]), armR="hip", armL=A("rest", "face", smooth((t - tw(22)) / 0.3), "L"), t=t)
        set_cam(cam, t, [(0, (0.0, -3.4, 7.0, 0.1, 4.8, 3.0, 32)), (ctx.dur, (0.6, -2.0, 6.6, 0.1, 4.8, 3.0, 28))], 0.02, seed=1)
    return update


# ---------------------------------------------------------------- shot 2 ----
def shot_artists(ctx):
    setting_field("day", True, False)
    ww2.army_tent("ptent", (-16, 20, 0), 0.3, 1.1)
    ww2.jeep("jeep", (9, 8, 0), 3.4, 1.2)
    truck = ww2.sound_truck("truck", (-7, 9, 0), 0.0, 0.9)
    gfx.sun("sun", (-26, -12, 20), (0, 0, 0), 3.2, "#fff2dc", 4.0)
    lights(key=((-7, -12, 7), 8, "#ffeed8"), fill=((9, -10, 4), 2.5, "#9db8ff"), rim=((4, 14, 8), 4, "#ffffff"), tgt=(0, 0, 2.5))
    pt = person("painter", "artist", (-4.2, -0.4, 0), (-1, -9))
    sc = person("sculptor", "sculptor", (4.2, -0.4, 0), (1, -9))
    # easel + canvas
    easel = gfx.empty("easel", (-1.4, -0.4, 0), (0, 0, math.radians(8)))
    wood = mat("easelwood", "#8a6236", rough=0.8)
    for sx in (-0.6, 0.6):
        gfx.cyl("el", 0.05, 3.4, (sx, 0, 1.7), (0, 0, 0), m=wood, parent=easel, seg=8)
    gfx.box("canvas", (1.9, 0.06, 1.5), (0, -0.1, 2.5), m=mat("canvasw", "#f4f0e2", rough=0.9), parent=easel)
    gfx.mesh_poly("sky", [(-0.85, 0.0), (0.85, 0.0), (0.85, 0.65), (-0.85, 0.65)], (0, -0.14, 2.65), m=mat("paintsky", "#7fb6ee", rough=0.8), parent=easel)
    gfx.mesh_poly("hillp", gfx.circle_pts(0.7, 20, 0, -0.2, 1.4, 0.55), (0, -0.15, 2.5), m=mat("painthill", "#4c9a45", rough=0.8), parent=easel)
    ptank = ww2.inflatable_tank("painted", (0, -0.17, 2.3), 0.0, 0.09, parent=easel)
    ptank.rotation_euler = (PI / 2, 0, 0)
    # sculpture
    gfx.box("ped", (1.2, 1.2, 1.9), (1.6, -0.4, 0.95), m=mat("pedestal", "#9aa0a8", rough=0.7), bevel=0.04)
    bust = gfx.sphere("bust", 0.72, (0.9, 0.9, 1.1), (1.6, -0.4, 2.7), m=mat("stone", "#cfd0c8", rough=0.85, bump=0.2, bump_scale=50), seg=28)
    chips = [gfx.box("chip%d" % i, (0.1, 0.1, 0.1), (0, 0, -40), m=mat("stone", "#cfd0c8", rough=0.85)) for i in range(8)]
    cam = gfx.camera(28)
    tw = ctx.tw
    cam_t = [0.0]
    ctx.watch(lambda: pt.head_world() if cam_t[0] < tw(38) else None, "painter", head=True)
    ctx.watch(lambda: sc.head_world() if (cam_t[0] < tw(37) or cam_t[0] > tw(38) + 0.4) else None, "sculptor", head=True)

    def update(t):
        cam_t[0] = t
        arr = tw(36)
        p1, st1 = walk(t, 0.3, arr, (-4.2, -0.4, 0), (-3.4, -0.4, 0))
        p2, st2 = walk(t, 0.3, arr, (4.2, -0.4, 0), (3.4, -0.4, 0))
        pt.place(p1, yaw_to(p1, (-1, -9)))
        sc.place(p2, yaw_to(p2, (1, -9)))
        w = t * 7.0
        painting = smooth((t - tw(37) + 0.2) / 0.4)
        brush = (V(0.2, -0.95, 0.35) + V(math.sin(w) * 0.35, 0, math.cos(w * 1.3) * 0.25) * painting, V(0.6, 0, -1))
        pt.pose(face=S(t, [(0, "neutral"), (tw(37), "grin")]), armR=A("rest", brush, painting, "R"), armL="hip", step=st1, head=(-8, 2, 0), t=t)
        hit = (math.sin(t * 11.0) * 0.5 + 0.5)
        sc.pose(face=S(t, [(0, "neutral"), (tw(38), "grin")]), armR=A("rest", "chisel", smooth((t - tw(37)) / 0.3), "R"),
                armL=A("rest", (V(-0.3, -0.85, 0.2 + 0.25 * hit), V(-0.5, 0, -1)), smooth((t - tw(37)) / 0.3), "L"), step=st2, head=(8, 2, 0), t=t)
        ptank.scale = (1, 1, 1) if False else (0.09 * painting + 0.001,) * 3
        for i, c in enumerate(chips):
            lf = (t - tw(38) + 0.05 - i * 0.09) % 0.8 if t > tw(38) - 0.05 else -1
            if lf < 0:
                c.location = (0, 0, -40)
                continue
            pos, _, _ = props.ballistic(V((1.5, -1.0, 2.7)), V(math.cos(i * 2.1) * 2.0, -1.5, 3.0), lf, g=14.0, floor=0.1, slide=0)
            c.location = pos
            c.rotation_euler = (lf * 7, lf * 5, 0)
        set_cam(cam, t, [(0, (0.0, -18, 4.6, 0.0, 0, 2.2, 24)), (tw(36), (0, -17, 4.4, 0, 0, 2.4, 25)),
                         (tw(37) + 0.1, (-2.6, -10.5, 3.8, -2.6, 0, 3.0, 31)), (tw(38) + 0.1, (-0.6, -11.6, 3.9, -0.4, 0, 3.0, 29)),
                         (tw(38) + 0.6, (2.8, -10.5, 3.8, 2.6, 0, 3.0, 31)), (ctx.dur, (3.0, -10.0, 3.8, 2.8, 0, 3.0, 31))], 0.015)
    return update


# ---------------------------------------------------------------- shot 3 ----
def shot_general(ctx):
    ww2.tent_interior()
    gfx.lit("key", (-5, -5, 9), (-1.5, 2.0, 3.2), 14, "#ffd9a8", kind="SPOT", angle=50, blend=0.6)
    gfx.lit("fill", (6, -10, 4), (2, 2, 3), 2.2, "#7f9cff", 10)
    gfx.lit("rim", (0, 8, 8), (0, 2, 3), 4, "#ffb870", 6)
    gen = person("general", "general", (-1.9, 1.8, 0), (0.5, -7))
    arts = [person("a%d" % i, c, p, (-1, -7)) for i, (c, p) in enumerate([("artist", (1.9, 2.6, 0)), ("sculptor", (3.8, 3.2, 0)), ("artist", (5.5, 2.6, 0))])]
    brushes = []
    for i in range(3):
        b = gfx.cyl("brush%d" % i, 0.03, 1.4, m=mat("brushw", "#7a5a30", rough=0.7), seg=6)
        tip = gfx.sphere("tip%d" % i, 0.08, (1, 1, 1.6), m=mat("tipc", ["#e04a3a", "#3a8fe0", "#f1c232"][i], rough=0.5), seg=8)
        brushes.append((b, tip))
    cam = gfx.camera(32)
    tw = ctx.tw
    cur3 = [0.0]
    ctx.watch(lambda: gen.head_world(), "general", head=True)
    for a in arts:
        ctx.watch(lambda a=a: a.head_world() if cur3[0] > tw(47) + 0.3 else None, a.name, head=True)

    def update(t):
        cur3[0] = t
        yell = smooth((t - tw(44)) / 0.3)
        gen.pose(face=S(t, [(0, "neutral"), (tw(41), "angry"), (tw(44), "angry"), (tw(51) - 0.2, "shock")]),
                 armR=A("hip", "present", yell, "R"), armL=A("hip", "up", yell * smooth((t - tw(47)) / 0.3), "L"),
                 lean=(4 * yell, 0), head=(-6 * (1 - yell), 3 * yell, 0), t=t)
        for i, a in enumerate(arts):
            a.pose(face=S(t, [(0, "neutral"), (tw(44), "worry"), (tw(50), "dotsmirk")]), armR=A("rest", "salute", smooth((t - tw(48) + i * 0.1) / 0.25), "R"),
                   armL="hip", head=(8, 0, 0), t=t)
            b, tip = brushes[i]
            hp = a.hand_world("R")
            b.location = hp + V(0, 0, 0.3)
            tip.location = hp + V(0, 0, 1.0)
        set_cam(cam, t, [(0, (-1.2, -1.4, 3.9, -1.9, 1.8, 3.6, 36)), (tw(43), (-1.0, -2.2, 3.9, -1.6, 1.8, 3.6, 34)),
                         (tw(47), (1.8, -12.0, 4.6, 1.8, 3.0, 3.1, 26)), (ctx.dur, (1.8, -11.0, 4.5, 1.8, 3.0, 3.1, 25))], 0.02, seed=3)
    return update


# ---------------------------------------------------------------- shot 4 ----
def shot_rubber(ctx):
    ww2.sky("night")
    ww2.terrain("night", "#2c4a35")
    ww2.army_tent("ptent", (-12, 16, 0), 0.5, 1.0)
    ww2.jeep("jeep", (13, 10, 0), 3.0, 1.2)
    ww2.sandbags("bags", (-6, 7, 0), 0.2, 6)
    for i, (x, y) in enumerate([(-8, 28), (-2, 34), (11, 30), (17, 24)]):
        ww2.tree("tree%d" % i, (x, y, 0), 1.6, "pine", seed=i)
    ww2.moon((-20, 60, 34), 5.0)
    gfx.sun("moonlight", (-20, 40, 30), (0, 0, 0), 1.1, "#7fa6ff", 3.0)
    gfx.lit("lantern", (1.5, -2.0, 3.0), (3.6, 1.2, 0.8), 10, "#ffb060", 4, kind="AREA")
    gfx.lit("key", (-5, -9, 5), (0, 0, 2.2), 6, "#a8c4ff", 7)
    gfx.lit("rim", (6, 10, 6), (2, 0, 2), 6, "#4e78ff", 6)
    lm = gfx.sphere("lanternbulb", 0.25, m=mat("lantern", "#ffcf86", emit=14.0), loc=(1.5, -2.0, 1.4), seg=10)
    rub = []
    for i in range(7):
        rub.append(gfx.sphere("rubber%d" % i, 1.0, (1.3 + 0.2 * (i % 3), 0.9, 0.35 + 0.1 * (i % 2)), (3.6 + math.cos(i * 1.9) * 1.1, 1.4 + math.sin(i * 2.3) * 0.8, 0.3 + 0.28 * (i // 3)), (0.1 * i, 0.15 * i, i), m=ww2.rubber(), seg=18))
    ww2.pump("pump1", (4.6, -0.6, 0), 0.4)
    ww2.pump("pump2", (1.0, 3.4, 0), -0.3)
    ww2.hose("hose1", V(6.2, 0.0, 0.6), V(4.6, 1.2, 0.6))
    for i in range(3):
        gfx.box("case%d" % i, (1.2, 0.8, 0.8), (7.6 + i * 0.1, 2.6 + i * 0.1, 0.4 + i * 0.8), m=mat("case", "#5b4a30", rough=0.9), bevel=0.03)
    art = person("artist", "artist", (-1.2, -0.4, 0), (2.5, -7), color="#d9c9a8")
    gen = person("general", "general", (4.4, 0.4, 0), (1.5, -7))
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: art.head_world(), "artist", head=True)
    ctx.watch(lambda: gen.head_world(), "general", head=True)
    ctx.watch(lambda: V(3.6, 1.4, 1.0), "rubber")

    def update(t):
        pt = smooth((t - tw(57) + 0.1) / 0.4)
        art.pose(face="dotsmirk" if t > 0.3 else "smug", armR=A("hip", "point", pt, "R"), armL="hip", head=(-14 * pt, 0, 0), t=t)
        gen.pose(face=S(t, [(0, "angry"), (tw(60), "worry")]), armR="cross", armL="cross", t=t)
        set_cam(cam, t, [(0, (1.6, -11.5, 3.6, 1.8, 0.4, 2.7, 24)), (ctx.dur, (1.9, -10.5, 3.4, 2.0, 0.6, 2.6, 24))], 0.025, seed=4)
    return update


# ---------------------------------------------------------------- shot 5 ----
def shot_valley(ctx):
    ww2.sky("dawn")
    ww2.terrain("dawn", "#5b8a45")
    ww2.mist(7, 1.0, 38, 12, 0.14, "#fff0e0")
    gfx.sun("dawnsun", (26, 90, 7), (0, 0, 0), 4.2, "#ffbe84", 2.5)
    lights(key=((-12, -34, 12), 9, "#ffd8a8", 10), fill=((10, -30, 5), 2.6, "#9db8ff"), tgt=(0, 6, 2))
    items = []
    rows = [(6, "tank"), (13, "truck"), (20, "cannon"), (27, "tank"), (34, "truck"), (41, "cannon")]
    for ri, (y, kind) in enumerate(rows):
        for ci in range(5):
            x = (ci - 2) * 7.0 + (3.0 if ri % 2 else 0.0)
            fn = dict(tank=ww2.inflatable_tank, truck=ww2.inflatable_truck, cannon=ww2.inflatable_cannon)[kind]
            items.append(fn("inf%d_%d" % (ri, ci), (x, y, 0), PI / 2 * 0.0 + math.radians(90 + ((ri * 3 + ci * 5) % 9) - 4) - PI / 2, 0.9))
    ww2.farmhouse("farm", (-26, 52, 0), 0.25, 1.5, False)
    ww2.church("church", (24, 62, 0), 1.2)
    for i, (x, y) in enumerate([(-20, 46), (-15, 50), (18, 49), (25, 44)]):
        ww2.tree("tree%d" % i, (x, y, 0), 1.8, "pine", seed=i)
    sol = person("gi", "gi", (0.8, -17.5, 0), (0.5, -30))
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: sol.head_world(), "soldier", head=True)
    ctx.watch(lambda: V(0, 12, 2), "division")

    def update(t):
        for i, o in enumerate(items):
            f = inflate(t, 0.2 + i * 0.015, 0.4) if t < 0.9 else 1.0
            o.scale = (1, 1, 1)
        sol.pose(face=S(t, [(0, "smug"), (tw(71), "grin")]), armR="hip", armL=A("hip", "bino", smooth((t - tw(65)) / 0.4), "L"),
                 head=(-12, 0, 0), t=t)
        set_cam(cam, t, [(0, (-1.2, -26.5, 2.2, 1.0, 0.0, 2.8, 30)), (tw(66), (-0.8, -25.5, 3.8, 1.0, 4.0, 3.2, 29)),
                         (ctx.dur, (0.0, -24.5, 4.8, 1.0, 6.0, 3.6, 28))], 0.02, seed=5)
    return update


# ---------------------------------------------------------------- shot 6 ----
def shot_inflate(ctx):
    ww2.sky("dawn")
    ww2.terrain("dawn", "#5b8a45")
    ww2.mist(5, 1.0, 30, 14, 0.12, "#fff0e0")
    gfx.sun("dawnsun", (26, 70, 8), (0, 0, 0), 4.0, "#ffbe84", 2.5)
    lights(key=((-10, -14, 6), 12, "#ffd8a8"), fill=((10, -10, 3), 2.6, "#9db8ff"), rim=((4, 12, 7), 6, "#ffbc80"), tgt=(0, 0, 2))
    xs = [-5.0, 0.4, 5.6]
    tank = ww2.inflatable_tank("tank", (xs[0], 0, 0), -0.2, 0.7)
    truck = ww2.inflatable_truck("truck", (xs[1], 0.4, 0), 0.15, 0.6)
    cannon = ww2.inflatable_cannon("cannon", (xs[2], 0, 0), -0.25, 0.85)
    objs = [tank, truck, cannon]
    sols = [person("gi%d" % i, "gi", (x - 3.0 + (0.5 if i == 1 else 0), -2.6, 0), (x, -8)) for i, x in enumerate(xs)]
    pumps = [ww2.pump("pump%d" % i, (x - 1.4, -1.6, 0), 0.0, s=0.9) for i, x in enumerate(xs)]
    cam = gfx.camera(30)
    tw = ctx.tw
    camref = [0]
    for i, s_ in enumerate(sols):
        ctx.watch(lambda s_=s_: s_.head_world() if abs(s_.root.location.x - camref[0]) < 4.0 else None, s_.name, head=True)

    def update(t):
        camref[0] = path(t, [(0, (xs[0] - 1.4,)), (tw(73), (xs[1] - 1.4,)), (ctx.dur, (xs[2] - 1.4,))])[0]
        starts = [tw(72), tw(73), tw(74)]
        for i, (o, s_) in enumerate(zip(objs, sols)):
            k = inflate(t, starts[i], 0.5)
            o.scale = (k, k, k)
            ph = t * 9.0 + i
            dip = 0.5 + 0.5 * math.sin(ph)
            s_.pose(face="grin" if t > starts[i] + 0.3 else "worry", armR=A("rest", (V(0.3, -0.85, -0.1 - 0.3 * dip), V(0.5, 0, -1)), 1, "R"),
                    armL=A("rest", (V(-0.3, -0.85, -0.1 - 0.3 * dip), V(-0.5, 0, -1)), 1, "L"), crouch=0.25 * dip, lean=(10, 0), t=t)
            pumps[i].location = V(xs[i] - 1.5, -1.6, 0)
        set_cam(cam, t, [(0, (xs[0] - 1.4, -13.0, 3.4, xs[0] - 1.4, 0, 2.4, 30)), (tw(73), (xs[1] - 1.4, -13.0, 3.4, xs[1] - 1.4, 0, 2.4, 30)), (ctx.dur, (xs[2] - 1.4, -13.0, 3.4, xs[2] - 1.4, 0, 2.4, 30))], 0.02, seed=6)
    return update


# ---------------------------------------------------------------- shot 7 ----
def shot_sound(ctx):
    ww2.sky("night")
    ww2.terrain("night", "#26422f")
    ww2.moon((26, 70, 30), 5.5)
    gfx.sun("moonlight", (22, 40, 26), (0, 0, 0), 1.2, "#7fa6ff", 3.0)
    for i in range(7):
        ww2.panzer("far%d" % i, (14 + i * 4.0, 38 + (i % 2) * 2, 4.0), 3.14, 0.75)
    truck = ww2.sound_truck("truck", (-3.0, 0, 0), 0.0, 1.0)
    gfx.lit("key", (-9, -10, 7), (-1.5, 0, 2.5), 8, "#ffd6a0", 7)
    gfx.lit("rim", (-8, 10, 8), (0, 0, 3), 7, "#5b86ff", 6)
    gfx.lit("head", (8, -4, 3), (-0.5, 0, 2.5), 4, "#fff2c0", 5)
    gfx.beam("hl1", (0.6, -1.0, 1.0), (14, -3.0, 0.2), 14, 2.6, 0.15, "#fff2c0", 1.0, 0.16)
    ring_m = gfx.glow_mat("ring", "#bfe6ff", 2.5, 1.0)
    rings = [gfx.torus("ring%d" % i, 1.0, 0.03, (0, 0, -40), (0, PI / 2, 0), m=ring_m, seg=48, rseg=6) for i in range(7)]
    for r in rings:
        r.visible_shadow = False
    sol = person("gi", "gi", (2.6, -2.6, 0), (0.5, -8))
    gfx.sphere("bush", 1.0, (2, 1.2, 0.9), (-10, 6, 0.6), m=mat("bush", "#1f3d2b", rough=0.9), seg=14)
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: sol.head_world(), "soldier", head=True)
    ctx.watch(lambda: truck.location + V(0, 0, 2.5), "truck")

    def update(t):
        pulse_ = 0.5 + 0.5 * math.sin(t * 22.0)
        truck.location = V(-3.0, 0.0, 0.03 * pulse_)
        truck.scale = (1, 1, 1 + 0.01 * pulse_)
        for i, r in enumerate(rings):
            ph = ((t * 0.9) + i / len(rings)) % 1.0
            rad = 0.8 + ph * 10.0
            r.location = truck.location + V(1.5, 0, 3.9)
            r.scale = (rad, rad, rad)
            sc_ = 0.0 if t < tw(81) - 0.4 else 1.0
            r.scale = (rad * sc_ + 0.001,) * 3
        sol.pose(face=S(t, [(0, "worry"), (tw(83), "scared")]), armR=A("rest", "face", smooth((t - 0.3) / 0.3), "R"),
                 armL=A("rest", "face", smooth((t - 0.3) / 0.3), "L"), head=(0, 0, 4 * math.sin(t * 24)), crouch=0.1 * pulse_, t=t)
        set_cam(cam, t, [(0, (-2.6, -18.0, 4.4, -1.8, 0, 3.0, 26)), (ctx.dur, (-1.2, -17.0, 4.4, -0.8, 0, 3.0, 26))], 0.03 + 0.03 * pulse_, seed=7)
    return update


# ---------------------------------------------------------------- shot 8 ----
def shot_radio(ctx):
    ww2.tent_interior()
    gfx.lit("key", (-3.0, -4.0, 8.0), (0, 4.6, 3.0), 12, "#ffd29a", kind="SPOT", angle=45, blend=0.6)
    gfx.lit("fill", (6, -10, 4), (0, 4, 3), 2.0, "#7f9cff", 10)
    gfx.lit("rim", (0, 9, 9), (0, 4, 3), 4, "#ffb870", 6)
    op = person("radio", "radio", (0, 5.8, 0), (0, -8))
    desk = gfx.box("deskr", (4.0, 1.8, 0.25), (0, 4.2, 2.0), m=mat("deskr", "#6a4b2a", rough=0.7), bevel=0.04)
    for sx in (-1, 1):
        gfx.box("dl", (0.25, 0.25, 1.9), (sx * 1.8, 4.2, 0.95), m=mat("deskr", "#6a4b2a", rough=0.7))
    rad = gfx.box("radio", (2.0, 0.9, 0.9), (0, 4.0, 2.65), m=mat("radiobody", "#4c5732", rough=0.5), bevel=0.06)
    gfx.outline(rad, 0.04)
    for i in range(3):
        gfx.cyl("knob", 0.14, 0.12, (-0.6 + i * 0.6, 3.52, 2.7), (PI / 2, 0, 0), m=mat("knob", "#dfe2e6", rough=0.3, metal=0.9), seg=12)
    gfx.cyl("ant", 0.03, 3.0, (0.8, 4.2, 4.1), m=mat("ant", "#cfd3d8", rough=0.3, metal=0.9), seg=6)
    gfx.box("dial", (0.8, 0.04, 0.3), (0, 3.5, 2.95), m=mat("dialglow", "#bfffcf", emit=3.0))
    phr = ["ROGER", "TANKS MOVING", "OVER", "COPY THAT"]
    bub = []
    for i, tx in enumerate(phr):
        bg = gfx.box("bub%d" % i, (0.36 * len(tx) * 0.62 + 0.8, 0.08, 0.9), (0, 0, -30), m=mat("bubw", "#f6f6ee", rough=0.7), bevel=0.2)
        tt = gfx.text3d("btx%d" % i, tx, 0.42, 0.04, (0, 0, -30), m=mat("bubt", "#15171c", rough=0.6))
        bub.append((bg, tt))
    cam = gfx.camera(32)
    tw = ctx.tw
    ctx.watch(lambda: op.head_world(), "operator", head=True)

    def update(t):
        talk = (math.sin(t * 13.0) > 0)
        op.pose(face=("talk" if talk else "talkb"), armR=A("hip", "hold", smooth(t / 0.3), "R"), armL=A("hip", "up", smooth((t - 0.2) / 0.3), "L"),
                head=(5 * wob(t, 1.1), 2, 0), t=t)
        pos = [(-2.6, 2.2, 6.6), (2.3, 2.2, 7.6), (-2.2, 2.2, 8.6), (2.4, 2.2, 9.6)]
        for i, (bg, tt) in enumerate(bub):
            f = pop(t, 0.15 + i * 0.6, 0.25)
            x, y, z = pos[i]
            bg.location = (x, y, z); tt.location = (x, y - 0.06, z)
            bg.scale = (max(f, 0.001),) * 3; tt.scale = (max(f, 0.001),) * 3
            tt.rotation_euler = (PI / 2, 0, 0)
        set_cam(cam, t, [(0, (0.0, -3.0, 4.8, 0, 4.2, 4.4, 34)), (ctx.dur, (0.0, -2.0, 4.8, 0, 4.2, 4.4, 30))], 0.02, seed=8)
    return update


# ---------------------------------------------------------------- shot 9 ----
def shot_germans(ctx):
    ww2.sky("dawn")
    ww2.terrain("dawn", "#5b8a45")
    ww2.mist(6, 1.0, 40, 16, 0.14, "#fff0e0")
    ww2.brandenburg_gate("gate", (-30, 90, 0), 0.0, 2.2)
    gfx.sun("dawnsun", (24, 80, 7), (0, 0, 0), 4.0, "#ffbe84", 2.5)
    lights(key=((-9, -12, 6), 12, "#ffd8a8"), fill=((9, -9, 3), 2.5, "#9db8ff"), rim=((8, 12, 8), 6, "#ffbc80"), tgt=(0, 2, 2.5))
    ww2.tree("tr1", (-14, 26, 0), 1.8, "pine", seed=1)
    ww2.tree("tr2", (16, 30, 0), 1.8, "pine", seed=2)
    off = person("officer", "german", (0.4, 0, 0), (3.0, -9))
    pz = [ww2.panzer("pz%d" % i, (-14 + i * 0.0, 5 + i * 5.5, 0), 0.0, 0.8) for i in range(3)]
    fake = [ww2.inflatable_tank("fk%d" % i, (7 + (i % 3) * 5.5, 12 + (i // 3) * 7, 0), -0.4, 0.8) for i in range(6)]
    bino = [gfx.cyl("bn%d" % i, 0.11, 0.5, m=mat("binoc", "#1c1d22", rough=0.4, metal=0.4), seg=10) for i in range(2)]
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: off.head_world(), "officer", head=True)
    ctx.watch(lambda: V(8, 14, 1.5), "fake")

    def update(t):
        b = smooth((t - 0.0) / 0.3) * (1 - smooth((t - tw(107)) / 0.25))
        off.pose(face=S(t, [(0, "smug"), (tw(104), "think"), (tw(107), "shock"), (tw(108) + 0.3, "scared")]),
                 armR=A("hip", "bino", b, "R"), armL=A("hip", "bino", b, "L"), head=(-18, 0, 0), t=t)
        hw = off.head_world()
        for i, bn in enumerate(bino):
            bn.location = hw + V((-0.18 + i * 0.36) * 0.9 - 0.08, -0.62, 0.02)
            bn.rotation_euler = (PI / 2, 0, 0)
            bn.scale = (b + 0.001,) * 3
        for i, p_ in enumerate(pz):
            mv = max(0.0, t - tw(99))
            p_.location = V(-14 + mv * 2.4, 5 + i * 5.5, 0)
        for i, fk in enumerate(fake):
            d = smooth((t - tw(107) - i * 0.07) / 0.5)
            fk.scale = (1 + 0.3 * d, 1 + 0.3 * d, max(0.02, 1 - d))
        set_cam(cam, t, [(0, (1.6, -11.5, 3.9, 3.0, 3.0, 3.0, 28)), (ctx.dur, (2.2, -10.5, 4.0, 3.4, 3.0, 3.0, 28))], 0.02, seed=9)
    return update


# --------------------------------------------------------------- shot 10 ----
def shot_slip(ctx):
    ww2.sky("dawn")
    ww2.terrain("dawn", "#5b8a45")
    ww2.mist(6, 1.0, 40, 10, 0.16, "#fff0e0")
    gfx.sun("dawnsun", (28, 70, 6), (0, 0, 0), 3.6, "#ffbe84", 2.5)
    lights(key=((-6, -11, 6), 11, "#ffd8a8"), fill=((8, -8, 3), 2.6, "#9db8ff"), rim=((6, 10, 7), 7, "#ffbc80"), tgt=(0, 0, 2.5))
    for i in range(5):
        ww2.inflatable_tank("fk%d" % i, (-6 + i * 6.0, 26 + (i % 2) * 5, 0), 0.3, 0.9)
    truck = ww2.sound_truck("tr", (6, 8.0, 0), PI, 0.85)
    jeep = ww2.jeep("jp", (12, 4.0, 0), PI, 1.1)
    sols = [person("gi%d" % i, "gi", (4 - i * 3.0, 0, 0), (0, -8)) for i in range(3)]
    cam = gfx.camera(30)
    tw = ctx.tw
    for s_ in sols:
        ctx.watch(lambda s_=s_: s_.head_world(), s_.name, head=True)

    def update(t):
        for i, s_ in enumerate(sols):
            x = 3.4 - i * 2.9 - t * 1.6
            s_.place(V(x, 0, 0), yaw_to(V(x, 0, 0), (x, -8)) * 0)
            s_.pose(face=("grin" if i == 0 else "dotsmirk"), armR=A("hip", "shh", 1, "R"), armL="hip", step=(t * 7.0 + i, 0.18, 0.12),
                    crouch=0.15, lean=(8, 0), head=(0, 0, 0), t=t)
        truck.location = V(6 - t * 2.0, 8.0, 0)
        jeep.location = V(12 - t * 2.4, 4.0, 0)
        set_cam(cam, t, [(0, (1.0, -12.0, 3.2, 0.6, 0, 2.6, 30)), (ctx.dur, (-1.2, -12.0, 3.2, -1.6, 0, 2.6, 30))], 0.02, seed=10)
    return update


# --------------------------------------------------------------- shot 11 ----
def shot_classified(ctx):
    ww2.archive_room()
    gfx.lit("key", (0, -4, 11), (0, 4.0, 2.6), 14, "#ffe2b0", kind="SPOT", angle=50, blend=0.6)
    gfx.lit("fill", (0, -12, 5), (0, 5, 4), 2.0, "#6f8cff", 10)
    gfx.lit("rimw", (0, 2, 12), (0, 9, 5), 5, "#8fb0ff", 8)
    gen = person("general", "general", (0.4, 5.4, 0), (0, -8))
    minis = []
    for r in range(4):
        for c in range(5):
            minis.append(ww2.inflatable_tank("mini%d_%d" % (r, c), (-2.9 + c * 1.45, 9.4, 3.4 + r * 1.15), -PI / 2, 0.18))
    t20 = gfx.text3d("t20", "20+", 2.4, 0.3, (0, 8.9, 9.8), m=mat("t20", "#ffd23a", rough=0.35, emit=0.6))
    folder = gfx.box("folder", (1.8, 1.3, 0.1), (-0.8, 3.0, 2.4), (0, 0, 0.12), m=mat("folder", "#d8bf80", rough=0.8), bevel=0.02)
    stamp = gfx.empty("stamp", (0, 0, 0))
    gfx.cyl("stampbase", 0.45, 0.2, (0, 0, 0), m=mat("stampb", "#2b2b2f", rough=0.5), parent=stamp, seg=14)
    gfx.cyl("stamph", 0.14, 0.7, (0, 0, 0.45), m=mat("stampb", "#2b2b2f", rough=0.5), parent=stamp, seg=10)
    topsec = gfx.text3d("topsec", "TOP SECRET", 0.26, 0.03, (-0.8, 2.97, 2.47), (0, 0, 0.12), m=mat("tsred", "#d6222a", rough=0.5, emit=0.3))
    y96 = gfx.text3d("y96", "1996", 2.6, 0.3, (0, 8.9, 6.8), m=mat("y96", "#ffd23a", rough=0.35, emit=0.6))
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: gen.head_world(), "general", head=True)

    def update(t):
        for i, m_ in enumerate(minis):
            k = inflate(t, tw(118) + i * 0.045, 0.35)
            m_.scale = (k, k, k)
        pp = pop(t, tw(120) - 0.05, 0.3)
        t20.scale = (max(pp, 0.001),) * 3
        t20.rotation_euler = (PI / 2, 0, 0)
        s_t = tw(124)
        drop = smooth((t - (s_t - 0.35)) / 0.3)
        rise = smooth((t - (s_t + 0.1)) / 0.3)
        zz = lerp(5.0, 3.0, drop) + 1.5 * rise
        stamp.location = V(-0.8, 3.0, zz)
        topsec.scale = (1, 1, 1) if t > s_t else (0.001,) * 3
        y96.scale = (max(pop(t, tw(127) - 0.05, 0.3), 0.001),) * 3
        y96.rotation_euler = (PI / 2, 0, 0)
        t20.location = V(0, 8.9, 9.8 if t < tw(124) else 9.8)
        k96 = smooth((t - tw(124)) / 0.5)
        for m_ in minis:
            m_.hide_render = t > tw(124)
        t20.hide_render = t > tw(124)
        gen.pose(face=S(t, [(0, "smug"), (s_t, "grin"), (tw(127), "smirk")]), armR=A("hip", "up", drop * (1 - rise) + 0.0, "R"), armL="hip",
                 head=(0, 0, 0), t=t)
        hp = gen.hand_world("R")
        stamp.location = hp + V(0, -0.1, 0.2) if drop < 0.01 else V(-0.8, 3.0, zz)
        set_cam(cam, t, [(0, (0.0, -6.0, 5.0, 0, 9.0, 4.8, 30)), (tw(123), (0.0, -6.5, 5.0, 0, 9.0, 4.8, 30)), (ctx.dur, (0.4, -5.0, 4.6, 0.1, 6.0, 4.0, 32))], 0.02, seed=11)
    return update


# --------------------------------------------------------------- shot 12 ----
def shot_ghost(ctx):
    ww2.sky("night")
    ww2.terrain("night", "#1f3a33")
    ww2.moon((-10, 70, 38), 6.0)
    ww2.mist(10, 1.0, 26, 4, 0.22, "#aecbff")
    gfx.sun("moonlight", (-16, 40, 34), (0, 0, 0), 1.3, "#7fa6ff", 3.0)
    gfx.lit("key", (-6, -9, 6), (0, 0, 3), 7, "#9bbcff", 7)
    gfx.lit("rim", (8, 10, 8), (0, 2, 3), 7, "#5b86ff", 6)
    gt = ww2.inflatable_tank("gtank", (3.6, 2.0, 0), -0.4, 0.8)
    ww2.ghostify(gt, "#8fc4ff", 0.5, keep_face=False)
    gs = person("ghost", "gi", (-2.0, 0, 0), (1.0, -8))
    ww2.ghostify(gs.root, "#a8d0ff", 0.55)
    g2 = person("ghost2", "gi", (0.8, 2.6, 0), (0.5, -8))
    ww2.ghostify(g2.root, "#a8d0ff", 0.4)
    ttl1 = gfx.text3d("GHOST", "GHOST", 1.65, 0.25, (0, 9.0, 9.0), m=mat("gt1", "#e8f2ff", rough=0.4, emit=2.5, emit_color="#bfe0ff"))
    ttl2 = gfx.text3d("ARMY", "ARMY", 1.65, 0.25, (0, 9.0, 6.6), m=mat("gt2", "#e8f2ff", rough=0.4, emit=2.5, emit_color="#bfe0ff"))
    cam = gfx.camera(30)
    tw = ctx.tw
    ctx.watch(lambda: gs.head_world(), "ghost", head=True)
    ctx.watch(lambda: V(0, 9, 8), "title")

    def update(t):
        gs.pose(face="smug", armR="hip", armL=A("hip", "salute", smooth((t - 0.5) / 0.4), "L"), t=t)
        g2.pose(face="dotsmirk", armR="rest", armL="rest", t=t)
        gs.root.location = V(-2.0, 0, 0.25 + 0.2 * math.sin(t * 2.0))
        g2.root.location = V(0.8, 2.6, 0.2 + 0.2 * math.sin(t * 1.7 + 1))
        gt.location = V(3.6, 2.0, 0.3 + 0.15 * math.sin(t * 1.5))
        a = pop(t, tw(132) - 0.1, 0.4)
        b = pop(t, tw(133) - 0.05, 0.4)
        ttl1.scale = (max(a, 0.001),) * 3
        ttl2.scale = (max(b, 0.001),) * 3
        ttl1.rotation_euler = (PI / 2, 0, 0)
        ttl2.rotation_euler = (PI / 2, 0, 0)
        set_cam(cam, t, [(0, (0.0, -15.0, 4.8, 0.2, 4, 5.2, 28)), (ctx.dur, (0.0, -12.5, 5.2, 0.2, 4, 5.4, 30))], 0.02, seed=12)
    return update


# ==SHOTS==
SHOTS = [
    dict(name="tank", fn=shot_tank, w0=0),
    dict(name="map", fn=shot_map, w0=16),
    dict(name="artists", fn=shot_artists, w0=28),
    dict(name="general", fn=shot_general, w0=39),
    dict(name="rubber", fn=shot_rubber, w0=52),
    dict(name="valley", fn=shot_valley, w0=62),
    dict(name="inflate", fn=shot_inflate, w0=72),
    dict(name="sound", fn=shot_sound, w0=80),
    dict(name="radio", fn=shot_radio, w0=90),
    dict(name="germans", fn=shot_germans, w0=97),
    dict(name="slip", fn=shot_slip, w0=109),
    dict(name="classified", fn=shot_classified, w0=114),
    dict(name="ghost", fn=shot_ghost, w0=128),
]
