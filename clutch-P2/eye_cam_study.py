# FIT STUDY ONLY (does not touch stl/ or build.py): camera in the pupil, whole XIAO inside a hollow eye.
# Run:  ../.venv/bin/python eye_cam_study.py
import json, numpy as np, cadquery as cq, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon, FancyBboxPatch

CZ, CAGE_RI, CAGE_RO, SKIRT, HUB_R, BORE_R, AXLE_R = -12.0, 26.0, 29.0, 6.5, 6.5, 4.3, 4.0
BIG = 300
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cylx(x0, x1, r, y=0.0, z=CZ): return cq.Workplane('YZ', origin=(x0, y, z)).circle(r).extrude(x1-x0)
def cylz(z0, z1, r, x=0.0, y=0.0): return cq.Workplane('XY', origin=(x, y, z0)).circle(r).extrude(z1-z0)
def sphere(r): return cq.Workplane('XY').sphere(r).translate((0, 0, CZ))
def rot(s, deg): return s.rotate((0, 0, CZ), (1, 0, CZ), -deg)
def rb(x0, x1, y0, y1, z0, z1): return box(x0, x1, y0, y1, CZ+z0, CZ+z1)   # box given relative to the eye centre

# dome exactly as in build.py (already printed)
dome = sphere(CAGE_RO).cut(sphere(CAGE_RI)).intersect(box(-BIG, BIG, -BIG, BIG, CZ, BIG))
dome = dome.union(cylz(CZ-SKIRT, CZ, CAGE_RO).cut(cylz(CZ-SKIRT-1, CZ+1, CAGE_RI)))
for s in (-1, 1):
    x0, x1 = (-33, -25) if s < 0 else (25, 33)
    dome = dome.union(cylx(x0, x1, HUB_R)).union(box(x0, x1, -4, 4, CZ-SKIRT, CZ))
dome = dome.cut(cylx(-34, -20, BORE_R))

# ---- new hollow eye
ER, ET, XCLIP = 24.0, 2.0, 23.0          # outer radius, wall, flattened sides so it clears the dome's hubs
SPLIT = -3.0                             # same flat plane as today's eye: the print base, and where the back cap joins
PUPIL_R = 4.5
GRV_W, GRV_D = 3.4, 4.2                  # wire groove in the flat side of the axle
ball = sphere(ER).intersect(box(-XCLIP, XCLIP, -BIG, BIG, -BIG, BIG))
cavity = sphere(ER-ET).intersect(box(-XCLIP+ET, XCLIP-ET, -BIG, BIG, -BIG, BIG))
hollow = ball.cut(cavity)
axle = cylx(-46, -XCLIP+ET, AXLE_R).intersect(box(-BIG, BIG, -BIG, BIG, CZ-3, BIG))
for s in (1, -1):
    axle = axle.cut(box(-46.1, -34, s*3.4 if s > 0 else -9, 9 if s > 0 else -3.4, -BIG, BIG))
    axle = axle.cut(box(-41.3, -38.7, s*2.4 if s > 0 else -9, 9 if s > 0 else -2.4, -BIG, BIG))
body = hollow.intersect(box(-BIG, BIG, -BIG, BIG, CZ+SPLIT, BIG)).union(axle)
body = body.cut(cylz(CZ+15, CZ+30, PUPIL_R)).cut(rb(-37.3, -XCLIP+ET+.1, -GRV_W/2, GRV_W/2, -3.1, -3+GRV_D)).clean()
cap = hollow.intersect(box(-BIG, BIG, -BIG, BIG, -BIG, CZ+SPLIT)).clean()

# ---- electronics dummies (relative to the eye centre; front = +z). XIAO ESP32S3 Sense, headers soldered on.
LENS_TIP = 23.0
BRD_BOT = LENS_TIP - 15.0                 # Seeed: 21 x 17.8 x 15 mm with the top board and camera
parts = {
 'lens': cylz(CZ+LENS_TIP-5, CZ+LENS_TIP, 3.5),
 'camera': rb(-4, 4, -4, 4, BRD_BOT+7.5, LENS_TIP-5),
 'boards': rb(-8.9, 8.9, -10.5, 10.5, BRD_BOT, BRD_BOT+7.5),
 'spacers': rb(-8.9, -6.35, -8.9, 8.9, BRD_BOT-2.5, BRD_BOT).union(rb(6.35, 8.9, -8.9, 8.9, BRD_BOT-2.5, BRD_BOT)),
}
plugs = None
for x, i in ((7.62, 0), (7.62, 1), (-7.62, 2), (-7.62, 4), (-7.62, 5)):   # 5V, GND | D2, D4, D5
    y = 7.62 - 2.54*i
    p = rb(x-1.3, x+1.3, y-1.3, y+1.3, BRD_BOT-2.5-14, BRD_BOT-2.5)
    plugs = p if plugs is None else plugs.union(p)
parts['plugs'] = plugs
PLUG_END = BRD_BOT-2.5-14

def vol(a, b):
    try: return round(a.intersect(b).val().Volume(), 2)
    except Exception: return 0.0
eye = body.union(cap)
res = {'eye_vs_dome_%d' % a: vol(eye, rot(dome, a)) for a in (0, 45, 90, 135, 180)}
res.update({'eye_shell_vs_' + k: vol(eye, v) for k, v in parts.items()})
res.update(dict(eye_outer_diameter=2*ER, eye_width=2*XCLIP, gap_to_dome=CAGE_RI-ER, gap_to_hub=25-XCLIP,
                room_behind_plugs_for_wire_bend=round(PLUG_END-(-(ER-ET)), 1),
                board_corner_radius=round(float(np.hypot(8.9, 10.5)), 1), cavity_radius_at_board=round(float(np.sqrt((ER-ET)**2-(BRD_BOT+7.5)**2)), 1),
                groove_area_mm2=round(GRV_W*GRV_D, 1), five_wires_area_mm2=round(5*np.pi*.65**2, 1)))
json.dump(res, open('study_eye_cam/fit.json', 'w'), indent=1); print(json.dumps(res, indent=1))
for n, s in dict(eye_body=body, eye_cap=cap, **parts).items():
    cq.exporters.export(s, f'study_eye_cam/{n}.stl', tolerance=.05, angularTolerance=.15)

# ================================================================= picture
def M(p):
    m = trimesh.load(p); m.merge_vertices()
    if len(m.faces) < 3000:
        v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 7); m = trimesh.Trimesh(v, f)
    return m
def draw(ax, items, cam, up=(0, 1, 0), light=(.3, .5, 1), pad=6):
    cam = np.array(cam, float); cam /= np.linalg.norm(cam)
    right = np.cross(up, cam); right /= np.linalg.norm(right); upv = np.cross(cam, right)
    L = np.array(light, float); L /= np.linalg.norm(L); Lw = L[0]*right + L[1]*upv + L[2]*cam
    polys, cols, depth = [], [], []
    for mesh, colour, off in items:
        t = (mesh.vertices + np.array(off, float))[mesh.faces]; n = mesh.face_normals
        keep = n @ cam > 0; t, n = t[keep], n[keep]
        sh = .35 + .65*np.clip(n @ Lw, 0, 1); base = np.array(matplotlib.colors.to_rgb(colour))
        polys.append(np.stack([t @ right, t @ upv], -1)); cols.append(sh[:, None]*base[None, :]); depth.append((t @ cam).mean(1))
    polys, cols, depth = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(depth)
    ax.add_collection(PolyCollection(polys[o], facecolors=cols[o], edgecolors=cols[o], linewidths=.2))
    lo, hi = polys.reshape(-1, 2).min(0), polys.reshape(-1, 2).max(0)
    ax.set_xlim(lo[0]-pad, hi[0]+pad); ax.set_ylim(lo[1]-pad, hi[1]+pad); ax.set_aspect('equal'); ax.axis('off')
S = {n: M(f'study_eye_cam/{n}.stl') for n in ['eye_body', 'eye_cap', 'lens', 'camera', 'boards', 'spacers', 'plugs']}
Pz = {n: M(f'pose/{n}.stl') for n in ['module_frame', 'servo', 'dome_open', 'eye_axle', 'pin_left', 'pin_right']}
BLUE, z0 = '#1f8fd0', (0, 0, 0)
base = [(Pz['module_frame'], '#e9e6df', z0), (Pz['servo'], '#3b6fd6', z0), (Pz['dome_open'], '#2b2b2e', z0), (Pz['pin_left'], '#f08a24', z0), (Pz['pin_right'], '#f08a24', z0)]
fig = plt.figure(figsize=(23, 13)); fig.patch.set_facecolor('white')
ax = fig.add_axes([.01, .52, .22, .38]); draw(ax, base + [(Pz['eye_axle'], BLUE, z0)], (.3, .3, 1))
ax.set_title('TODAY: solid eye, 34 mm', fontsize=15, fontweight='bold')
ax = fig.add_axes([.23, .52, .22, .38]); draw(ax, base + [(S['eye_body'], BLUE, z0), (S['eye_cap'], BLUE, z0), (S['lens'], '#111111', z0)], (.3, .3, 1))
ax.set_title('CAMERA EYE: hollow, 48 mm,\nlens is the pupil', fontsize=15, fontweight='bold')
ax = fig.add_axes([.01, .03, .44, .46])
ex = [(S['eye_body'], BLUE, (0, 0, 45)), (S['eye_cap'], '#1a78b0', (0, 0, -48))] + [(S[k], c, z0) for k, c in (('lens', '#111111'), ('camera', '#333333'), ('boards', '#2e7d4f'), ('spacers', '#111111'), ('plugs', '#c9a227'))]
draw(ax, ex, (.9, .45, .25), up=(0, 1, 0), light=(.2, .5, .9))
ax.set_title('Three things: front of eye with the axle  |  XIAO + camera + 5 wire plugs  |  back cap', fontsize=14, fontweight='bold', y=-.04)

# ---- cut-through seen from above (x across, front of the clutch at the top)
ax = fig.add_axes([.46, .25, .53, .66]); ax.set_aspect('equal'); ax.axis('off')
clipbox = Rectangle((-XCLIP, -30), 2*XCLIP, 60, transform=ax.transData)
ax.add_patch(Wedge((0, 0), CAGE_RO, 0, 180, width=3, fc='#2b2b2e', ec='none'))
for s in (-1, 1):
    ax.add_patch(Rectangle((s*CAGE_RI if s > 0 else -CAGE_RO, -SKIRT), 3, SKIRT, fc='#2b2b2e'))
    ax.add_patch(Rectangle((25 if s > 0 else -33, -HUB_R), 8, 2*HUB_R, fc='#2b2b2e'))
ax.add_patch(Rectangle((-46, -12), 12, 21, fc='#e9e6df', ec='#999'))                      # left post
ax.add_patch(Rectangle((36.8, -6.1), 28.5, 12.2, fc='#3b6fd6', ec='#234')); ax.add_patch(Rectangle((30.3, -2.3), 6.5, 4.6, fc='#fff', ec='#555'))
ax.add_patch(Rectangle((-46, -3), 46-XCLIP+ET, 7, fc=BLUE, ec='#0d3a78'))                 # axle
ax.add_patch(Rectangle((-37.3, -3), 37.3-XCLIP+ET, GRV_D, fc='#cfe8f7', ec='#0d3a78', ls='--'))
w = Wedge((0, 0), ER, 0, 360, width=ET, fc=BLUE, ec='#0d3a78'); ax.add_patch(w); w.set_clip_path(clipbox)
for s in (-1, 1):
    h = np.sqrt((ER-ET)**2-(XCLIP-ET)**2); ax.add_patch(Rectangle((s*XCLIP-(ET if s > 0 else 0), -h), ET, 2*h, fc=BLUE, ec='none'))
ax.add_patch(Rectangle((-21, -3), 0.2, GRV_D, fc='#cfe8f7', ec='none'))
ax.add_patch(Rectangle((-PUPIL_R, ER-ET-.6), 2*PUPIL_R, ET+1.2, fc='white', ec='none'))
ax.plot([-XCLIP, -np.sqrt((ER-ET)**2-9)], [SPLIT, SPLIT], color='white', lw=2); ax.plot([np.sqrt((ER-ET)**2-9), XCLIP], [SPLIT, SPLIT], color='white', lw=2)
ax.add_patch(Rectangle((-3.5, LENS_TIP-5), 7, 5, fc='#111')); ax.add_patch(Rectangle((-4, BRD_BOT+7.5), 8, LENS_TIP-5-BRD_BOT-7.5, fc='#333'))
ax.add_patch(Rectangle((-8.9, BRD_BOT), 17.8, 7.5, fc='#2e7d4f', ec='#143'))
for x in (-7.62, 7.62):
    ax.add_patch(Rectangle((x-1.27, BRD_BOT-2.5), 2.54, 2.5, fc='#111')); ax.add_patch(Rectangle((x-1.3, PLUG_END), 2.6, 14, fc='#c9a227', ec='#6b560f'))
t = np.linspace(0, 1, 40)
for x, c in ((-7.62, '#e67e22'), (7.62, '#c0392b')):
    p0, p1, p2, p3 = np.array([x, PLUG_END]), np.array([x, PLUG_END-7]), np.array([-14, -8 if x < 0 else -17]), np.array([-21, -1.2])
    b = ((1-t)**3)[:, None]*p0 + (3*(1-t)**2*t)[:, None]*p1 + (3*(1-t)*t**2)[:, None]*p2 + (t**3)[:, None]*p3
    ax.plot(b[:, 0], b[:, 1], color=c, lw=3)
ax.plot([-21, -36, -36], [-1.2, -1.2, -11], color='#c0392b', lw=3)
ax.add_patch(Polygon([(0, LENS_TIP), (-22, 60), (22, 60)], fc='#6fb0f5', alpha=.3, ec='none'))
def tag(xy, to, text, c='#c0392b'):
    ax.annotate(text, xy, to, fontsize=12, fontweight='bold', color=c, ha='center', va='center', zorder=20, arrowprops=dict(arrowstyle='-|>', color=c, lw=1.8), bbox=dict(boxstyle='round', fc='white', ec=c))
tag((0, LENS_TIP-2), (-30, 50), 'camera lens in the pupil')
tag((0, BRD_BOT+3.5), (45, 45), 'XIAO + top board\n(has the mic and SD card)', '#1d6b3f')
tag((7.62, PLUG_END+5), (45, -22), '5 jumper plugs\non the XIAO pins', '#8a6d0b')
tag((-28, -1), (-52, -26), 'wires leave in a groove\nunder the axle (5 wires\nneed 6.6 of 14.3 mm²)')
tag((0, -ER+1), (0, -34), 'back cap pops off to reach USB + SD card', '#0d3a78')
tag((20.5, 15.2), (52, 22), f'{CAGE_RI-ER:.0f} mm gap to the dome\n(dome already printed: fits)', '#333')
tag((-10, PLUG_END-4), (-50, 30), f'{res["room_behind_plugs_for_wire_bend"]:.1f} mm behind the plugs\nfor the wires to bend', '#333')
ax.text(0, 57, 'what the camera sees', fontsize=12, color='#1f5fa8', fontweight='bold', ha='center')
ax.text(-40, 12, 'post', fontsize=11, ha='center'); ax.text(51, 9, 'servo', fontsize=11, ha='center'); ax.text(-22, 31, 'dome\n(closed)', fontsize=11, ha='center', color='#333')
ax.set_xlim(-72, 72); ax.set_ylim(-40, 62)
ax.set_title('Cut through the middle, seen from above (front of the clutch at the top). Drawn to scale', fontsize=15, fontweight='bold')
ax = fig.add_axes([.47, .02, .51, .2]); ax.axis('off'); ax.set_xlim(0, 100); ax.set_ylim(0, 20)
ax.add_patch(FancyBboxPatch((.5, .5), 99, 19, boxstyle='round,pad=.3', fc='#f6f6f2', ec='#888'))
clash = max(v for k, v in res.items() if k.startswith('eye_vs') or k.startswith('eye_shell'))
ax.text(2, 16.5, f'FIT CHECK: {"no collisions" if clash == 0 else "COLLISION %.1f mm3" % clash}  (eye vs dome at 5 angles, electronics vs eye wall)', fontsize=14, fontweight='bold', color='#1d6b3f' if clash == 0 else '#c0392b')
ax.text(2, 1.5, 'Keeps: printed frame, dome, wedge pins (axle outside is unchanged)\nNew prints: eye front + axle, eye back cap\nStill unknown until measured: exact lens position on your board, height of your pin headers', fontsize=12.5, va='bottom', linespacing=1.5)
fig.suptitle('FIT STUDY: camera in the eye (whole XIAO inside a hollow eye). Print files NOT changed', fontsize=20, fontweight='bold')
fig.savefig('pictures/14_camera_in_eye_study.png', dpi=80)
