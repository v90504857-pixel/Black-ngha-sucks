"""Per-frame framing guard: keeps the actors a shot cares about inside the vertical frame and
their heads out of the caption band. Pure function of the current camera, so any frame renders
identically on any machine."""
import math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

X_LO, X_HI = 0.14, 0.86          # keep actors inside this horizontal window
Y_LO, Y_HI = 0.10, 0.93
CAP_LO, CAP_HI = 0.20, 0.40      # caption band (fraction of frame height from the bottom)


def _ndc(sc, cam, pts):
    return [world_to_camera_view(sc, cam, p) for p in pts]


def guard(sc, cam, watchlist, min_lens=19.0):
    """Returns (lens_scale, shift_units) describing how much it had to change the shot."""
    bpy.context.view_layer.update()      # actors were just posed: make their matrices current
    pts, heads = [], []
    for fn, name, head in watchlist:
        p = fn()
        if p is None:
            continue
        pts.append(Vector(p))
        heads.append(head)
    if not pts:
        return 1.0, 0.0
    lens0 = cam.data.lens
    loc0 = cam.location.copy()
    for _ in range(10):
        bpy.context.view_layer.update()
        n = _ndc(sc, cam, pts)
        if any(v.z <= 0.05 for v in n):
            cam.data.lens = max(min_lens, cam.data.lens * 0.9)
            continue
        xs = [v.x for v in n]
        ys = [v.y for v in n]
        xmin, xmax = min(xs), max(xs)
        depth = sum(v.z for v in n) / len(n)
        tanv = 18.0 / cam.data.lens
        hh = depth * tanv
        hw = hh * (sc.render.resolution_x / sc.render.resolution_y)
        q = cam.matrix_world.to_quaternion()
        right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        moved = False
        if xmax - xmin > X_HI - X_LO:                       # does not fit -> zoom out
            if cam.data.lens <= min_lens:
                pass
            else:
                cam.data.lens = max(min_lens, cam.data.lens * 0.92)
                moved = True
        elif xmin < X_LO or xmax > X_HI:                    # fits -> re-centre sideways
            cam.location += right * (((xmin + xmax) / 2 - 0.5) * 2 * hw)
            moved = True
        # keep heads out of the caption band: push the actor up the frame
        for v, h in zip(n, heads):
            if h and CAP_LO < v.y < CAP_HI and X_LO - 0.1 < v.x < X_HI + 0.1:
                cam.location += up * ((v.y - 0.44) * 2 * hh) * 1.0
                moved = True
                break
        if max(ys) > Y_HI or min(ys) < Y_LO:
            if cam.data.lens > min_lens and (max(ys) - min(ys)) > (Y_HI - Y_LO):
                cam.data.lens = max(min_lens, cam.data.lens * 0.92)
                moved = True
        if not moved:
            break
    return cam.data.lens / lens0, (cam.location - loc0).length
