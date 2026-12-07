# Three candidate layouts for the electronics, seen from the FRONT with the shell drawn see-through.
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch

W, H, R = 200, 132, 108.8
def almond(inset=0):
    x = np.linspace(-W/2, W/2, 200)
    y = np.sqrt(R**2 - x**2) - (R - H/2)
    p = np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
    return p * (1 - inset/66) if inset else p

def base(ax, title):
    ax.add_patch(Polygon(almond(), fc='#e8d9b0', ec='#7a6233', lw=3))
    ax.add_patch(Polygon(almond(3), fc='#f7f1e1', ec='#7a6233', lw=1))
    ax.add_patch(Rectangle((-48, -42.5), 96, 85, fc='#dddddd', ec='#444', lw=2.5))           # guard tray
    ax.text(0, 37, 'MODULE inside its guard walls', ha='center', fontsize=10, color='#333', fontweight='bold')
    ax.add_patch(Circle((0, 0), 31, fc='#ffd9d6', ec='#c0392b', lw=2, hatch='//'))
    ax.add_patch(Circle((0, 0), 17, fc='#1f8fd0', ec='k'))
    ax.text(0, -25, 'dome swings here\nKEEP CLEAR', ha='center', va='center', fontsize=9, color='#c0392b', fontweight='bold')
    ax.add_patch(Rectangle((37, -6.5), 28, 23.5, fc='#3b6fd6', ec='k')); ax.text(51, 5, 'servo', color='w', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.add_patch(Rectangle((-84, -23.5), 35, 47, fc='#ffffff', ec='k', lw=1.5))               # mini breadboard
    ax.add_patch(Rectangle((-76, -14), 18, 22, fc='#222', ec='k')); ax.text(-66.5, 15, 'small white\nbreadboard', ha='center', fontsize=8.5)
    ax.text(-67, -3, 'XIAO', color='w', ha='center', va='center', fontsize=9, fontweight='bold')
    ax.plot([-66, -65, -65], [-14, -40, -75], color='#555', lw=4); ax.text(-63, -74, 'USB cable out\nto power bank', fontsize=9, va='top')
    ax.plot([-49, -49, 66, 66, 60], [20, 46, 46, 22, 17], color='#e67e22', lw=2.5)             # servo wire, outside the guard
    ax.text(8, 48.5, 'servo wire runs outside the guard wall', fontsize=8.5, color='#b85c00', ha='center')
    ax.set_xlim(-108, 108); ax.set_ylim(-88, 80); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=15, fontweight='bold')

def button(ax, x, y, label, dx, dy, side=False):
    if side:
        ax.add_patch(Rectangle((x-12.5, y-4), 25, 8, fc='#d6332a', ec='k')); ax.add_patch(Rectangle((x-6, y+4), 12, 7, fc='#27ae60', ec='k'))
    else:
        ax.add_patch(Rectangle((x-12.5, y-12.5), 25, 25, fc='#d6332a', ec='k')); ax.add_patch(Circle((x, y), 6, fc='#27ae60', ec='k'))
    ax.annotate(label, (x, y), (x+dx, y+dy), fontsize=11, fontweight='bold', color='#c0392b', ha='center',
                arrowprops=dict(arrowstyle='-|>', color='#c0392b', lw=2), bbox=dict(boxstyle='round', fc='white', ec='#c0392b'))

fig, axs = plt.subplots(1, 3, figsize=(24, 9)); fig.patch.set_facecolor('white')
base(axs[0], 'LAYOUT A   Button on the FRONT, right of the eye')
button(axs[0], 79, 0, 'button pokes through\na hole in the front', 5, -45)
axs[0].plot([-49, -49, 79, 79], [-20, -46, -46, -12.5], color='#8e44ad', lw=2.5)
base(axs[1], 'LAYOUT B   Button on the TOP EDGE, above the eye')
button(axs[1], 0, 57, 'button pokes out of the top edge,\npressed with your index finger', 68, 3, side=True)
axs[1].plot([-49, -49, -12.5], [22, 55, 55], color='#8e44ad', lw=2.5)
base(axs[2], 'LAYOUT C   Button on the BACK (hidden from the front)')
button(axs[2], 79, 0, 'button pokes through the\nback lid, pressed with a thumb', 0, -45)
axs[2].plot([-49, -49, 79, 79], [-20, -46, -46, -12.5], color='#8e44ad', lw=2.5)
axs[2].text(79, 17, '(on the lid,\nnot the front)', ha='center', fontsize=9)
fig.suptitle('Clutch seen from the FRONT, drawn see-through. Grey box = guard walls that keep every wire away from the dome', fontsize=17, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .94)); fig.savefig('pictures/4_layouts.png', dpi=90)
