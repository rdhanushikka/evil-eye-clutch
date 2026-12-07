# Spacers for the dome's servo-arm slot. The dome sat 1.5 mm too close to the motor (measured on the print),
# so a spacer in the bottom of the slot pushes it back. Outline comes from the dome's own slot in build.py:
# slot 6.2 wide x 20 long, centre pocket dia 7.8, centre hole dia 5. Run: ../.venv/bin/python arm_spacer.py
import cadquery as cq, trimesh
FIT = 0.15
HUB_R = 6.5   # the dome's hub is only 13 mm across: the slot is 20 mm in the model but runs out of the hub, so the spacer must stay inside 13 mm
def spacer(t, marks):
    s = cq.Workplane('XY').rect(6.2-2*FIT, 20).extrude(t).union(cq.Workplane('XY').circle(3.9-FIT).extrude(t))
    s = s.intersect(cq.Workplane('XY').circle(HUB_R-.2).extrude(t)).cut(cq.Workplane('XY').circle(2.6).extrude(t))
    for i in range(marks):   # 1, 2 or 3 small holes at one end tell the thicknesses apart
        s = s.cut(cq.Workplane('XY').circle(.55).extrude(t).translate((-1.6+1.6*i, 4.9, 0)))
    return s
parts = [spacer(t, i+1).translate((10*i, 0, 0)) for i, t in enumerate((1.0, 1.5, 2.0))]
for i, p in enumerate(parts): cq.exporters.export(p, f'study_eye_cam/_sp{i}.stl', tolerance=.02, angularTolerance=.1)
ms = [trimesh.load(f'study_eye_cam/_sp{i}.stl') for i in range(3)]
for b in ms: b.merge_vertices()
m = trimesh.util.concatenate(ms); m.export('stl/arm_spacer_set.stl')
print('watertight', [b.is_watertight for b in ms], 'heights', [round(float(b.extents[2]), 2) for b in ms], 'size', m.extents.round(1), 'zmin', m.bounds[0][2])
