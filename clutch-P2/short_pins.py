# Shorter wedge pins (same 4.7 x 2.5 mm section and head as stl/wedge_pin.stl, which is 52 mm long).
#  30 mm: servo pin. The servo block is 29.6 mm wide, so this ends flush instead of sticking out 22 mm.
#  20 mm: axle pin, put in from INSIDE the frame (31.5 mm of room between wall and post; the post is 18 mm wide).
# Run: ../.venv/bin/python short_pins.py
import cadquery as cq, trimesh
W, T = 4.7, 2.5
def pin(L):
    p = cq.Workplane('XY').box(L, W, T, centered=False).union(cq.Workplane('XY').box(4, W+5, T, centered=False).translate((-4, -2.5, 0)))
    return p.cut(cq.Workplane('XY').polyline([(L+.1, -.1), (L+.1, 1.2), (L-6, -.1)]).close().extrude(T))
ms = []
for i, L in enumerate((30, 20)):
    cq.exporters.export(pin(L).translate((0, 14*i, 0)), f'study_eye_cam/_p{i}.stl'); m = trimesh.load(f'study_eye_cam/_p{i}.stl'); m.merge_vertices(); ms.append(m)
m = trimesh.util.concatenate(ms); m.export('stl/wedge_pin_short.stl')
print([b.is_watertight for b in ms], m.extents.round(1), m.bounds[0][2])
