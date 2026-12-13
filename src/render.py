#!/usr/bin/env python3
"""Render a range of frames of the whole film with Blender (bpy).

  python src/render.py --start 0 --end 30 --out frames            # frames 0..29
  python src/render.py --shot 3 --out frames --scale 0.4 --samples 16  # quick look at shot 3

Every frame is rendered independently, so any range can run on any machine.
"""
import argparse, json, math, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def load():
    cfg = json.loads((ROOT / "config.json").read_text())
    tim = json.loads((ROOT / "assets/timings.json").read_text())
    return cfg, tim


def timeline(cfg, tim):
    """-> (total_frames, [(shot_def, f0, f1)])"""
    import shots
    fps = cfg["fps"]
    dur = tim["duration"] + cfg["tail_seconds"]
    total = int(math.ceil(dur * fps))
    words = tim["words"]
    starts = []
    for i, sd in enumerate(shots.SHOTS):
        t = 0.0 if i == 0 else max(0.0, words[sd["w0"]]["start"] - cfg["cut_lead_seconds"])
        starts.append(int(round(t * fps)))
    out = []
    for i, sd in enumerate(shots.SHOTS):
        f1 = starts[i + 1] if i + 1 < len(starts) else total
        out.append((sd, starts[i], f1))
    return total, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=None, help="exclusive")
    ap.add_argument("--shot", type=int, default=None, help="render only this shot (0-based)")
    ap.add_argument("--only", type=str, default=None, help="comma list of absolute frames to render")
    ap.add_argument("--out", default=str(ROOT / "frames"))
    ap.add_argument("--scale", type=float, default=1.0, help="resolution multiplier")
    ap.add_argument("--samples", type=int, default=None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true", help="NO rendering: build every shot, project actors through the camera, report framing problems")
    ap.add_argument("--stills", action="store_true", help="render 3 frames per shot (for a quick contact sheet)")
    a = ap.parse_args()

    cfg, tim = load()
    total, tl = timeline(cfg, tim)
    if a.list:
        for i, (sd, f0, f1) in enumerate(tl):
            print(f"shot {i:2d} {sd['name']:<14} frames {f0:4d}-{f1:4d}  ({(f1 - f0) / cfg['fps']:.2f}s)")
        print("total frames", total)
        return
    cfg["width"] = int(round(cfg["width"] * a.scale / 2) * 2)
    cfg["height"] = int(round(cfg["height"] * a.scale / 2) * 2)
    if a.samples:
        cfg["samples"] = a.samples
    if a.only:
        wanted = sorted({int(x) for x in a.only.split(",")})
    elif not a.stills:
        s, e = a.start, (a.end if a.end is not None else total)
        if a.shot is not None:
            s, e = tl[a.shot][1], tl[a.shot][2]
        wanted = list(range(s, min(e, total)))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    import bpy
    from lib import gfx, framing
    fps = cfg["fps"]

    def make(sd, f0, f1):
        sc = gfx.new_scene(cfg)
        ctx = type("Ctx", (), {})()
        ctx.cfg, ctx.fps, ctx.words = cfg, fps, tim["words"]
        ctx.t0 = f0 / fps
        ctx.dur = (f1 - f0) / fps
        ctx.total_dur = tim["duration"]
        ctx.tw = lambda idx, _c=ctx: tim["words"][idx]["start"] - _c.t0
        ctx.te = lambda idx, _c=ctx: tim["words"][idx]["end"] - _c.t0
        ctx.sc = sc
        ctx.watchlist = []
        ctx.watch = lambda fn, name, head=False, _c=ctx: _c.watchlist.append((fn, name, head))
        upd = sd["fn"](ctx)

        def update(t, _u=upd, _c=ctx, _sc=sc):
            _u(t)
            return framing.guard(_sc, _sc.camera, _c.watchlist) if (_c.watchlist and not __import__("os").environ.get("NOGUARD")) else (1.0, 0.0)
        return sc, ctx, update

    if a.check:
        import os
        dbg = os.environ.get("DBG")
        from bpy_extras.object_utils import world_to_camera_view
        bad = 0
        for si, (sd, f0, f1) in enumerate(tl):
            sc, ctx, update = make(sd, f0, f1)
            issues = []
            for fr_ in (0.04, 0.25, 0.5, 0.75, 0.96):
                t = fr_ * ctx.dur
                ls, sh = update(t)
                if ls < 0.82 or sh > 2.5:
                    issues.append(f"  t={t:.2f}s  guard had to change the shot a lot (lens x{ls:.2f}, camera moved {sh:.1f}) - recompose")
                bpy.context.view_layer.update()
                for fn, name, head in ctx.watchlist:
                    pt_ = fn()
                    if pt_ is None:
                        continue
                    x, y, z = world_to_camera_view(sc, sc.camera, pt_)
                    if dbg:
                        print(f"   dbg shot{si} t={t:.2f} {name} x={x:.2f} y={y:.2f} z={z:.1f} lens={sc.camera.data.lens:.1f}")
                    why = []
                    if z <= 0: why.append("behind camera")
                    if x < 0.10 or x > 0.90: why.append(f"x={x:.2f} near/outside side edge")
                    if y < 0.06 or y > 0.97: why.append(f"y={y:.2f} near/outside top/bottom")
                    if head and 0.22 < y < 0.38 and 0.1 < x < 0.9: why.append(f"y={y:.2f} head inside caption band")
                    if why:
                        issues.append(f"  t={t:.2f}s  {name}: " + ", ".join(why))
            print(f"shot {si:2d} {sd['name']:<11} {'OK' if not issues else 'ISSUES'}  ({len(ctx.watchlist)} watched)")
            for i_ in issues:
                print(i_)
            bad += bool(issues)
        print("shots with issues:", bad)
        return
    if a.stills:
        wanted = []
        for sd, f0, f1 in tl:
            n = f1 - f0
            wanted += [f0 + int(n * 0.15), f0 + int(n * 0.5), f0 + int(n * 0.85)]
    t_start = time.time()
    done = 0
    for si, (sd, f0, f1) in enumerate(tl):
        fr = [f for f in wanted if f0 <= f < f1]
        if not fr:
            continue
        sc, ctx, update = make(sd, f0, f1)
        for f in fr:
            update(f / fps - ctx.t0)
            sc.render.filepath = str(out / f"{f:05d}.png")
            bpy.ops.render.render(write_still=True)
            done += 1
            el = time.time() - t_start
            print(f"[shot {si} {sd['name']}] frame {f}  ({done}/{len(wanted)})  {el / done:.1f}s/frame", flush=True)


if __name__ == "__main__":
    main()
