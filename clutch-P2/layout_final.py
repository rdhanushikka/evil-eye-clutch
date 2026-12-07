# Final electronics layout, seen from the FRONT with the shell drawn see-through.
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
W, H, R = 200, 132, 108.8
def almond(r):
    x = np.linspace(-np.sqrt(r**2-(R-H/2)**2), np.sqrt(r**2-(R-H/2)**2), 200)
    y = np.sqrt(r**2 - x**2) - (R - H/2)
    return np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
def lab(ax, p, text, d, c='#c0392b'):
    ax.annotate(text, p, (p[0]+d[0], p[1]+d[1]), fontsize=12, fontweight='bold', color=c, ha='center', va='center',
                arrowprops=dict(arrowstyle='-|>', color=c, lw=2), bbox=dict(boxstyle='round', fc='white', ec=c))
fig, ax = plt.subplots(figsize=(15, 10)); fig.patch.set_facecolor('white')
ax.add_patch(Polygon(almond(R), fc='#e8d9b0', ec='#7a6233', lw=3)); ax.add_patch(Polygon(almond(R-3), fc='#f7f1e1', ec='#7a6233', lw=1))
ax.add_patch(Rectangle((-50, -42.5), 98, 85, fc='#dddddd', ec='#333', lw=4))
ax.add_patch(Circle((0, 0), 31, fc='#ffd9d6', ec='#c0392b', lw=2, hatch='//')); ax.add_patch(Circle((0, 0), 17, fc='#1f8fd0', ec='k'))
ax.text(0, -25, 'dome swings here', ha='center', fontsize=10, color='#c0392b', fontweight='bold')
ax.add_patch(Rectangle((37, -6.5), 28.5, 23.5, fc='#3b6fd6', ec='k')); ax.text(51, 5, 'servo', color='w', ha='center', va='center', fontsize=11, fontweight='bold')
ax.add_patch(Rectangle((-58.5, -35), 8.5, 47, fc='#7ed6a5', ec='k', lw=1.5))          # breadboard on edge
ax.add_patch(Rectangle((-71, -22), 12.5, 21, fc='#222', ec='k'))                       # XIAO + camera
ax.plot([-65, -65], [-22, -78], color='#555', lw=5)
a = np.radians(42.9); t = np.array([np.cos(a), np.sin(a)]); n = np.array([-np.sin(a), np.cos(a)]); P = np.array([-72, 34.7])
b = lambda u, v: P + u*t + v*n
ax.add_patch(Polygon([b(-12.7, -8.6), b(12.7, -8.6), b(12.7, -7), b(-12.7, -7)], fc='#d6332a', ec='k'))
ax.add_patch(Polygon([b(-5.5, -7), b(5.5, -7), b(5.5, 5), b(-5.5, 5)], fc='#27ae60', ec='k'))
ax.plot([-59, -66, -64], [10, 20, 27], color='#8e44ad', lw=3)                          # button wire
ax.plot([-59, -56, -52, 60, 66, 62], [8, 20, 47, 47, 30, 17], color='#e67e22', lw=3)   # servo wire
lab(ax, (-54, -30), 'SMALL WHITE BREADBOARD\nstanding on its edge, stuck to the\noutside of the module wall', (-40, -40))
lab(ax, (-66, -10), 'XIAO plugged into it,\nfacing the left tip', (-50, 5))
lab(ax, (-65, -72), 'USB cable to\npower bank', (38, -6))
lab(ax, tuple(b(0, 5)), 'record button', (-20, 22))
lab(ax, (20, 47), 'servo wire goes around the outside', (10, 22), '#b85c00')
lab(ax, (30, -42.5), 'module guard wall', (35, -25), '#333')
ax.set_xlim(-135, 115); ax.set_ylim(-92, 85); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Where everything goes: clutch seen from the FRONT, drawn see-through', fontsize=17, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/6_layout_final.png', dpi=95)
