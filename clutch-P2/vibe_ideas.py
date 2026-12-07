# Non-botanical concept sketches for the clutch front. Sketches only: nothing here changes the print files.
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, PathPatch
from matplotlib.path import Path
W, H, R = 200, 132, 108.8
def almond(r=R):
    xm = np.sqrt(r**2-(R-H/2)**2); x = np.linspace(-xm, xm, 200); y = np.sqrt(r**2-x**2)-(R-H/2)
    return np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
def base(ax, title, body, clip=True):
    shape = Polygon(almond(), fc=body, ec='#111', lw=3); ax.add_patch(shape)
    ax.set_xlim(-106, 106); ax.set_ylim(-80, 80); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=14, fontweight='bold')
    return shape
def dome(ax, body, ring='#111'):
    ax.add_patch(Circle((0, 0), 28.6, fc=ring, ec='k', zorder=5)); ax.add_patch(Circle((0, 0), 26.4, fc=body, ec='#0005', lw=1.5, zorder=6))
    for r, n in ((7, 8), (14, 12), (20.5, 16)):
        for i in range(n):
            a = 2*np.pi*i/n; ax.add_patch(Circle((r*np.cos(a), r*np.sin(a)), 1.2, fc='#1f8fd0', ec='none', zorder=7))
fig, axs = plt.subplots(2, 3, figsize=(24, 13)); fig.patch.set_facecolor('white')
G = '#d8b45a'
# 1 sunburst
ax = axs[0, 0]; b = '#14213d'; s = base(ax, '1  SUNBURST (Art Deco)\nfine gold rays fanning out from the eye', b)
for i in range(48):
    a = 2*np.pi*i/48; L = 130 if i % 2 == 0 else 60
    l, = ax.plot([31*np.cos(a), L*np.cos(a)], [31*np.sin(a), L*np.sin(a)], color=G, lw=2.2 if i % 2 == 0 else 1.2); l.set_clip_path(s)
dome(ax, b)
# 2 celestial
ax = axs[0, 1]; b = '#1b1035'; s = base(ax, '2  CELESTIAL\nstars, moon phases and a constellation', b)
rng = np.random.default_rng(7); inner = Path(almond(R-8))
def star(p, r, n=4):
    a = np.linspace(0, 2*np.pi, 2*n+1)[:-1] + np.pi/2; rr = np.where(np.arange(2*n) % 2 == 0, r, r*.32)
    ax.add_patch(Polygon(np.c_[p[0]+rr*np.cos(a), p[1]+rr*np.sin(a)], fc=G, ec='none'))
pts = rng.uniform([-95, -60], [95, 60], (400, 2)); pts = pts[inner.contains_points(pts) & (np.hypot(pts[:, 0], pts[:, 1]) > 38)][:34]
for i, p in enumerate(pts): star(p, 5.5 if i % 6 == 0 else 2.2)
for k, x in enumerate((-36, -18, 0, 18, 36)):
    ax.add_patch(Circle((x, 46-abs(x)*.22), 5.2, fc=G, ec='none'))
    if k != 2: ax.add_patch(Circle((x+(2-k)*2.6, 46-abs(x)*.22), 5.2, fc=b, ec='none'))
c = np.array([(-78, -6), (-62, -20), (-48, -12), (-40, -34), (-20, -44)]); ax.plot(c[:, 0], c[:, 1], color=G, lw=1)
dome(ax, b)
# 3 ripples
ax = axs[0, 2]; b = '#ece7dc'; s = base(ax, '3  RIPPLES\ncontour lines spreading from the eye, minimal and modern', b)
for r in np.arange(34, 130, 6.5):
    c = Circle((0, 0), r, fc='none', ec='#222', lw=1.6); ax.add_patch(c); c.set_clip_path(s)
dome(ax, '#222', '#222')
# 4 lashes
ax = axs[1, 0]; b = '#f3d9dc'; s = base(ax, '4  LASHES (surreal / pop)\nbold graphic eyelashes; the whole clutch becomes an eye', b)
x = np.linspace(-88, 88, 23)
for xi in x:
    yi = np.sqrt(R**2-xi**2)-(R-H/2); n = np.array([xi, yi+R-H/2]); n /= np.linalg.norm(n); L = 15-abs(xi)*.06
    ax.add_patch(Polygon([(xi-2.2, yi-1), (xi+2.2, yi-1), (xi+n[0]*L+xi*.05, yi+n[1]*L)], fc='#111', ec='none', clip_on=False))
c = Circle((0, 0), 46, fc='#fff', ec='#111', lw=2.5); ax.add_patch(c); c.set_clip_path(s)
dome(ax, '#111', '#111')
# 5 quilted + studs
ax = axs[1, 1]; b = '#0f0f10'; s = base(ax, '5  QUILTED + STUDS (luxe / punk)\ndiamond quilting with a gold stud at each crossing', b)
for k in np.arange(-260, 260, 20):
    for sg in (1, -1):
        l, = ax.plot([k-150, k+150], [-150*sg, 150*sg], color='#3a3a3d', lw=2); l.set_clip_path(s)
inner = Path(almond(R-6))
for i in np.arange(-100, 101, 10):
    for j in np.arange(-70, 71, 10):
        if (i+j) % 20 == 0 and inner.contains_point((i, j)) and np.hypot(i, j) > 34: ax.add_patch(Circle((i, j), 1.7, fc=G, ec='none'))
dome(ax, b, '#3a3a3d')
# 6 peacock scales
ax = axs[1, 2]; b = '#0e5c63'; s = base(ax, '6  SCALES / PEACOCK\noverlapping scales, each with a small eye-spot', b)
for row, y in enumerate(np.arange(72, -80, -11)):
    for xx in np.arange(-110, 111, 18) + (9 if row % 2 else 0):
        c = Circle((xx, y), 10.5, fc='#127c85' if row % 2 else '#0e6b73', ec=G, lw=1.2); ax.add_patch(c); c.set_clip_path(s)
        d = Circle((xx, y-5), 2, fc='#1f8fd0', ec='none'); ax.add_patch(d); d.set_clip_path(s)
dome(ax, b)
fig.suptitle('Six non-botanical directions for the clutch front (rough sketches; colours are only suggestions)', fontsize=19, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig('pictures/9_vibe_ideas.png', dpi=75)
