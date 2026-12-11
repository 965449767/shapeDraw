"""Every table the shape list feeds must agree: props exist, hints build, wheel keys work."""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boot import install_as_package
install_as_package()
import bpy, shape_draw
shape_draw.register()
sd = sys.modules["shape_draw.shape_draw"]
sc = bpy.context.scene.shape_draw
OP = sd.VIEW3D_OT_shape_draw
fails = []

def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FAIL ") + label + (f"   {extra}" if extra else ""))
    if not cond:
        fails.append(label)

props = {p.identifier for p in sd.ShapeDrawSettings.bl_rna.properties}
print("== every shape's options exist on the settings ==")
for mode, (name, icon, fam, count, amounts, tip) in sd.SHAPES.items():
    missing = ([count] if count and count not in props else []) + [a for a in amounts if a not in props]
    check(f"{mode}: count/options exist", not missing, str(missing))
for key, label in sd.COUNT_LABEL.items():
    check(f"COUNT_LABEL {key} is a setting", key in props)
for key in sd.AMOUNT_LABEL:
    check(f"AMOUNT_LABEL {key} is a setting", key in props)
check("AMOUNT_LABEL covers every shape option",
      {a for v in sd.SHAPES.values() for a in v[4]} <= set(sd.AMOUNT_LABEL))
check("COUNT_LABEL covers every count", {v[3] for v in sd.SHAPES.values() if v[3]} <= set(sd.COUNT_LABEL))

print("== enum, menu and hints ==")
items = [i.identifier for i in sd.ShapeDrawSettings.bl_rna.properties["mode"].enum_items]
check("enum is exactly SHAPES", items == list(sd.SHAPES), f"{len(items)} items")
check("menu shows every shape once",
      sorted(m for _t, modes in sd.SHAPE_MENU for m in modes) == sorted(sd.SHAPES))
check("no shape in the menu twice", len([m for _t, modes in sd.SHAPE_MENU for m in modes]) == len(sd.SHAPES))
check("menu icons/labels resolve", all(sd.SHAPES[m][1] and sd.SHAPES[m][0] for m in sd.SHAPES))
check("every mode has a hint", all(m in sd.MODE_HINTS and sd.MODE_HINTS[m] for m in sd.SHAPES))
check("P/R/C keys point at real shapes", all(v in sd.SHAPES for v in sd.MODE_KEYS.values()), str(sd.MODE_KEYS))
for m in sd.SHAPES:
    hint = sd.MODE_HINTS[m]
    bad = [w for w in ("None", "Wheel / + -:   ", "Shift+wheel / [ ]:   ") if w in hint]
    if bad:
        check(f"hint of {m} reads right", False, hint)
check("hints mention the new options or keys", all(
    ("Tab:" in sd.MODE_HINTS[m]) == (len(sd.SHAPES[m][4]) > 1) for m in sd.SHAPES))
check("legacy shape ids are gone", not any(k in items for k in
      ("ROUNDED", "SLOT", "CIRCLE", "TRIANGLE", "RIGHT_TRIANGLE", "DIAMOND", "PARALLELOGRAM", "TRAPEZOID",
       "STAR", "GEAR", "FLOWER")))

print("== wheel / Tab picks a real option for every shape ==")
for mode in sd.SHAPES:
    sc.mode = mode
    f = types.SimpleNamespace(mode=mode, amount_i=0, _settings=lambda c: sc)
    for i in range(len(sd.SHAPES[mode][4])):
        f.amount_i = i
        active = OP._active_amount(f)
        ok = (active is None) == (not sd.SHAPES[mode][4])
        check(f"{mode}: Tab {i} -> {active}", ok and (active is None or active in props))
    check(f"{mode}: amount text formats", all(isinstance(sd.amount_text(None, p, 0.42), str)
                                             for p in sd.SHAPES[mode][4]))

print("== settings defaults are sane ==")
check("corner default is 0 (a rectangle is a rectangle)", sc.corner == 0.0)
check("top_width default is 1 (no narrowing)", sc.top_width == 1.0)
check("inner default is 1 (a plain polygon)", sc.inner == 1.0)
check("outline is closed by default", sc.open_shape is False)
check("the polygon still has 6 corners", sc.sides == 6)
check("the cog still has 12 lobes", sc.lobes == 12)
sc.mode = 'OUTLINE'
shape_draw.unregister()
print()
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
for f_ in fails:
    print("  -", f_)
