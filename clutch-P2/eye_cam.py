# Camera eye (alternative to stl/eye_axle.stl): hollow eye with the whole XIAO ESP32S3 Sense inside, lens = pupil.
# Writes stl/eye_cam_front.stl and stl/eye_cam_axle.stl (print orientation); stl/eye_cam_back.stl is kept as printed. Does not touch build.py or its files.
# Run:  ../.venv/bin/python eye_cam.py
import json, numpy as np, cadquery as cq, trimesh

CZ, CAGE_RI, CAGE_RO, SKIRT, HUB_R, BORE_R, AXLE_R = -12.0, 26.0, 29.0, 6.5, 6.5, 4.3, 4.0
BIG = 300
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def rb(x0, x1, y0, y1, z0, z1): return box(x0, x1, y0, y1, CZ+z0, CZ+z1)      # z given relative to the eye centre
def cylx(x0, x1, r, y=0.0, z=CZ): return cq.Workplane('YZ', origin=(x0, y, z)).circle(r).extrude(x1-x0)
def cylz(z0, z1, r, x=0.0, y=0.0): return cq.Workplane('XY', origin=(x, y, z0)).circle(r).extrude(z1-z0)
def sphere(r, at=(0, 0, 0)): return cq.Workplane('XY').sphere(r).translate((at[0], at[1], CZ+at[2]))
def rot(s, deg): return s.rotate((0, 0, CZ), (1, 0, CZ), -deg)
def clipx(s, x): return s.intersect(box(-x, x, -BIG, BIG, -BIG, BIG))
def slab(s, z0, z1): return s.intersect(rb(-BIG, BIG, -BIG, BIG, z0, z1))

# the dome that is already printed (copied from build.py) for the clash check
dome = sphere(CAGE_RO).cut(sphere(CAGE_RI)).intersect(box(-BIG, BIG, -BIG, BIG, CZ, BIG))
dome = dome.union(cylz(CZ-SKIRT, CZ, CAGE_RO).cut(cylz(CZ-SKIRT-1, CZ+1, CAGE_RI)))
for s in (-1, 1):
    x0, x1 = (-33, -25) if s < 0 else (25, 33)
    dome = dome.union(cylx(x0, x1, HUB_R)).union(box(x0, x1, -4, 4, CZ-SKIRT, CZ))
dome = dome.cut(cylx(-34, -20, BORE_R))

ER, ET, XCLIP = 24.0, 2.0, 23.0     # outer radius, wall, flattened sides (clear the dome's hubs)
RI = ER - ET
SPLIT = -3.0                        # joint plane = print base of the front half = flat side of the axle
BACK = -17.0                        # flat back of the eye = print base of the back half
PUPIL_R = 4.5                       # 9 mm hole for the ~7 mm lens
GRV_W, GRV_D = 3.4, 4.2             # wire groove in the flat side of the axle
LENS_TIP = 23.0
BRD_BOT = LENS_TIP - 15.0           # Seeed: 21 x 17.8 x 15 mm with top board and camera
TAPE = 1.0                          # foam tape between the board and the two tables
FIT = 0.25                          # sliding clearance of the lip
BEAD_R, BEAD_OUT = 1.2, 0.65        # snap bead radius, and how far it stands out of the lip (bite = BEAD_OUT - FIT)

ball = clipx(sphere(ER), XCLIP)
cavity = clipx(sphere(RI), XCLIP-ET)
# ---- front half and a SEPARATE axle. The one-piece version (63+ mm long) could not be put into the 52 mm dome:
# the eye now goes into the dome on its own and the axle is pushed in from outside, through the dome's hub.
SOCK = 0.15                                                               # push-fit clearance of the axle in its socket
axle = cylx(-46, -12.2, AXLE_R).intersect(rb(-BIG, BIG, -BIG, BIG, -3, BIG))
for s in (1, -1):
    axle = axle.cut(box(-46.1, -34, s*3.4 if s > 0 else -9, 9 if s > 0 else -3.4, -BIG, BIG))
    axle = axle.cut(box(-41.3, -38.7, s*2.4 if s > 0 else -9, 9 if s > 0 else -2.4, -BIG, BIG))
# v3: the round socket let the eye spin on the axle. The axle now ends in a tapered tongue that wedges into the
# rectangular slot of the front's end wall (3.8 wide, x -12..-10.5), which keys the eye against turning. The wire
# groove therefore stops at x = -17: the wires drop out of it just inside the eye wall and run under the axle.
axle = axle.cut(rb(-37.3, -17, -GRV_W/2, GRV_W/2, -3.1, -3+GRV_D))
tongue = cq.Workplane('XY', origin=(0, 0, CZ-3)).polyline([(-12.3, -1.9), (-9.5, -1.55), (-9.5, 1.55), (-12.3, 1.9)]).close().extrude(GRV_D)
axle = axle.union(tongue).clean()
boss = slab(cylx(-XCLIP+ET-.1, -10.5, 7.0), -3, BIG)                       # thick root that carries the socket
bump = slab(cylx(XCLIP-.1, XCLIP+1.5, 3.0), -3, BIG)                       # rides near the dome's right hub so the eye cannot slide along the axle
front = slab(ball.cut(cavity), SPLIT, BIG).union(boss).union(bump)
front = front.cut(slab(cylx(-XCLIP-.1, -12, AXLE_R+SOCK), -3.1, BIG))      # D-shaped socket, open to the joint face but narrower than the axle there
front = front.cut(rb(-12.1, -10.4, -GRV_W/2-.2, GRV_W/2+.2, -3.1, -3+GRV_D+.2))  # wires pass the end stop
front = front.cut(cylz(CZ+15, CZ+30, PUPIL_R))
BEAD = [(0, s*(np.sqrt((RI-FIT)**2-1.5**2)-(BEAD_R-BEAD_OUT)), -1.5) for s in (1, -1)]   # two snap beads, top and bottom: the click
for b in BEAD: front = front.cut(sphere(BEAD_R+.15, b))
front = front.clean()

# ---- back half: flat-bottomed cup, a lip that plugs into the front half, two tables that carry the board
back = slab(ball, BACK, SPLIT).cut(slab(cavity, BACK+ET, BIG))
lip_lo = slab(clipx(sphere(RI+.1), 18), -9.7, SPLIT)
lip_hi = slab(clipx(sphere(RI-FIT), 18), SPLIT, -.3)
cone = cq.Workplane('XY').add(cq.Solid.makeCone(RI+1, 20.3, 4.7, cq.Vector(0, 0, CZ-9.7), cq.Vector(0, 0, 1)))
lip = lip_lo.union(lip_hi).cut(sphere(20.3)).cut(cone).cut(rb(-BIG, -11.5, -8.5, 8.5, -BIG, BIG))
for b in BEAD: lip = lip.union(sphere(BEAD_R, b).intersect(rb(-BIG, BIG, -BIG, BIG, SPLIT+.3, -.3)))
tables = None
for s in (1, -1):
    t = rb(-5, 5, 6.5 if s > 0 else -12, 12 if s > 0 else -6.5, BACK+ET-.2, BRD_BOT-TAPE)
    tables = t if tables is None else tables.union(t)
back = back.union(lip).union(tables).cut(rb(XCLIP-2.2, XCLIP+.1, -4, 4, SPLIT-1.3, SPLIT+.1)).clean()   # slot to pry the halves apart with a fingernail or coin

# ---- electronics dummies
parts = {
 'lens': cylz(CZ+LENS_TIP-5, CZ+LENS_TIP, 3.5), 'camera': rb(-4, 4, -4, 4, BRD_BOT+7.5, LENS_TIP-5),
 'boards': rb(-8.9, 8.9, -10.5, 10.5, BRD_BOT, BRD_BOT+7.5), 'usb': rb(-4.5, 4.5, -12, -10.5, BRD_BOT+1.6, BRD_BOT+4.8),
 'spacers': rb(-8.9, -6.35, -8.9, 8.9, BRD_BOT-2.5, BRD_BOT).union(rb(6.35, 8.9, -8.9, 8.9, BRD_BOT-2.5, BRD_BOT)),
}
plugs = None
for x, i in ((7.62, 0), (7.62, 1), (7.62, 2), (-7.62, 2), (-7.62, 4), (-7.62, 5)):   # 5V, GND, 3V3 | D2, D4, D5
    p = rb(x-1.3, x+1.3, 7.62-2.54*i-1.3, 7.62-2.54*i+1.3, BRD_BOT-2.5-14, BRD_BOT-2.5)
    plugs = p if plugs is None else plugs.union(p)
parts['plugs'] = plugs

def vol(a, b):
    c = a.intersect(b).val()
    return round(c.Volume(), 2) if c.isValid() and c.Volume() > 0 else 0.0
EYE = [front, back, axle]
def vols(a_list, b_list): return round(sum(vol(a, b) for a in a_list for b in b_list), 2)
res = {'front_vs_back': vol(front, back), 'axle_vs_front': vol(axle, front), 'axle_vs_back': vol(axle, back), 'axle_vs_dome': vol(axle, dome)}
# assembly paths, not only the final position
res['path1_front_into_dome_from_behind'] = max(vol(front.translate((0, 0, -d)), dome) for d in (60, 45, 30, 20, 12, 6, 3, 1))
res['path2_axle_pushed_in_from_outside'] = max(vols([axle.translate((-d, 0, 0))], [front, dome]) for d in (40, 30, 22, 15, 10, 6, 3, 1))
res['path3_back_onto_front_from_behind'] = max(vols([back.translate((0, 0, -d))], [dome, axle]) for d in (40, 25, 15, 8, 4))
res['socket_opening_mm'] = round(2*float(np.sqrt((AXLE_R+SOCK)**2-9)), 2); res['wires_area_mm2'] = round(6*np.pi*.65**2, 1); res['groove_area_mm2'] = round(GRV_W*GRV_D, 1)
res.update({'eye_vs_dome_%d' % a: vols(EYE, [rot(dome, a)]) for a in (0, 30, 60, 90, 120, 150, 180)})
res.update({'eye_vs_' + k: vols(EYE, [v]) for k, v in parts.items()})
res.update(solids_axle=axle.solids().size(), solids_front=front.solids().size(), solids_back=back.solids().size(), bead_bite_mm=round(BEAD_OUT-FIT, 2),
           volume_front_cm3=round(front.val().Volume()/1000, 1), volume_back_cm3=round(back.val().Volume()/1000, 1))
import os; os.makedirs('study_eye_cam', exist_ok=True)
cq.exporters.export(front.translate((0, 0, -(CZ+SPLIT))), 'stl/eye_cam_front.stl', tolerance=.03, angularTolerance=.1)
cq.exporters.export(axle.translate((0, 0, -(CZ+SPLIT))), 'stl/eye_cam_axle.stl', tolerance=.03, angularTolerance=.1)
# stl/eye_cam_back.stl is already printed and unchanged: not re-exported
cq.exporters.export(axle, 'study_eye_cam/pose_axle.stl', tolerance=.05, angularTolerance=.15)
cq.exporters.export(front, 'study_eye_cam/pose_front.stl', tolerance=.05, angularTolerance=.15)
cq.exporters.export(back, 'study_eye_cam/pose_back.stl', tolerance=.05, angularTolerance=.15)
for n, s in parts.items(): cq.exporters.export(s, f'study_eye_cam/{n}.stl', tolerance=.05, angularTolerance=.15)
for n in ('eye_cam_front', 'eye_cam_axle'):
    m = trimesh.load(f'stl/{n}.stl'); m.merge_vertices(); m.export(f'stl/{n}.stl')
    res[n] = dict(watertight=bool(m.is_watertight), size=[round(float(v), 1) for v in m.extents], zmin=round(float(m.bounds[0][2]), 2))
json.dump(res, open('study_eye_cam/fit.json', 'w'), indent=1); print(json.dumps(res, indent=1))
# positive control: the checker must report a collision when there is one (old one-piece layout: axle already in the eye while entering the dome)
print('control_one_piece_into_dome', max(vols([front.translate((0, 0, -d)), axle.translate((0, 0, -d))], [dome]) for d in (20, 6, 1)))
