import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
fig, ax = plt.subplots(figsize=(11, 10)); fig.patch.set_facecolor('white')
ax.add_patch(Rectangle((-22, -19), 44, 3, fc='#b8964f', ec='k')); ax.text(0, -17.5, 'FRONT wall of the clutch', ha='center', va='center', fontsize=11, fontweight='bold')
ax.add_patch(Rectangle((-22, 19), 44, 2.5, fc='#8f7440', ec='k')); ax.text(0, 20.2, 'LID (back)', ha='center', va='center', fontsize=11, fontweight='bold', color='w')
for s in (-1, 1):
    ax.add_patch(Rectangle((s*14.2-2.2, -16), 4.4, 30, fc='#e8d9b0', ec='k', lw=2))
ax.text(-14.2, 0, 'RAIL', rotation=90, ha='center', va='center', fontsize=12, fontweight='bold'); ax.text(14.2, 0, 'RAIL', rotation=90, ha='center', va='center', fontsize=12, fontweight='bold')
ax.add_patch(Rectangle((-12.7, -11.7), 25.4, 25.4, fc='#d6332a', ec='k', lw=2))
ax.add_patch(Rectangle((-6, -5), 12, 12, fc='#eee', ec='k')); ax.add_patch(Circle((0, 1), 4.5, fc='#27ae60', ec='k'))
ax.add_patch(Rectangle((-3, 9.2), 6, 4.5, fc='#222', ec='k')); ax.add_patch(Rectangle((-3, -11.7), 6, 4.5, fc='#222', ec='k'))
ax.plot([-1.5, -1.5, -8, -20], [13.7, 17, 17.5, 17.5], color='#8e44ad', lw=4); ax.plot([1.5, 1.5, -8, -20], [13.7, 16.2, 16.6, 16.6], color='#f1c40f', lw=4)
def lab(p, t, d):
    ax.annotate(t, p, (p[0]+d[0], p[1]+d[1]), fontsize=12, fontweight='bold', color='#c0392b', ha='center', va='center',
                arrowprops=dict(arrowstyle='-|>', color='#c0392b', lw=2), bbox=dict(boxstyle='round', fc='white', ec='#c0392b'))
lab((0, 11.5), 'plug facing the BACK:\ncable goes in here', (22, 9))
lab((0, -9.5), 'plug facing the FRONT:\nleft empty', (24, -6))
lab((-12, -3), 'rails grip only the\ntwo PLAIN edges', (-17, -9))
ax.annotate('', (0, 14.5), (0, 27), arrowprops=dict(arrowstyle='-|>', color='k', lw=4)); ax.text(2, 25, 'slide in from the back', fontsize=13, fontweight='bold')
ax.set_xlim(-36, 40); ax.set_ylim(-24, 30); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Button board in its rails, looking at it from the top edge of the clutch\n(the green button points at you)', fontsize=15, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/7_button_rails.png', dpi=95)
