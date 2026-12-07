import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
fig, axs = plt.subplots(1, 2, figsize=(15, 8.5)); fig.patch.set_facecolor('white')
ax = axs[0]
ax.add_patch(FancyBboxPatch((0, 0), 17.8, 21, boxstyle='round,pad=.02,rounding_size=1', fc='#222', ec='k', lw=2))
ax.add_patch(Rectangle((5.4, 19.5), 7, 3, fc='#bbb', ec='k', lw=1.5)); ax.text(8.9, 23.4, 'USB port (top)', ha='center', fontsize=12, fontweight='bold')
ax.add_patch(Rectangle((3.5, 5), 11, 12, fc='#444', ec='#888')); ax.text(8.9, 11, 'camera /\nmic board', color='w', ha='center', va='center', fontsize=11)
for i in range(7):
    ax.add_patch(Circle((.9, 2.2+i*2.54), .5, fc='#d8b45a', ec='k')); ax.add_patch(Circle((16.9, 2.2+i*2.54), .5, fc='#d8b45a', ec='k'))
ax.add_patch(Circle((3.0, 2.0), 1.15, fc='#d8b45a', ec='k', lw=1.5)); ax.add_patch(Circle((3.0, 2.0), .4, fc='#fff', ec='k'))
ax.annotate('tiny gold ring:\nthe antenna clips on HERE', (3.0, 2.0), (-9, -3), fontsize=13, fontweight='bold', color='#c0392b', ha='center',
            arrowprops=dict(arrowstyle='-|>', color='#c0392b', lw=3), bbox=dict(boxstyle='round', fc='white', ec='#c0392b', lw=2))
ax.text(8.9, -5.5, 'Bottom corner, at the end\nfarthest from the USB port', ha='center', fontsize=12, style='italic')
ax.set_xlim(-18, 24); ax.set_ylim(-8, 26); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('1  Find the connector on the XIAO (seen from above)', fontsize=15, fontweight='bold')
ax = axs[1]
ax.add_patch(Rectangle((-2, 0), 30, 2, fc='#222', ec='k')); ax.text(22, 1, 'XIAO board', color='w', ha='center', va='center', fontsize=11)
ax.add_patch(Rectangle((4, 2), 4, 1.2, fc='#d8b45a', ec='k')); ax.text(6, -1.6, 'gold ring', ha='center', fontsize=11)
ax.add_patch(Rectangle((3.6, 6), 4.8, 1.6, fc='#c9a23f', ec='k')); ax.plot([8.4, 16, 22], [6.8, 7.5, 12], color='k', lw=3)
ax.add_patch(Rectangle((20, 11), 9, 4.5, fc='#333', ec='k', angle=20)); ax.text(25, 17.5, 'flat antenna strip', ha='center', fontsize=11)
ax.text(6, 8.4, "antenna's round\nmetal end", ha='center', fontsize=11)
ax.annotate('', (6, 3.4), (6, 5.8), arrowprops=dict(arrowstyle='-|>', color='#e6007e', lw=5)); ax.text(-1.5, 4.6, 'press straight\ndown until\nit clicks', ha='center', va='center', fontsize=12, fontweight='bold', color='#e6007e')
ax.set_xlim(-8, 32); ax.set_ylim(-5, 21); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('2  Press the antenna on (side view)', fontsize=15, fontweight='bold')
fig.tight_layout(); fig.savefig('antenna.png', dpi=90)
