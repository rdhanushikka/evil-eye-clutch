# Concept sketches for botanical relief on the clutch front. Sketches only: nothing here changes the print files.
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
W, H, R = 200, 132, 108.8
GOLD, BODY = '#d8b45a', '#1d2a44'
def almond(r=R):
    xm = np.sqrt(r**2-(R-H/2)**2); x = np.linspace(-xm, xm, 200); y = np.sqrt(r**2-x**2)-(R-H/2)
    return np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
def leaf(ax, p, ang, L=11, w=4.2):
    t = np.linspace(0, 1, 20); up = np.c_[t*L, w*np.sin(np.pi*t)**.8]; pts = np.r_[up, (up*[1, -1])[::-1]]
    c, s = np.cos(ang), np.sin(ang); ax.add_patch(Polygon(pts @ np.array([[c, s], [-s, c]]) + p, fc=GOLD, ec='#8a6d1f', lw=.6))
def vine(ax, pts, every=6, L=11, flip=1, lw=2.6):
    pts = np.array(pts); ax.plot(pts[:, 0], pts[:, 1], color=GOLD, lw=lw, solid_capstyle='round')
    for k, i in enumerate(range(every//2, len(pts)-1, every)):
        d = pts[i+1]-pts[i]; a = np.arctan2(d[1], d[0]); leaf(ax, pts[i], a + flip*(1 if k % 2 else -1)*.9, L)
def base(ax, title):
    ax.add_patch(Polygon(almond(), fc=BODY, ec='#0c1322', lw=3))
    ax.add_patch(Circle((0, 0), 28.6, fc='#0c1322', ec='k')); ax.add_patch(Circle((0, 0), 26.4, fc=BODY, ec='#32456d', lw=1.5))
    for r, n in ((7, 8), (14, 12), (20.5, 16)):
        for i in range(n):
            a = 2*np.pi*i/n; ax.add_patch(Circle((r*np.cos(a), r*np.sin(a)), 1.2, fc='#1f8fd0', ec='none'))
    ax.set_xlim(-106, 106); ax.set_ylim(-72, 72); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=15, fontweight='bold')
fig, axs = plt.subplots(2, 2, figsize=(18, 13)); fig.patch.set_facecolor('white')
th = np.linspace(0, 2*np.pi, 80)
# 1 wreath
ax = axs[0, 0]; base(ax, '1  WREATH\na laurel ring of leaves hugging the eye')
for sgn in (1, -1):
    t = np.linspace(-np.pi/2+.25, np.pi/2-.25, 40); vine(ax, np.c_[sgn*38*np.cos(t), 38*np.sin(t)], every=4, L=12, flip=sgn)
# 2 frame vines along the edges (closest to the brooch)
ax = axs[0, 1]; base(ax, '2  FRAMING VINES\nvines follow the top and bottom edges, like the brooch')
x = np.linspace(-80, 80, 60)
for sgn in (1, -1):
    y = sgn*(np.sqrt((R-14)**2-x**2)-(R-H/2)); vine(ax, np.c_[x, y], every=5, L=11, flip=sgn)
# 3 asymmetric climber
ax = axs[1, 0]; base(ax, '3  CLIMBING VINE\none vine grows from a corner and curls round the eye')
t = np.linspace(0, 1, 70); a = np.pi*1.08 + t*np.pi*1.75; r = 84 - 46*t
p = np.c_[r*np.cos(a)*1.0, r*np.sin(a)*.62-4]; p = p[(np.hypot(p[:, 0], p[:, 1]) > 32)]
vine(ax, p, every=4, L=12)
t = np.linspace(0, 1, 20); vine(ax, np.c_[-58+30*t, -22-18*t+10*t**2], every=5, L=9); vine(ax, np.c_[30+34*t, 34-10*t-14*t**2], every=5, L=9)
for q in ((-32, -40), (66, 8), (12, 44)): ax.add_patch(Circle(q, 2.6, fc=GOLD, ec='#8a6d1f'))
# 4 full coverage
ax = axs[1, 1]; base(ax, '4  OVERGROWN\nleaves cover the whole face; the eye peers out')
rng = np.random.default_rng(4); inner = almond(R-9)
from matplotlib.path import Path; path = Path(inner)
for k in range(9):
    a0 = 2*np.pi*k/9+.2; t = np.linspace(0, 1, 30); a = a0 + .7*t*(1 if k % 2 else -1); r = 33 + 70*t
    p = np.c_[r*np.cos(a), r*np.sin(a)*.8]; p = p[path.contains_points(p)]
    if len(p) > 6: vine(ax, p, every=3, L=11, lw=2)
fig.suptitle('Botanical ideas for the clutch front (sketches: dark body, gold raised vines, dome in the middle)', fontsize=18, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig('pictures/8_vine_ideas.png', dpi=85)
