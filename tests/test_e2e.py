"""End-to-end: run the draw operator's finish/execute path with a fake modal state."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boot import install_as_package
install_as_package()
import bpy
import shape_draw
shape_draw.register()
sd = sys.modules["shape_draw.shape_draw"]
OP = sd.VIEW3D_OT_shape_draw
ctx = bpy.context
fails = []

class Col(list):
    def add(self):
        n = types.SimpleNamespace()
        self.append(n)
        return n

def fake_op(**over):
    f = types.SimpleNamespace()
    # operator properties (as the redo panel would hold them)
    f.height, f.symmetric, f.taper = 0.0, False, 1.0
    f.fillet, f.fillet_segments = 0.0, 4
    f.wrap, f.wrap_method, f.wrap_detail = True, 'WALK', 32
    f.use_surface_material = True
    f.output, f.bevel, f.bevel_segments, f.bevel_free_only = 'CURVE', 0.0, 2, False
    f.resolution, f.attach, f.open_outline = 12, 'OFF', False
    # captured state
    f.target, f.surface_material, f.is_text = "", "", False
    f.points, f.rings = Col(), Col()
    f.plane_origin, f.plane_normal, f.plane_xaxis = (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
    f.wrap_anchor, f.has_wrap_anchor = (0.0, 0.0), True
    f.text, f.text_font, f.text_box = "", "", (0.0, 0.0, 0.0, 0.0)
    f.rings_done, f.pts = [], []
    f.cur_height, f.cur_symmetric, f.cur_taper = f.height, False, 1.0
    f.locked_target, f.rings_added = "", 0
    f.mode, f.text_alone, f.q_text = 'OUTLINE', False, None
    f.plane = ((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    f.reports = []
    f.report = lambda kind, msg: f.reports.append((kind, msg))
    f._cleanup = lambda context: None
    f._settings = lambda context: ctx.scene.shape_draw
    f.execute = lambda context: OP.execute(f, context)
    for k, v in over.items():
        setattr(f, k, v)
    f.cur_height = f.height  # _finish copies the extruded height into the property
    ctx.scene.shape_draw.open_shape = bool(over.get("open_outline", False))  # what O switches
    return f

def P(x, y, smooth=False, h=None):
    h = h or (x, y)
    return {"co": (x, y), "h_in": h, "h_out": h, "smooth": smooth}

def finish(op, pts, rings_done=()):
    op.pts, op.rings_done = list(pts), [list(r) for r in rings_done]
    sd.VIEW3D_OT_shape_draw._finish(op, ctx)

def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FAIL ") + label + (f"   {extra}" if extra else ""))
    if not cond:
        fails.append(label)

# --- 1. two straight points, open outline: a plain bezier curve
for ob in list(ctx.scene.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
op = fake_op(open_outline=True)
finish(op, [P(0, 0), P(2, 0)])
ob = ctx.view_layer.objects.active
check("2 points + open makes one object", ob is not None and len(ctx.scene.objects) == 1,
      f"{len(ctx.scene.objects)} object(s)")
check("it is a curve, not a mesh", ob is not None and ob.type == 'CURVE', ob.type if ob else "-")
sp = ob.data.splines[0] if ob and ob.type == 'CURVE' else None
check("2 points stay one open spline of 2 points", sp is not None and not sp.use_cyclic_u and len(sp.bezier_points) == 2)
check("both points straight (VECTOR handles)", sp is not None and sp.bezier_points[0].handle_left_type == 'VECTOR')
d = sd.load_outline(ob)
check("the object remembers it is open", d is not None and d["closed"] is False)
check("stored as a curve", d is not None and d["output"] == 'CURVE')
xs = sorted(round((ob.matrix_world @ v.co).x, 6) for v in ob.data.splines[0].bezier_points)
check("outline sits where it was drawn", xs == [0.0, 2.0], f"world x={xs}")

# --- 2. same two points with a height and a bevel: a tube
op = fake_op(open_outline=True, height=0.5, bevel=0.1, wrap=False)
finish(op, [P(0, 0), P(2, 0)])
ob = ctx.view_layer.objects.active
check("open curve with height: extrude set", abs(ob.data.extrude - 0.15) < 1e-6, f"extrude={ob.data.extrude:.3f}")
check("open curve with bevel: round bevel", abs(ob.data.bevel_depth - 0.1) < 1e-6)

# --- 3. open outline asking for a mesh is turned into a curve, with a word about it
op = fake_op(open_outline=True, output='MESH')
finish(op, [P(0, 0), P(2, 1)])
ob = ctx.view_layer.objects.active
check("open + Mesh output gives a curve anyway", ob.type == 'CURVE', ob.type)
check("and says so", any("open outline" in m for _k, m in op.reports), str(op.reports))

# --- 4. closed 3 points still make a solid mesh
op = fake_op(output='MESH', height=0.4)
finish(op, [P(0, 0), P(2, 0), P(1, 1.5)])
ob = ctx.view_layer.objects.active
check("3 points closed -> mesh", ob.type == 'MESH')
check("mesh has caps and walls", len(ob.data.polygons) == 5, f"{len(ob.data.polygons)} faces")

# --- 5. two points with a curve between them (closed sliver) still works as before
op = fake_op(output='MESH', height=0.4)
finish(op, [P(0, 0), P(2, 0, smooth=True, h=(2, 0.8))])
ob = ctx.view_layer.objects.active
check("2 points with a handle still make a closed shape", ob.type == 'MESH', ob.type)

# --- 6. one point only is refused, in both modes
for open_ in (False, True):
    op = fake_op(open_outline=open_, output='CURVE')
    before = len(ctx.scene.objects)
    finish(op, [P(0, 0)])
    check(f"one point alone is refused (open={open_})", len(ctx.scene.objects) == before and op.reports,
          str(op.reports))

# --- 7. open + Attach Join is dropped politely
bpy.ops.mesh.primitive_cube_add()
target = ctx.view_layer.objects.active
op = fake_op(open_outline=True, attach='JOIN', target=target.name, locked_target=target.name)
finish(op, [P(0, 0), P(2, 0)])
check("open + Join doesn't cut into the cube", len(target.data.polygons) == 6, f"{len(target.data.polygons)} faces")
check("open + Join still makes the curve", any(o.type == 'CURVE' for o in ctx.scene.objects))

# --- 8. closed outline still attaches and joins as before
shapes_before = len([o for o in ctx.scene.objects if o.name.startswith("Shape")])
op = fake_op(output='MESH', height=0.5, attach='JOIN', target=target.name, locked_target=target.name)
finish(op, [P(2, 2), P(4, 2), P(4, 4), P(2, 4)])  # beside the cube, so the union has something new
check("closed shape joined into the cube", len(target.data.polygons) > 6,
      f"{len(target.data.polygons)} faces, {op.reports}")
check("the joined shape is merged away",
      len([o for o in ctx.scene.objects if o.name.startswith("Shape")]) == shapes_before,
      f"{len([o for o in ctx.scene.objects if o.name.startswith('Shape')])} shapes")

# --- 9. re-editing an open outline keeps it open
op = fake_op(open_outline=True)
finish(op, [P(0, 0), P(2, 0)])
ob = ctx.view_layer.objects.active
d = sd.load_outline(ob)
d["points"][1]["co"] = (2.0, 1.0)          # what dragging the end point does
d["points"][1]["h_in"] = (2.0, 1.0)
d["points"][1]["h_out"] = (2.0, 1.0)
old = sd.rebuild_from_outline(ob, d)
check("re-editing rebuilt the curve", ob.type == 'CURVE' and ob.data is not old)
check("and it is still open", not ob.data.splines[0].use_cyclic_u)
check("with the dragged point", abs(ob.data.splines[0].bezier_points[1].co.y - 1.0) < 1e-9)
bpy.data.curves.remove(old)
# a closed outline still rebuilds as a mesh
op = fake_op(output='MESH', height=0.3)
finish(op, [P(0, 0), P(1, 0), P(1, 1)])
ob = ctx.view_layer.objects.active
d = sd.load_outline(ob)
old2 = sd.rebuild_from_outline(ob, d)
check("re-editing a closed shape keeps it a mesh", ob.type == 'MESH')
bpy.data.meshes.remove(old2)

shape_draw.unregister()
print()
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
for f in fails:
    print("  -", f)
