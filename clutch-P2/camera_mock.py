# MOCK picture of camera option A: lens hidden in place of one gold stud on the front face. Not from the print file yet.
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, FancyBboxPatch
W, H, R = 200, 132, 108.8
q = json.load(open('quilt.json'))
CAM = (-70.0, -10.0)
def almond(r=R):
    xm = np.sqrt(r**2-(R-H/2)**2); x = np.linspace(-xm, xm, 300); y = np.sqrt(r**2-x**2)-(R-H/2)
    return np.r_[np.c_[x, y], np.c_[x[::-1], -y[::-1]]]
def lens(ax, x, y, z=7):
    ax.add_patch(Circle((x, y), 5.2, fc='#d8b45a', ec='#7d6320', lw=1.2, zorder=z))
    ax.add_patch(Circle((x, y), 4.0, fc='#050506', ec='#000', lw=1, zorder=z))
    ax.add_patch(Circle((x, y), 2.4, fc='#16233a', ec='#2b3d5e', lw=1, zorder=z))
    ax.add_patch(Circle((x-1, y+1), .8, fc='#9fc4ff', ec='none', alpha=.8, zorder=z+1))
def front(ax):
    ax.add_patch(Polygon(almond(), fc='#222224', ec='#000', lw=3))
    t = np.linspace(-170, 170, 3000)
    for k in range(-15, 16):
        for sg in (1, -1):
            x = k*q['pitch'] + t*np.sqrt(.5); y = sg*t*np.sqrt(.5)
            ok = (np.hypot(x, np.abs(y)+R-H/2) < R-4) & (np.hypot(x, y) > q['bezel'])
            xs, ys = np.where(ok, x, np.nan), np.where(ok, y, np.nan)
            ax.plot(xs, ys, color='#050505', lw=3); ax.plot(xs+.25, ys+.25, color='#4a4a50', lw=.9)
    for x, y in q['studs']:
        if (x, y) == CAM: continue
        ax.add_patch(Circle((x, y), 2.0, fc='#d8b45a', ec='#7d6320', lw=.8, zorder=3)); ax.add_patch(Circle((x-.6, y+.6), .6, fc='#fff3c4', ec='none', zorder=4))
    lens(ax, *CAM)
    ax.add_patch(Circle((0, 0), 28.6, fc='#000', ec='#000', zorder=5))
    ax.add_patch(Circle((0, 0), 26.4, fc='#0b0b0c', ec='#222', zorder=5)); ax.add_patch(Circle((0, 0), 17, fc='#1f6fd0', ec='#0d3a78', lw=1.5, zorder=5))
    ax.add_patch(Circle((-5, 6), 4, fc='#6fb0f5', ec='none', alpha=.6, zorder=6))
    ax.add_patch(Rectangle((-78, 62), 12, 5, fc='#d6332a', ec='#7a1510', zorder=1))
    ax.set_aspect('equal'); ax.axis('off')
def tag(ax, xy, to, text, c='#c0392b'):
    ax.annotate(text, xy, to, fontsize=13, fontweight='bold', color=c, ha='center', va='center', zorder=20,
                arrowprops=dict(arrowstyle='-|>', color=c, lw=2), bbox=dict(boxstyle='round', fc='white', ec=c))
fig = plt.figure(figsize=(22, 9)); fig.patch.set_facecolor('#e9e6e1')
ax = fig.add_axes([.01, .05, .5, .82]); front(ax); ax.set_xlim(-108, 106); ax.set_ylim(-78, 82)
tag(ax, (CAM[0]-3, CAM[1]-5), (-88, -58), 'camera lens sits where\none gold stud would be')
tag(ax, (-72, 66), (-30, 74), 'record button (top edge)')
ax.set_title('Front of the clutch, eye open', fontsize=17, fontweight='bold')
ax = fig.add_axes([.52, .47, .22, .40]); front(ax); ax.set_xlim(CAM[0]-24, CAM[0]+24); ax.set_ylim(CAM[1]-21, CAM[1]+21)
ax.set_title('Close-up: gold ring, dark glass', fontsize=15, fontweight='bold')
# side cutaway (schematic)
ax = fig.add_axes([.52, .04, .22, .38]); ax.set_aspect('equal'); ax.axis('off')
ax.add_patch(Rectangle((0, -22), 3, 18, fc='#222224')); ax.add_patch(Rectangle((0, 4), 3, 18, fc='#222224'))
ax.add_patch(Rectangle((-.8, -5.2), .8, 1.2, fc='#d8b45a')); ax.add_patch(Rectangle((-.8, 4), .8, 1.2, fc='#d8b45a'))
ax.add_patch(Rectangle((3, -4), 5, 8, fc='#111', ec='#555'))           # camera
ax.add_patch(Rectangle((8, -11), 4, 21, fc='#2a2a2a', ec='#777'))       # sense board
ax.add_patch(Rectangle((12, -11), 3.5, 21, fc='#3a3a3a', ec='#777'))    # xiao
ax.add_patch(Rectangle((17.5, -19), 9.5, 36, fc='#f4f4f0', ec='#999'))  # breadboard
for y in (-8, 7): ax.add_patch(Rectangle((15.5, y), 2.5, 1, fc='#c9a227'))
ax.add_patch(Polygon([(-1, 0), (-22, 9), (-22, -9)], fc='#6fb0f5', alpha=.35, ec='none'))
ax.text(-21, 12, 'what it sees', fontsize=11, color='#1f5fa8', fontweight='bold')
for (x, y, s) in ((1.5, 24, 'front\nwall'), (5.5, -8, 'camera'), (11.5, 13, 'XIAO +\ntop board'), (22, 19.5, 'breadboard\nlying flat')):
    ax.text(x, y, s, fontsize=10.5, ha='center', va='bottom' if y > 0 else 'top', fontweight='bold')
ax.set_xlim(-24, 30); ax.set_ylim(-26, 30); ax.set_title('Side cut-through (sketch)', fontsize=15, fontweight='bold')
# what you get
ax = fig.add_axes([.76, .06, .23, .8]); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 20)
ax.add_patch(FancyBboxPatch((.3, .5), 9.4, 19, boxstyle='round,pad=.2', fc='white', ec='#888'))
ax.text(5, 18.6, 'What a journal entry becomes', fontsize=15, fontweight='bold', ha='center')
steps = ['1  Press the button', '2  Dome flips open,\n    eye shows', '3  Camera takes ONE photo\n    of what is in front of you', '4  Voice records', '5  Press again: stops,\n    dome closes']
for i, s in enumerate(steps):
    ax.text(1, 16.6-2.5*i, s, fontsize=13, va='top', color='#c0392b' if i == 2 else '#222', fontweight='bold' if i == 2 else 'normal')
ax.add_patch(Rectangle((1, 1.2), 3.6, 2.6, fc='#cfe3f7', ec='#555')); ax.text(2.8, 2.5, 'photo', ha='center', va='center', fontsize=11)
ax.text(5.1, 2.5, '+  voice clip\nsaved together', fontsize=12, va='center')
fig.suptitle('MOCK-UP of camera option A: lens on the front face, disguised as a stud', fontsize=20, fontweight='bold')
fig.savefig('pictures/13_camera_option_A_mock.png', dpi=85)
