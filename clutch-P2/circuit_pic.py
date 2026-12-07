# Wiring diagram for the CAMERA-EYE version (XIAO inside the eye, 6 wires through the axle).
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
fig, ax = plt.subplots(figsize=(22, 17)); fig.patch.set_facecolor('white'); ax.set_aspect('equal'); ax.axis('off')
RED, BLK, PNK, ORG, BLU, YEL, BRN = '#d62828', '#111111', '#d63fa0', '#f08a24', '#2f6fd0', '#e0b000', '#7a4a21'
def wire(pts, c, lw=4): ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=4)
def dot(x, y, c): ax.add_patch(Circle((x, y), 1.1, fc=c, ec='white', lw=1, zorder=6))
def boxed(x, y, w, h, title, sub='', fc='#f3f1ea', fs=14):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=.6', fc=fc, ec='#444', lw=1.8, zorder=2))
    ax.text(x+w/2, y+h-3.2, title, fontsize=fs, fontweight='bold', ha='center', va='center', zorder=7)
    if sub: ax.text(x+w/2, y+h/2-2.5, sub, fontsize=11, ha='center', va='center', zorder=7)
def pinlab(x, y, t, side):
    ax.text(x+(-1.5 if side == 'L' else 1.5), y, t, fontsize=11, ha='right' if side == 'L' else 'left', va='center', zorder=8, bbox=dict(boxstyle='round,pad=.15', fc='white', ec='#888', lw=.6))

# ---- the eye and the XIAO
ax.add_patch(Circle((163, 65), 52, fc='#e8f3fb', ec='#1f8fd0', lw=4, zorder=0))
ax.text(163, 121.5, 'INSIDE THE EYE', fontsize=17, fontweight='bold', color='#1f6fa8', ha='center', zorder=7)
ax.add_patch(Rectangle((150, 38), 22, 54, fc='#2e7d4f', ec='#143', lw=2, zorder=3))
ax.add_patch(Rectangle((156, 92), 10, 5, fc='#bbb', ec='#555', zorder=3)); ax.text(161, 94.5, 'USB-C', fontsize=9, ha='center', va='center', zorder=7)
ax.text(161, 66, 'XIAO\nSense', fontsize=12, fontweight='bold', color='white', ha='center', va='center', zorder=7)
LP = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']; RP = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']
PY = [85 - 7*i for i in range(7)]
used = {'D2', 'D4', 'D5', '5V', 'GND', '3V3'}
for n, y in zip(LP, PY):
    ax.add_patch(Circle((150, y), 1.3, fc='#f5d76e' if n in used else '#999', ec='#333', zorder=5)); ax.text(152.3, y, n, fontsize=10, color='white', va='center', fontweight='bold' if n in used else 'normal', zorder=7)
for n, y in zip(RP, PY):
    ax.add_patch(Circle((172, y), 1.3, fc='#f5d76e' if n in used else '#999', ec='#333', zorder=5)); ax.text(169.7, y, n, fontsize=10, color='white', va='center', ha='right', fontweight='bold' if n in used else 'normal', zorder=7)
ax.add_patch(Rectangle((192, 40), 13, 13, fc='#222', ec='#000', zorder=3)); ax.add_patch(Circle((198.5, 46.5), 4, fc='#3b4b66', ec='#888', zorder=4))
ax.plot([166, 192], [46.5, 46.5], color='#e08a2c', lw=7, zorder=3.5); ax.text(198.5, 66, 'CAMERA\non its ribbon.\nPlugs into the\ntop board, not\ninto a pin', fontweight='bold', fontsize=10.5, ha='center', va='top', zorder=7)
ax.text(150, 28.5, 'The top board carries the microphone\nand the microSD card: no wires needed.', fontsize=10.5, ha='center', va='top', zorder=7)

# ---- axle band
ax.add_patch(Rectangle((101, 24), 9, 86, fc='#ffe2bf', ec='#c96a10', lw=2, zorder=1))
ax.text(105.5, 114, 'AXLE GROOVE\nall 6 wires pass through here', fontsize=13, fontweight='bold', color='#a0520a', ha='center', va='bottom', zorder=7)

# ---- outside parts
boxed(6, 92, 34, 22, 'GLOWING BUTTON', '(SparkFun Qwiic)')
boxed(6, 40, 34, 24, 'SERVO', '(turns the dome)')
ax.add_patch(Rectangle((14, 8), 86, 20, fc='#fafafa', ec='#999', lw=1.5, ls='--', zorder=0)); ax.text(71, 9, 'BREADBOARD power strips', fontsize=12, fontweight='bold', color='#555', va='bottom')
wire([(18, 22), (97, 22)], RED, 6); wire([(18, 14), (97, 14)], BLK, 6)
ax.text(16.5, 22, '+', fontsize=18, fontweight='bold', color=RED, ha='right', va='center'); ax.text(16.5, 14, '−', fontsize=18, fontweight='bold', color=BLK, ha='right', va='center')
boxed(6, -22, 30, 16, 'POWER BANK', '', fc='#e9e9ef')
boxed(48, -22, 30, 16, 'USB-C BREAKOUT', '', fc='#e9e9ef', fs=12)
ax.plot([37, 47], [-14, -14], color='#888', lw=9, zorder=1); ax.text(42, -9.5, 'USB cable', fontsize=10.5, ha='center')
ax.text(56, -17, '5V', fontsize=11, ha='center', fontweight='bold', color=RED, zorder=7); ax.text(68, -17, 'GND', fontsize=11, ha='center', fontweight='bold', zorder=7)

# ---- wires that stay outside the eye
wire([(56, -5.4), (56, 22)], RED); dot(56, 22, RED)
wire([(68, -5.4), (68, 14)], BLK); dot(68, 14, BLK)
wire([(40.6, 52), (62, 52), (62, 22)], RED); dot(62, 22, RED); pinlab(41, 54.2, 'red: 5 V', 'R')
wire([(40.6, 46), (50, 46), (50, 14)], BRN); dot(50, 14, BLK); pinlab(41, 43.8, 'brown: ground', 'R')
wire([(40.6, 96), (44, 96), (44, 14)], BLK); dot(44, 14, BLK); pinlab(41, 93.4, 'black: ground', 'R')
# ---- the 6 wires through the axle
wire([(94, 22), (94, 99), (179, 99), (179, 85), (172, 85)], RED); dot(94, 22, RED)                    # 1  5V
wire([(97, 14), (97, 104), (184, 104), (184, 78), (172, 78)], BLK); dot(97, 14, BLK)                  # 2  GND
wire([(40.6, 100), (80, 100), (80, 32), (181, 32), (181, 71), (172, 71)], PNK); pinlab(41, 100, '', 'R')   # 3  3.3V
wire([(40.6, 104), (84, 104), (84, 57), (150, 57)], BLU)                                               # 4  SDA
wire([(40.6, 108), (88, 108), (88, 50), (150, 50)], YEL)                                               # 5  SCL
wire([(40.6, 58), (72, 58), (72, 71), (150, 71)], ORG); pinlab(41, 60.2, 'orange: signal', 'R')        # 6  servo signal
for y, t in ((110.3, 'yellow: clock'), (106.2, 'blue: data'), (102, 'red: 3.3 V')): pass
ax.text(42, 109.6, 'yellow', fontsize=10, va='bottom'); ax.text(42, 105.4, 'blue', fontsize=10, va='bottom', color=BLU); ax.text(42, 101.2, 'red (drawn pink here)', fontsize=10, va='bottom', color=PNK)
for n, y, t, c in ((1, 99, '5 V in', RED), (2, 104, 'ground', BLK), (3, 32, '3.3 V out to button', PNK), (4, 57, 'data (SDA)', BLU), (5, 50, 'clock (SCL)', '#a88400'), (6, 71, 'servo signal', '#c96a10')):
    ax.text(105.5, y, str(n), fontsize=12, fontweight='bold', color='white', ha='center', va='center', zorder=9, bbox=dict(boxstyle='circle,pad=.2', fc=c, ec='white'))
    ax.text(112, y+1.3, t, fontsize=11, fontweight='bold', color=c, va='bottom', zorder=9)
# optional capacitor
ax.add_patch(Rectangle((26, 15.5), 5, 5, fc='#cfd8dc', ec='#333', zorder=7)); ax.text(28.5, 9.2, 'optional capacitor\n(100 µF or more,\nstripe side to −)', fontsize=9.5, ha='center', va='top', zorder=7)

# ---- tables
def table(x, y, title, rows, colw):
    ax.text(x, y, title, fontsize=14, fontweight='bold', va='bottom')
    for r, row in enumerate(rows):
        xx = x
        for c, cell in enumerate(row):
            ax.text(xx, y-5.2*(r+1), cell, fontsize=11.5, va='center', fontweight='bold' if r == 0 else 'normal', color='#333' if r == 0 else '#000'); xx += colw[c]
    ax.plot([x, x+sum(colw)], [y-7.8, y-7.8], color='#777', lw=1)
table(6, -34, 'THE 6 WIRES THROUGH THE AXLE', [('#', 'From (outside the eye)', 'To (XIAO pin)', 'Job'),
      ('1', 'breadboard + strip', '5V', 'powers the XIAO'), ('2', 'breadboard − strip', 'GND', 'shared ground'),
      ('3', 'button red wire', '3V3', 'powers the button'), ('4', 'button blue wire', 'D4', 'button data'),
      ('5', 'button yellow wire', 'D5', 'button clock'), ('6', 'servo orange wire', 'D2', 'tells the servo to move')], (6, 44, 26, 40))
table(128, -34, 'WIRES THAT STAY OUTSIDE THE EYE', [('From', 'To'), ('breakout 5V', 'breadboard + strip'), ('breakout GND', 'breadboard − strip'),
      ('servo red wire', '+ strip'), ('servo brown wire', '− strip'), ('button black wire', '− strip'), ('power bank', 'breakout, by USB cable')], (38, 40))
ax.add_patch(FancyBboxPatch((6, -92), 204, 13, boxstyle='round,pad=.8', fc='#fff4e5', ec='#d98200', lw=2))
ax.text(8, -85.5, 'RULES   1) Never have the laptop USB cable in the XIAO while the power bank is connected (no diode fitted).   2) Unused XIAO pins: D0, D1, D3, D6 to D10.\n'
        '              3) Nothing plugs into the XIAO\'s USB-C port in normal use.   4) The antenna, if you find it, clips onto the XIAO; it needs no wire through the axle.', fontsize=11.5, va='center')
ax.set_xlim(0, 218); ax.set_ylim(-96, 128)
ax.set_title('CAMERA-EYE VERSION: complete wiring (XIAO inside the eye, glowing button, no diode)', fontsize=20, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/19_circuit_camera_eye.png', dpi=70)
