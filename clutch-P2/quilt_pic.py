# Front-view preview of the black quilted shell with gold studs, drawn from the real groove and stud positions.
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
W, H, R = 200, 132, 108.8
q = json.load(open('quilt.json'))
def almond(r=R):
    xm = np.sqrt(r**2-(R-H/2)**2); x = np.linspace(-xm, xm, 300); y = np.sqrt(r**2-x**2)-(R-H/2)
    return np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
def panel(ax, open_, title):
    ax.add_patch(Polygon(almond(), fc='#222224', ec='#000', lw=3))
    t = np.linspace(-170, 170, 3000)
    for k in range(-15, 16):
        for sg in (1, -1):
            x = k*q['pitch'] + t*np.sqrt(.5); y = sg*t*np.sqrt(.5)
            ok = (np.hypot(x, np.abs(y)+R-H/2) < R-4) & (np.hypot(x, y) > q['bezel'])
            xs, ys = np.where(ok, x, np.nan), np.where(ok, y, np.nan)
            ax.plot(xs, ys, color='#050505', lw=3); ax.plot(xs+.25, ys+.25, color='#4a4a50', lw=.9)
    for x, y in q['studs']:
        ax.add_patch(Circle((x, y), 2.0, fc='#d8b45a', ec='#7d6320', lw=.8, zorder=3)); ax.add_patch(Circle((x-.6, y+.6), .6, fc='#fff3c4', ec='none', zorder=4))
    ax.add_patch(Circle((0, 0), 28.6, fc='#000', ec='#000', zorder=5))
    if open_:
        ax.add_patch(Circle((0, 0), 26.4, fc='#0b0b0c', ec='#222', zorder=5)); ax.add_patch(Circle((0, 0), 17, fc='#1f6fd0', ec='#0d3a78', lw=1.5, zorder=5))
        ax.add_patch(Circle((-5, 6), 4, fc='#6fb0f5', ec='none', alpha=.6, zorder=6))
    else:
        ax.add_patch(Circle((0, 0), 26.4, fc='#1c1c1e', ec='#333', lw=1.5, zorder=5)); ax.add_patch(Circle((-7, 8), 9, fc='#2c2c30', ec='none', alpha=.7, zorder=6))
        for r, n, s in ((0, 1, 0), (8.7, 8, 0), (15.6, 12, 15), (21.4, 16, 11.25)):
            for i in range(n):
                a = np.radians(s + 360*i/n); ax.add_patch(Circle((r*np.cos(a), r*np.sin(a)), 1.5, fc='#1f6fd0', ec='#000', lw=.5, zorder=6))
    ax.set_xlim(-106, 106); ax.set_ylim(-72, 72); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=17, fontweight='bold')
fig, axs = plt.subplots(1, 2, figsize=(22, 8.5)); fig.patch.set_facecolor('#e9e6e1')
panel(axs[0], False, 'CLOSED: black dome over the eye'); panel(axs[1], True, 'OPEN: blue eye revealed')
fig.suptitle(f'Black quilted clutch with {len(q["studs"])} gold studs (front view, drawn from the real print file)', fontsize=19, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .94)); fig.savefig('pictures/10_quilted_black_gold.png', dpi=85)
