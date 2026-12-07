import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
fig, ax = plt.subplots(figsize=(13, 9)); fig.patch.set_facecolor('white')
cols = list('abcde') + list('fghij'); xs = [0, 1, 2, 3, 4, 6.4, 7.4, 8.4, 9.4, 10.4]
ax.add_patch(FancyBboxPatch((-1.2, -9.2), 12.8, 10.4, boxstyle='round,pad=.1', fc='#fafafa', ec='#999', lw=2))
for c, x in zip(cols, xs):
    ax.text(x, 1.0, c, ha='center', fontsize=13, fontweight='bold')
    for r in range(1, 10): ax.add_patch(Circle((x, -r+.5), .16, fc='#555'))
for r in range(1, 10): ax.text(-.9, -r+.5, str(r), ha='center', va='center', fontsize=11); ax.text(11.3, -r+.5, str(r), ha='center', va='center', fontsize=11)
ax.add_patch(FancyBboxPatch((3.6, -6.9), 3.2, 6.8, boxstyle='round,pad=.05', fc='#222', ec='k', alpha=.92)); ax.text(5.2, -3.4, 'XIAO', color='w', ha='center', va='center', fontsize=15, fontweight='bold', rotation=90)
ax.add_patch(Rectangle((4.5, -.25), 1.4, .7, fc='#bbb', ec='k')); ax.text(5.2, .65, 'USB', ha='center', fontsize=10, fontweight='bold')
L = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']; Rr = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']
for i in range(7):
    ax.text(3.45, -i-.5, L[i], ha='right', va='center', fontsize=10, color='#1a5', fontweight='bold'); ax.text(6.95, -i-.5, Rr[i], ha='left', va='center', fontsize=10, color='#1a5', fontweight='bold')
def wire(x, r, col, label, lx, ly):
    ax.add_patch(Circle((x, -r+.5), .3, fc=col, ec='k', lw=2, zorder=5))
    ax.annotate(label, (x, -r+.5), (lx, ly), fontsize=13, fontweight='bold', color='k', ha='center', va='center',
                arrowprops=dict(arrowstyle='-|>', color=col, lw=4), bbox=dict(boxstyle='round', fc='white', ec=col, lw=3))
wire(0, 3, '#e67e22', "servo's ORANGE wire\n(signal)  ->  hole a3", -4.6, -2.5)
wire(10.4, 1, '#d62828', "servo's RED wire\n(5 V power)  ->  hole j1", 15, -.2)
wire(10.4, 2, '#7b4a1e', "servo's BROWN wire\n(ground)  ->  hole j2", 15, -2.6)
ax.text(5.2, -8.4, 'Go by the colour of the wire coming out of the SERVO,\nnot the colour of the jumper wire plugged onto it.', ha='center', fontsize=13, style='italic', color='#c0392b', fontweight='bold')
ax.set_xlim(-8.5, 19); ax.set_ylim(-9.6, 2); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Where the three servo wires go (breadboard seen from above, USB at the top)', fontsize=16, fontweight='bold')
fig.tight_layout(); fig.savefig('servo_wiring.png', dpi=90)
