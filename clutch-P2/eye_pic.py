# Picture of the two eye choices as they sit on the printer bed, plus the click joint.
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon, Circle, Rectangle
def M(p):
    m = trimesh.load(p); m.merge_vertices(); return m
def draw(ax, items, cam, up=(0, 0, 1), light=(.3, .4, 1), pad=5):
    cam = np.array(cam, float); cam /= np.linalg.norm(cam)
    right = np.cross(up, cam); right /= np.linalg.norm(right); upv = np.cross(cam, right)
    L = np.array(light, float); L /= np.linalg.norm(L); Lw = L[0]*right + L[1]*upv + L[2]*cam
    P, C, D = [], [], []
    for mesh, colour in items:
        t = mesh.vertices[mesh.faces]; n = mesh.face_normals; k = n @ cam > 0; t, n = t[k], n[k]
        sh = .35 + .65*np.clip(n @ Lw, 0, 1)
        P.append(np.stack([t @ right, t @ upv], -1)); C.append(sh[:, None]*np.array(matplotlib.colors.to_rgb(colour))[None, :]); D.append((t @ cam).mean(1))
    P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D); o = np.argsort(D)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=.2))
    lo, hi = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)
    ax.set_xlim(lo[0]-pad, hi[0]+pad); ax.set_ylim(lo[1]-pad, hi[1]+pad); ax.set_aspect('equal'); ax.axis('off')
    return right, upv
def tag(ax, b, p, text, d, c='#c0392b'):
    x, y = np.array(p, float) @ b[0], np.array(p, float) @ b[1]
    ax.annotate(text, (x, y), (x+d[0], y+d[1]), fontsize=12, fontweight='bold', color=c, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', color=c, lw=1.8), bbox=dict(boxstyle='round', fc='white', ec=c))
BLUE = '#1f8fd0'
fig, axs = plt.subplots(1, 4, figsize=(25, 7), gridspec_kw=dict(width_ratios=[1, 1.25, 1.1, 1.15])); fig.patch.set_facecolor('white')
draw(axs[0], [(M('stl/eye_axle.stl'), BLUE)], (.5, -.8, .7)); axs[0].set_title('EYE 1: plain eye (no camera)\neye_axle.stl, print 1', fontsize=15, fontweight='bold', y=-.12)
b = draw(axs[1], [(M('stl/eye_cam_front.stl'), BLUE)], (.45, -.8, .75))
tag(axs[1], b, (0, 0, 27), 'pupil hole for\nthe camera lens', (34, -2)); tag(axs[1], b, (-40, 0, 6), 'same axle end\nas eye 1', (2, -24))
axs[1].set_title('EYE 2 front: eye_cam_front.stl, print 1', fontsize=15, fontweight='bold', y=-.12)
b = draw(axs[2], [(M('stl/eye_cam_back.stl'), '#1a78b0')], (.5, -.75, .9))
tag(axs[2], b, (0, 9, 24), 'two tables: the XIAO\nsticks here with foam tape', (22, 20)); tag(axs[2], b, (0, -21.5, 15.5), 'click bump\n(one each side)', (-32, -14)); tag(axs[2], b, (22.5, 0, 13.5), 'pry slot', (22, -18))
axs[2].set_title('EYE 2 back: eye_cam_back.stl, print 1', fontsize=15, fontweight='bold', y=-.12)
# joint cross-section, to scale (y outward, z up = toward the front of the eye)
ax = axs[3]; ax.set_aspect('equal'); ax.axis('off')
z = np.linspace(-3, 4, 60); zb = np.linspace(-9, -3, 60)
ro, ri = lambda z, r: np.sqrt(r**2-z**2), None
ax.add_patch(Polygon(np.r_[np.c_[ro(z, 24), z], np.c_[ro(z, 22), z][::-1]], fc=BLUE, ec='#0d3a78'))
ax.add_patch(Polygon(np.r_[np.c_[ro(zb, 24), zb], np.c_[ro(zb, 22), zb][::-1]], fc='#1a78b0', ec='#0d3a78'))
zl = np.linspace(-9, -.3, 60); outer = np.where(zl < -3, ro(zl, 22.05), ro(zl, 21.75)); inner = np.maximum(20.3 - 0*zl, np.where(zl < -5, 20.3 + (-5-zl)*2.7/4.7, 20.3)); inner = np.minimum(inner, outer)
ax.add_patch(Polygon(np.r_[np.c_[outer, zl], np.c_[inner, zl][::-1]], fc='#1a78b0', ec='#0d3a78'))
yc = np.sqrt(21.75**2-1.5**2) - .55
ax.add_patch(Circle((yc, -1.5), 1.35, fc='white', ec='#0d3a78', lw=1)); ax.add_patch(Circle((yc, -1.5), 1.2, fc='#f08a24', ec='#7a4a10'))
for xy, to, t, c in (((yc+.9, -1.5), (27.3, 1.5), 'bump clicks\ninto a dimple', '#c0392b'), ((23, 2.5), (27, 5.2), 'front half', '#0d3a78'), ((23, -7), (27.3, -7.5), 'back half', '#0d3a78'), ((21, -4.5), (17.8, -1), 'lip slides\ninside', '#333')):
    ax.annotate(t, xy, to, fontsize=12, fontweight='bold', color=c, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', color=c, lw=1.8), bbox=dict(boxstyle='round', fc='white', ec=c))
ax.set_xlim(15.5, 30.5); ax.set_ylim(-10, 7); ax.set_title('The click joint, cut open (no glue)', fontsize=15, fontweight='bold', y=-.12)
fig.suptitle('Both eyes, shown the way they sit on the printer bed', fontsize=20, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig('pictures/15_both_eyes.png', dpi=75)
