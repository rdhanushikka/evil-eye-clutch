# Exploded stack of the camera eye, dome lying face-down (front of the eye at the bottom, back at the top).
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge, Polygon
fig, ax = plt.subplots(figsize=(15, 17)); fig.patch.set_facecolor('white'); ax.set_aspect('equal'); ax.axis('off')
BL, B2, DK = '#1f8fd0', '#1a78b0', '#2b2b2e'
def lab(n, y, text, x=40):
    ax.text(x, y, f'{n}', fontsize=17, fontweight='bold', color='white', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#c0392b', ec='none'))
    ax.text(x+5, y, text, fontsize=14, va='center')
# 1 dome (face-down)
ax.add_patch(Wedge((0, 0), 29, 180, 360, width=3, fc=DK)); lab(1, -20, 'DOME, lying face-down on the table')
# 2 eye front, pupil down
y = 22
ax.add_patch(Wedge((0, y+24), 24, 180, 360, width=2, fc=BL, ec='#0d3a78')); ax.add_patch(Rectangle((-4.5, y-.5), 9, 3, fc='white', ec='none'))
lab(2, y+12, 'EYE FRONT, pupil hole facing down.\nSits inside the dome')
# 3 axle from the side
ax.add_patch(Rectangle((-64, y+20), 30, 7, fc='#f08a24', ec='#7a4a10')); ax.add_patch(Rectangle((-34, y+21), 3, 4, fc='#c96a10', ec='#7a4a10'))
ax.annotate('', (-27, y+23.5), (-31, y+23.5), arrowprops=dict(arrowstyle='-|>', lw=3, color='#7a4a10'))
ax.text(-49, y+32, '3', fontsize=17, fontweight='bold', color='white', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#c0392b', ec='none'))
ax.text(-49, y+38, 'AXLE pushed in from the side,\nthrough the ring on the dome,\nwires lying in its groove', fontsize=13, ha='center', va='bottom')
# electronics stack (pins up, lens down)
y = 62
ax.add_patch(Rectangle((-3.5, y), 7, 5, fc='#111')); ax.add_patch(Rectangle((-4.2, y+5), 8.4, 2.5, fc='#333'))
ax.add_patch(Polygon([(4.2, y+6), (9, y+6), (10.5, y+8.5), (9, y+10.5), (4, y+10.5), (4, y+9.6), (8.6, y+9.6), (9.4, y+8.4), (8.5, y+7), (4.2, y+7)], fc='#e08a2c', ec='#a05a10'))
lab(4, y+3.5, 'CAMERA folded over on top of the board,\nlens pointing down into the pupil hole.\nA bit of tape holds it folded')
y = 76
ax.add_patch(Rectangle((-10.5, y), 21, 4, fc='#22323a', ec='#111')); lab(5, y+2, 'TOP BOARD (microphone and SD card).\nAlready clipped onto the XIAO')
y = 84
ax.add_patch(Rectangle((-10.5, y), 21, 1.8, fc='#2e7d4f', ec='#143')); ax.add_patch(Rectangle((-12, y-3), 1.5, 3, fc='#aaa', ec='#555')); ax.text(-13, y-1.5, 'USB', fontsize=10, ha='right', va='center')
lab(6, y+1, 'XIAO, pins pointing up (toward the back)')
y = 88
for x in (-7.6, -5.1, -2.5, 2.5, 5.1, 7.6):
    ax.add_patch(Rectangle((x-.3, y-2), .6, 6, fc='#999', ec='none', alpha=.6)); ax.add_patch(Rectangle((x-1.15, y), 2.3, 12, fc='#c9a227', ec='#6b560f', alpha=.55))
    ax.plot([x, x*1.2-14, -30], [y+12, y+17, y+19], color='#c0392b', lw=1.5, alpha=.7)
lab(7, y+7, '6 JUMPER PLUGS pushed onto the pins:\n5V, GND, 3V3 on one row; D2, D4, D5 on the other.\nTheir wires lead off to the axle groove')
# 8 foam tape, 9 back half with tables down
y = 108
for s in (-1, 1): ax.add_patch(Rectangle((s*9.25-2.75, y), 5.5, 1.2, fc='#f5d76e', ec='#a08a20'))
lab(8, y+.6, 'FOAM TAPE, one small square at each short end\nof the board, on the pin side, between the pin rows')
y = 116
for s in (-1, 1): ax.add_patch(Rectangle((s*9.25-2.75, y), 5.5, 22, fc=B2, ec='#0d3a78'))
ax.add_patch(Rectangle((-17, y+22), 34, 2, fc=B2, ec='#0d3a78'))
ax.add_patch(Polygon([(-17, y+22), (-23.8, y+10), (-21.8, y+10), (-15.5, y+22)], fc=B2, ec='#0d3a78')); ax.add_patch(Polygon([(17, y+22), (23.8, y+10), (21.8, y+10), (15.5, y+22)], fc=B2, ec='#0d3a78'))
lab(9, y+14, 'EYE BACK, flat side up, its two tables pointing\ndown onto the tape. Press until it clicks')
ax.annotate('', (-36, 150), (-36, -28), arrowprops=dict(arrowstyle='<|-|>', lw=2, color='#555'))
ax.text(-38, 146, 'BACK of the eye', fontsize=12, ha='right', color='#555'); ax.text(-38, -26, 'FRONT of the eye', fontsize=12, ha='right', color='#555')
ax.set_xlim(-72, 108); ax.set_ylim(-34, 156)
ax.set_title('Camera eye: how the parts stack, bottom to top (not to scale between layers)', fontsize=17, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/18_camera_eye_stack.png', dpi=62)
