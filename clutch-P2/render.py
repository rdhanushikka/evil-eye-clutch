# Pictures of the P2 parts and the assembly order. Run after build.py:  ../.venv/bin/python render.py
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

COL = dict(bank='#f2f0e4', button='#d6332a', breadboard='#7ed6a5', frame='#e9e6df', servo='#3b6fd6', dome='#2b2b2e', eye='#1f8fd0', pin='#f08a24', shell='#b8964f', lid='#8f7440')
def M(n, d='pose'):
    m = trimesh.load(f'{d}/{n}.stl')
    if len(m.faces) < 3000:  # split big flat triangles so depth sorting looks right
        v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 7)
        m = trimesh.Trimesh(v, f)
    return m
P = {n: M(n) for n in ['eye_axle', 'dome', 'dome_open', 'dome_half', 'module_frame', 'servo', 'pin_left', 'pin_right', 'clutch_shell', 'clutch_lid', 'button', 'breadboard', 'bank']}


def draw(ax, items, cam, up=(0, 1, 0), light=(.3, .5, 1), pad=6):
    """items: list of (mesh, colour, offset). cam: direction from the scene toward the camera."""
    cam = np.array(cam, float); cam /= np.linalg.norm(cam)
    right = np.cross(up, cam); right /= np.linalg.norm(right)
    upv = np.cross(cam, right)
    L = np.array(light, float); L /= np.linalg.norm(L)
    Lw = L[0] * right + L[1] * upv + L[2] * cam
    polys, cols, depth = [], [], []
    for mesh, colour, off in items:
        v = mesh.vertices + np.array(off, float)
        t = v[mesh.faces]
        n = mesh.face_normals
        keep = n @ cam > 0
        t, n = t[keep], n[keep]
        xy = np.stack([t @ right, t @ upv], -1)
        sh = .35 + .65 * np.clip(n @ Lw, 0, 1)
        base = np.array(matplotlib.colors.to_rgb(colour))
        polys.append(xy); cols.append(sh[:, None] * base[None, :]); depth.append((t @ cam).mean(1))
    polys, cols, depth = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(depth)
    ax.add_collection(PolyCollection(polys[o], facecolors=cols[o], edgecolors=cols[o], linewidths=.2))
    lo, hi = polys.reshape(-1, 2).min(0), polys.reshape(-1, 2).max(0)
    ax.set_xlim(lo[0] - pad, hi[0] + pad); ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect('equal'); ax.axis('off')
    return right, upv


def note(ax, basis, p, text, dxy, colour='#c0392b'):
    r, u = basis
    p = np.array(p, float)
    x, y = p @ r, p @ u
    ax.annotate(text, (x, y), (x + dxy[0], y + dxy[1]), fontsize=12, fontweight='bold', color=colour, ha='center', va='center',
                arrowprops=dict(arrowstyle='-|>', color=colour, lw=2), bbox=dict(boxstyle='round', fc='white', ec=colour))


REAR = (-.4, -.8, -.75)  # frame lying face-down on the table, back side up
UPR = (0, 0, -1)
FRONT = (.35, .35, 1)

# ------------------------------------------------------------------ 1. the parts
fig, axs = plt.subplots(2, 3, figsize=(18, 11)); fig.patch.set_facecolor('white')
show = [('module_frame', 'frame', 'A  MODULE FRAME  (print 1)\nholds everything; walls guard the dome'),
        ('dome', 'dome', 'B  DOME  (print 1)\nthe cover that flips; 3 mm thick'),
        ('eye_axle', 'eye', 'C  EYE ON ITS AXLE  (print 1)\none piece, 8 mm axle built in'),
        ('wedge_pin', 'pin', 'D  WEDGE PIN  (print 3, one is a spare)\nreplaces every screw'),
        ('clutch_shell', 'shell', 'E  CLUTCH SHELL  (print 1)\n200 x 132 mm, same eye shape'),
        ('clutch_lid', 'lid', 'F  CLUTCH LID  (print 1)\npresses in at the back')]
for ax, (n, c, title) in zip(axs.flat, show):
    draw(ax, [(M(n, 'stl'), COL[c], (0, 0, 0))], (.5, -.8, .7), up=(0, 0, 1), light=(.3, .4, 1))
    ax.set_title(title, fontsize=15, fontweight='bold')
fig.suptitle('The 6 printed parts, shown the way they sit on the printer bed', fontsize=19, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig('pictures/1_parts.png', dpi=110); plt.close(fig)

# ------------------------------------------------------------------ 2. assembly order (seen from the BACK)
fig, axs = plt.subplots(2, 2, figsize=(18, 15)); fig.patch.set_facecolor('white')
F, S, D, E = (P['module_frame'], COL['frame']), (P['servo'], COL['servo']), (P['dome_open'], COL['dome']), (P['eye_axle'], COL['eye'])
PL, PR = (P['pin_left'], COL['pin']), (P['pin_right'], COL['pin'])
z0 = (0, 0, 0)
ax = axs[0, 0]
b = draw(ax, [F + (z0,), S + ((0, 0, -38),)], REAR, up=UPR, light=(.3, .6, .8))
note(ax, b, (50, 5, -56), 'servo drops straight down,\nshaft pointing at the middle', (45, 25))
note(ax, b, (46.4, 21, -24), 'its two ears go\nin these slots', (-55, 8))
ax.set_title(y=-.07, label='STEP 1   Servo into the frame', fontsize=17, fontweight='bold')
ax = axs[0, 1]
b = draw(ax, [F + (z0,), S + (z0,), PR + ((0, -38, 0),)], REAR, up=UPR, light=(.3, .6, .8))
note(ax, b, (53, -45, -20), 'slide a wedge pin\nacross, over the servo', (-10, -35))
note(ax, b, (33, 0, -12), 'push the white arm on,\npointing straight up.\nSnip it to 15 mm long', (-35, 55))
ax.set_title(y=-.07, label='STEP 2   Lock the servo with a pin', fontsize=17, fontweight='bold')
ax = axs[1, 0]
up = (0, 0, -42)
b = draw(ax, [F + (z0,), S + (z0,), PR + (z0,), D + (up,), E + (up,)], REAR, up=UPR, light=(.3, .6, .8))
note(ax, b, (0, 0, -85), 'eye sits inside the dome,\naxle poking out of the hole', (30, 32))
note(ax, b, (-40, 0, -54), 'axle drops\ninto this slot', (25, -32))
note(ax, b, (31.5, 0, -54), 'slot drops over\nthe white arm', (-45, 28))
ax.set_title(y=-.07, label='STEP 3   Lower the dome + eye in together', fontsize=17, fontweight='bold')
ax = axs[1, 1]
b = draw(ax, [F + (z0,), S + (z0,), PR + (z0,), D + (z0,), E + (z0,), PL + (z0,)], REAR, up=UPR, light=(.3, .6, .8))
note(ax, b, (-40, -14, -16), 'second wedge pin goes in\nthrough this window', (-45, -30))
note(ax, b, (-44, 40, -43), 'flip it over: it stands\non its walls to test', (-30, 28))
ax.set_title(y=-.07, label='STEP 4   Pin the axle. The module is finished', fontsize=17, fontweight='bold')
fig.suptitle('Building the module, lying FACE-DOWN on the table. Everything drops in from above, no screws', fontsize=20, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig('pictures/2_module_assembly.png', dpi=100); plt.close(fig)

# ------------------------------------------------------------------ 3. module working, then into the clutch
fig, axs = plt.subplots(2, 2, figsize=(18, 14)); fig.patch.set_facecolor('white')
base = [F + (z0,), S + (z0,), PR + (z0,), PL + (z0,), E + (z0,)]
for ax, d, t in ((axs[0, 0], 'dome', 'Module alone, CLOSED (dome covers the eye)'), (axs[0, 1], 'dome_open', 'Module alone, OPEN (dome parked behind the eye)')):
    draw(ax, base + [(P[d], COL['dome'], z0)], FRONT)
    ax.set_title(t, fontsize=16, fontweight='bold')
ax = axs[1, 0]
SH, LD = (P['clutch_shell'], COL['shell']), (P['clutch_lid'], COL['lid'])
b = draw(ax, [SH + ((0, 0, 95),), LD + ((0, 0, -120),), (P['bank'], COL['bank'], (0, 0, -55))] + base + [(P['dome'], COL['dome'], z0)], (.75, .4, .5))
note(ax, b, (-60, 40, 95), 'E shell', (-30, 45)); note(ax, b, (70, 35, -172), 'F lid', (30, 45)); note(ax, b, (55, 30, -100), 'power bank', (20, 50)); note(ax, b, (48, 42, -30), 'module', (5, 60))
ax.set_title(y=-.07, label='STEP 5   Module sits against the front wall;\npower bank lies flat behind it; the lid holds both', fontsize=16, fontweight='bold')
ax = axs[1, 1]
draw(ax, [SH + (z0,), LD + (z0,)] + base + [(P['dome_half'], COL['dome'], z0)], (.25, .3, 1))
ax.set_title('Finished clutch from the front (dome half-way open)', fontsize=16, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/3_clutch.png', dpi=100); plt.close(fig)
# ------------------------------------------------------------------ 5. where the electronics sit
fig, axs = plt.subplots(1, 2, figsize=(20, 9)); fig.patch.set_facecolor('white')
allin = [SH + (z0,)] + base + [(P['dome'], COL['dome'], z0), (P['button'], COL['button'], z0), (P['breadboard'], COL['breadboard'], z0)]
ax = axs[0]
b = draw(ax, allin, (.15, -.35, -1), up=(0, 1, 0), light=(.2, .5, .8))
note(ax, b, (-72, 28, -40), 'record button slides\ninto two rails', (-5, 38))
note(ax, b, (-60, -10, -44), 'small breadboard + XIAO\nstuck to the guard wall', (-45, -42))
note(ax, b, (-65, -60, -30), 'USB cable leaves\nthrough a notch here', (30, -22))
note(ax, b, (0, 41.5, -44), 'guard walls: wires stay\noutside, dome inside', (10, 32))
note(ax, b, (52, 5, -30), 'servo', (40, 30))
ax.set_title('BACK view with the lid off (so left and right are swapped)', fontsize=16, fontweight='bold', y=-.06)
ax = axs[1]
b = draw(ax, allin + [LD + (z0,)], (-.25, .6, 1), up=(0, 1, 0))
note(ax, b, (-74, 37, -24), 'record button on the top edge,\nleft of the eye', (-10, 40))
ax.set_title('FRONT view from slightly above', fontsize=16, fontweight='bold', y=-.06)
fig.tight_layout(); fig.savefig('pictures/5_electronics.png', dpi=95); plt.close(fig)
print('ok', {k: (len(v.faces), v.is_watertight) for k, v in P.items()})
