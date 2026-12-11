"""0.5.0 regression: retained shapes must be identical, removed ones must be reachable by params."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boot import install_as_package
install_as_package()
import bpy
import shape_draw
shape_draw.register()
sd = sys.modules["shape_draw.shape_draw"]
sc = bpy.context.scene.shape_draw
base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline.json")))

BOX_A, BOX_B, R, ANG = (0.0, 0.0), (2.0, 1.2), 1.0, 0.0
fails = []

def outline(mode, **kw):
    for k, v in kw.items():
        setattr(sc, k, v)
    fam = sd.shape_family(mode)
    if fam == 'BOX':
        return sd.box_shape(mode, BOX_A, BOX_B, sc, square=False)
    if fam == 'RADIAL':
        return sd.radial_shape(mode, (0, 0), R, ANG, sc)
    if fam == 'ARROW':
        return sd.arrow_points(BOX_A, (2.0, 0.6), sc.arrow_shaft)
    raise SystemExit("bad family")

def canon(points):
    return sorted((round(p["co"][0], 8), round(p["co"][1], 8),
                   round(p["h_in"][0], 8), round(p["h_in"][1], 8),
                   round(p["h_out"][0], 8), round(p["h_out"][1], 8), bool(p["smooth"])) for p in points)

def same_as_baseline(mode, **kw):
    pts = outline(mode, **kw)
    got = [[[round(c, 9) for c in (p["co"] if k == 0 else p["h_in"] if k == 1 else p["h_out"])]
            for k in range(3)] + [bool(p["smooth"])] for p in pts]
    want = base[mode]["points"]
    # the baseline harness rounded to 9 places the same way; compare exactly
    ok = got == want
    print(("  OK   " if ok else "  FAIL ") + f"identical to 0.4.0: {mode}")
    if not ok:
        fails.append(f"{mode} points changed")
    return pts

def same_as(mode_old, mode_new, **kw):
    """A removed shape must still be reachable with the new parameters (same points, any order)."""
    old = base[mode_old]["points"]
    old_pts = [{"co": (p[0][0], p[0][1]), "h_in": (p[1][0], p[1][1]),
                "h_out": (p[2][0], p[2][1]), "smooth": p[3]} for p in old]
    new_pts = outline(mode_new, **kw)
    a, b = canon(old_pts), canon(new_pts)
    ok = len(a) == len(b) and all(all(abs(u - v) < 1e-6 for u, v in zip(p, q)) for p, q in zip(a, b))
    print(("  OK   " if ok else "  FAIL ") + f"{mode_old:15s} == {mode_new}({', '.join(f'{k}={v}' for k, v in kw.items())})")
    if not ok:
        fails.append(f"{mode_old} != {mode_new}{kw}")
        print("      old:", canon(old_pts)[:4])
        print("      new:", canon(new_pts)[:4])
    return new_pts

def mesh_ok(mode, **kw):
    pts = outline(mode, **kw)
    samples = sd.dedupe_ring(sd.sample_outline(pts, 12))
    me = sd.build_mesh("t", [(s[0], s[1], s[2]) for s in samples], 0.5, sink=False)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bad = [e for e in bm.edges if not e.is_manifold]
    bm.free()
    n = (len(me.vertices), len(me.polygons))
    print(("  OK   " if not bad else "  FAIL ") + f"mesh closed: {mode} {n[0]}v {n[1]}f non-manifold={len(bad)}")
    if bad:
        fails.append(f"{mode} mesh not manifold")
    bpy.data.meshes.remove(me)

print("== retained shapes, bit-identical to 0.4.0 ==")
same_as_baseline('RECT')
same_as_baseline('POLYGON', sides=7)
same_as_baseline('SEMICIRCLE')
same_as_baseline('CROSS', thickness=0.3)
same_as_baseline('L_SHAPE', thickness=0.3)
same_as_baseline('T_SHAPE', thickness=0.3)
same_as_baseline('CHANNEL', thickness=0.3)
same_as_baseline('CHEVRON', thickness=0.3)
same_as_baseline('HEART')
same_as_baseline('ARROW', arrow_shaft=0.4)

print("== removed shapes, still reachable ==")
same_as('SLOT', 'RECT', corner=1.0, chamfer=0.0, slant=0.0, top_width=1.0)
same_as('ROUNDED', 'RECT', corner=0.15 / 0.6, chamfer=0.0, slant=0.0, top_width=1.0)
same_as('TRIANGLE', 'RECT', top_width=0.0, chamfer=0.0, corner=0.0, slant=0.0)
same_as('TRAPEZOID', 'RECT', top_width=0.4, chamfer=0.0, corner=0.0, slant=0.0)
same_as('PARALLELOGRAM', 'RECT', slant=0.3, top_width=1.0, chamfer=0.0)
same_as('DIAMOND', 'RECT', chamfer=1.0, corner=0.0, slant=0.0, top_width=1.0)
same_as('CIRCLE', 'ELLIPSE', aspect=1.0)
same_as('STAR', 'POLYGON', sides=10, inner=0.5, spin=0.0, round=0.0)
same_as('GEAR', 'LOBED', lobes=9, depth=0.25, lobed_top=0.34, lobed_valley=0.36)
same_as('FLOWER', 'LOBED', lobes=5, depth=0.3, lobed_top=1.0, lobed_valley=0.0)
same_as('RIGHT_TRIANGLE', 'RECT', top_width=0.0, apex=-1.0, chamfer=0.0, corner=0.0, slant=0.0)

print("== new shapes build closed meshes ==")
for m, kw in (('RECT', dict(corner=0.3)), ('RECT', dict(chamfer=0.5, apex=0.0)), ('RECT', dict(slant=0.4, top_width=0.3)),
              ('RECT', dict(round=0.0, corner=0.0, slant=0.0, top_width=0.0)),
              ('ELLIPSE', dict(aspect=0.4)), ('POLYGON', dict(sides=12, inner=0.4, spin=15, round=0.5)),
              ('LOBED', dict(lobes=8, depth=0.3, lobed_top=0.8, lobed_valley=0.0))):
    mesh_ok(m, **kw)

print("== open outline (2 points) ==")
pts2 = [{"co": (0.0, 0.0), "h_in": (0.0, 0.0), "h_out": (0.0, 0.0), "smooth": False},
        {"co": (2.0, 1.0), "h_in": (2.0, 1.0), "h_out": (2.0, 1.0), "smooth": False}]
cu = sd.build_curve("open", pts2, 0.0, 0.0, 2, 12, closed=False)
print("  splines:", len(cu.splines), "cyclic:", [sp.use_cyclic_u for sp in cu.splines],
      "points:", [len(sp.bezier_points) for sp in cu.splines])
if cu.splines[0].use_cyclic_u or len(cu.splines) != 1 or len(cu.splines[0].bezier_points) != 2:
    fails.append("open curve wrong")
bpy.data.curves.remove(cu)
cu = sd.build_curve("open_h", pts2, 0.5, 0.1, 2, 12, closed=False)
ok = not cu.splines[0].use_cyclic_u
print(("  OK   " if ok else "  FAIL ") + f"open curve with height/bevel: extrude={cu.extrude:.3f} bevel={cu.bevel_depth:.3f} cyclic={cu.splines[0].use_cyclic_u}")
bpy.data.curves.remove(cu)
print("  outline_ok closed:", sd.outline_ok(pts2, True), " open:", sd.outline_ok(pts2, False))

print("== store / load round trip on an open curve ==")
ob = bpy.data.objects.new("t_ob", bpy.data.curves.new("t_cu", 'CURVE'))
bpy.context.collection.objects.link(ob)
sd.store_outline(ob, pts2, 0.0, 'CURVE', 12, False, 0.0, 2, 0.0, False, closed=False)
d = sd.load_outline(ob)
print(("  OK   " if d["closed"] is False else "  FAIL ") + f"stored closed={d['closed']} output={d['output']} points={len(d['points'])}")
if d["closed"] is not False:
    fails.append("open flag lost")
bpy.data.objects.remove(ob)

shape_draw.unregister()
print()
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
for f in fails:
    print("  -", f)
