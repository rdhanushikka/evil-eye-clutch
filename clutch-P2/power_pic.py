import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(15, 8.5)); fig.patch.set_facecolor('white')
def blk(x, y, w, h, t, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=.02,rounding_size=.15', fc=c, ec='k', lw=2)); ax.text(x+w/2, y+h/2, t, ha='center', va='center', fontsize=13, fontweight='bold')
blk(0, 3, 2.6, 2, 'BATTERY\n3.7 V', '#f6d55c'); blk(3.6, 3.6, 1.5, .8, 'plug +\nsocket', '#ddd'); blk(6, 3.6, 1.6, .8, 'ON/OFF\nswitch', '#ddd')
blk(9.5, 5.2, 3.2, 1.8, 'XIAO board\n(BAT+ / BAT- pads\nunderneath)', '#9ad1a5'); blk(9.5, 1, 3.2, 1.8, '5 V BOOST\nboard', '#f4a261'); blk(14.2, 1, 2.4, 1.8, 'SERVO', '#7fa8f0')
R, K, O = '#d62828', '#111', '#e67e22'
ax.plot([2.6, 3.6], [4.3, 4.3], R, lw=4); ax.plot([5.1, 6], [4.3, 4.3], R, lw=4); ax.plot([7.6, 8.5, 8.5, 9.5], [4.3, 4.3, 6.4, 6.4], R, lw=4); ax.plot([8.5, 8.5, 9.5], [4.3, 2.2, 2.2], R, lw=4)
ax.plot([2.6, 3.6], [3.7, 3.7], K, lw=4); ax.plot([5.1, 8.1, 8.1, 9.5], [3.7, 3.7, 5.7, 5.7], K, lw=4); ax.plot([8.1, 8.1, 9.5], [3.7, 1.5, 1.5], K, lw=4)
ax.plot([12.7, 14.2], [2.2, 2.2], R, lw=4); ax.plot([12.7, 14.2], [1.5, 1.5], K, lw=4); ax.plot([12.7, 15.4, 15.4], [6.1, 6.1, 2.8], O, lw=4)
ax.text(13.45, 2.4, '5 V', ha='center', fontsize=12, color=R, fontweight='bold'); ax.text(14.1, 6.3, 'signal wire (orange)', ha='center', fontsize=12, color=O, fontweight='bold')
ax.text(8.6, 7.4, 'red = plus, black = minus (ground). All the black wires join together.', fontsize=12)
ax.text(11.1, 7.3, '', fontsize=1)
ax.text(11.1, 4.2, 'The XIAO runs itself from the battery\nand recharges it when USB is plugged in.', ha='center', fontsize=11.5, style='italic')
ax.text(11.1, .3, 'The boost board lifts 3.7 V to the 5 V the servo needs.', ha='center', fontsize=11.5, style='italic')
ax.set_xlim(-.5, 17); ax.set_ylim(0, 8); ax.axis('off'); ax.set_title('Battery plan: one battery feeds two things', fontsize=18, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/11_battery_wiring.png', dpi=90)
