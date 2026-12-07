# Where the wires leave the axle groove inside the camera eye (cut through the middle, back of the eye at the top).
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
fig, ax = plt.subplots(figsize=(15, 8.5)); fig.patch.set_facecolor('white'); ax.set_aspect('equal'); ax.axis('off')
def R(x0, x1, z0, z1, c, ec='none', **k):   # x mirrored so the axle comes in from the right, z flipped so the back is up
    ax.add_patch(Rectangle((-x1, -z1), x1-x0, z1-z0, fc=c, ec=ec, **k))
BL, B2, DK, OR = '#1f8fd0', '#1a78b0', '#2b2b2e', '#f08a24'
R(-33, -25, 4.3, 6.5, DK); R(-33, -25, -6.5, -4.3, DK)                      # dome ring
ax.text(29, -8.3, 'ring on the dome', ha='center', fontsize=11)
R(-23, -21, 4.15, 14, BL); R(-21, -10.5, 4.15, 7, BL); R(-12, -10.5, 1.4, 4.2, BL)   # eye front: wall, boss, end wall
R(-23, -21, -14, -3, B2)                                                    # back half rim
R(-46, -12.2, -3, 4, OR, ec='#7a4a10')                                       # axle
R(-37.3, -17, -3, 1.2, '#ffe2bf', ec='#7a4a10', ls='--')                     # groove
ax.add_patch(Polygon([(12.3, 3), (9.5, 3), (9.5, -1.2), (12.3, -1.2)], fc='#c96a10', ec='#7a4a10'))   # tongue
ax.plot([24.5, 10], [3, 3], color='#555', lw=1, ls=':'); ax.text(6, 3.2, 'joint between front and back', fontsize=10, color='#555', va='bottom', ha='center')
t = np.linspace(0, 1, 60)
for k, c in enumerate(('#c0392b', '#2f6fd0', '#e0a800')):
    o = .9*k
    p = [np.array([50, 1.6-o*.7]), np.array([19.5, 1.6-o*.7]), np.array([17.5, 5.5+o]), np.array([13, 6.5+o]), np.array([-2, 7+o])]
    xs = [50, 21] ; ys = [p[0][1], p[0][1]]
    b = ((1-t)**3)[:, None]*np.array([21, p[0][1]]) + (3*(1-t)**2*t)[:, None]*p[1] + (3*(1-t)*t**2)[:, None]*p[2] + (t**3)[:, None]*p[3]
    ax.plot(xs + list(b[:, 0]) + [-2], ys + list(b[:, 1]) + [p[4][1]], color=c, lw=3.5, solid_capstyle='round')
def tag(xy, to, text, c='#c0392b'):
    ax.annotate(text, xy, to, fontsize=13, fontweight='bold', color=c, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', color=c, lw=2), bbox=dict(boxstyle='round', fc='white', ec=c))
tag((18.5, 4.3), (30, 15), 'WIRES DROP OUT HERE:\nthe 4 mm gap just inside the eye wall,\non the flat (back) side of the axle')
tag((35, 1.2), (44, 10), 'wires lie in the groove\non the flat side of the axle', '#7a4a10')
tag((11, 1), (-2, -8), 'tongue: wedges in the slot\nso the eye cannot turn', '#7a4a10')
tag((-1, 7.6), (-6, 15), 'on to the XIAO pins', '#333')
tag((22, 9), (10, 17.5), 'edge of the back half', B2)
tag((22, -9), (14, -14), 'wall of the eye front', '#0d3a78')
ax.text(41, -4.6, 'AXLE', fontsize=13, fontweight='bold', color='#7a4a10', ha='center')
ax.text(52, -1, 'to the\nframe post', fontsize=11, ha='center', va='center')
ax.set_xlim(-12, 56); ax.set_ylim(-17, 20)
ax.set_title('Camera eye cut through the middle. BACK of the eye is at the top (the way it faces you when the dome lies face-down)', fontsize=14, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/17_wire_exit.png', dpi=80)
