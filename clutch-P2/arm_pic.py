import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch
fig, axs = plt.subplots(1, 3, figsize=(21, 8)); fig.patch.set_facecolor('white')
def lab(ax, p, t, d, c='#c0392b'):
    ax.annotate(t, p, (p[0]+d[0], p[1]+d[1]), fontsize=12, fontweight='bold', color=c, ha='center', va='center',
                arrowprops=dict(arrowstyle='-|>', color=c, lw=2), bbox=dict(boxstyle='round', fc='white', ec=c))
# 1: the arm, trimmed
ax = axs[0]
ax.add_patch(Polygon([(-16, -2), (-3.5, -3), (3.5, -3), (16, -2), (16, 2), (3.5, 3), (-3.5, 3), (-16, 2)], fc='#f4f4f4', ec='k', lw=2))
ax.add_patch(Circle((0, 0), 3.6, fc='#f4f4f4', ec='k', lw=2)); ax.add_patch(Circle((0, 0), 1.2, fc='#999', ec='k'))
for x in (-7.5, 7.5): ax.plot([x, x], [-6, 6], color='#c0392b', lw=3, ls='--')
ax.text(-11.7, 0, 'cut\noff', ha='center', va='center', color='#c0392b', fontweight='bold'); ax.text(11.7, 0, 'cut\noff', ha='center', va='center', color='#c0392b', fontweight='bold')
ax.annotate('', (-7.5, -9), (7.5, -9), arrowprops=dict(arrowstyle='<->', lw=2)); ax.text(0, -11, 'keep 15 mm', ha='center', fontsize=13, fontweight='bold')
ax.set_xlim(-20, 20); ax.set_ylim(-16, 14); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('1  Snip the two-sided white arm short', fontsize=16, fontweight='bold')
# 2: end of the dome hub
ax = axs[1]
ax.add_patch(Circle((0, 0), 6.5, fc='#2b2b2e', ec='k', lw=2)); ax.add_patch(Rectangle((-4, -6.5), 8, 6.5, fc='#2b2b2e', ec='k', lw=2)); ax.add_patch(Circle((0, 0), 6.4, fc='#2b2b2e', ec='none'))
ax.add_patch(Rectangle((-3.1, -6.6), 6.2, 13.2, fc='#fff', ec='#c0392b', lw=2)); ax.add_patch(Circle((0, 0), 3.9, fc='#fff', ec='#c0392b', lw=2)); ax.add_patch(Rectangle((-3.0, -6.5), 6.0, 13, fc='#fff', ec='none'))
lab(ax, (0, 5), 'slot for the\narm\'s blade', (11, 5)); lab(ax, (3.2, -1), 'round pocket for\nthe arm\'s centre', (12, -6))
ax.text(0, -10.5, 'the slot is open at both ends,\nso the arm can drop in from above', ha='center', fontsize=12, style='italic')
ax.set_xlim(-20, 20); ax.set_ylim(-16, 14); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('2  End of the dome\'s hub (the side facing the motor)', fontsize=16, fontweight='bold')
# 3: side view joined
ax = axs[2]
ax.add_patch(Polygon([(-20, -12), (-9, -12), (-9, -6.5), (0, -6.5), (0, 6.5), (-9, 6.5), (-9, 12), (-20, 12)], fc='#2b2b2e', ec='k', lw=2)); ax.text(-14.5, 0, 'DOME', color='w', ha='center', va='center', fontsize=13, fontweight='bold', rotation=90)
ax.text(-5.5, 9, 'hub', color='k', ha='center', fontsize=12, fontweight='bold')
ax.add_patch(Rectangle((-2.7, -7.5), 1.9, 15, fc='#f4f4f4', ec='k', lw=2))                      # arm blade in slot
ax.add_patch(Rectangle((-0.8, -3.3), 3.6, 6.6, fc='#f4f4f4', ec='k', lw=2))                     # arm socket
ax.add_patch(Rectangle((0.3, -2.4), 4.2, 4.8, fc='#bbb', ec='k', lw=1.5))                       # shaft
ax.add_patch(FancyBboxPatch((4.5, -6.1), 22, 12.2, boxstyle='round,pad=.02,rounding_size=.8', fc='#3b6fd6', ec='k', lw=2)); ax.text(15.5, 0, 'SERVO', color='w', ha='center', va='center', fontsize=14, fontweight='bold')
lab(ax, (-1.7, 7), 'white arm sits\nin the slot', (-3, 9)); lab(ax, (2.4, -2.4), 'arm\'s socket pushed\nonto the ridged shaft', (4, -10))
ax.annotate('', (-12, -14.5), (-4, -14.5), arrowprops=dict(arrowstyle='<->', lw=2, connectionstyle='arc3,rad=.5')); ax.text(8, -15.3, 'servo turns the arm, the arm turns the dome', ha='center', fontsize=12, fontweight='bold')
ax.set_xlim(-24, 30); ax.set_ylim(-18, 20); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('3  Joined together (side view)', fontsize=16, fontweight='bold')
fig.tight_layout(); fig.savefig('pictures/12_arm_to_dome.png', dpi=85)
