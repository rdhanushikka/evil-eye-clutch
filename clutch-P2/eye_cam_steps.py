# Assembly picture for the camera eye with the separate axle.
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def M(p):
    m = trimesh.load(p); m.merge_vertices(); return m
def draw(ax, items, cam, up=(0, 0, -1), light=(.3, .6, .8), pad=6):
    cam = np.array(cam, float); cam /= np.linalg.norm(cam)
    right = np.cross(up, cam); right /= np.linalg.norm(right); upv = np.cross(cam, right)
    L = np.array(light, float); L /= np.linalg.norm(L); Lw = L[0]*right + L[1]*upv + L[2]*cam
    P, C, D = [], [], []
    for mesh, colour, off in items:
        t = (mesh.vertices + np.array(off, float))[mesh.faces]; n = mesh.face_normals; k = n @ cam > 0; t, n = t[k], n[k]
        sh = .35 + .65*np.clip(n @ Lw, 0, 1)
        P.append(np.stack([t @ right, t @ upv], -1)); C.append(sh[:, None]*np.array(matplotlib.colors.to_rgb(colour))[None, :]); D.append((t @ cam).mean(1))
    P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D); o = np.argsort(D)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=.2))
    lo, hi = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)
    ax.set_xlim(lo[0]-pad, hi[0]+pad); ax.set_ylim(lo[1]-pad, hi[1]+pad); ax.set_aspect('equal'); ax.axis('off')
    return right, upv
def tag(ax, b, p, text, d, c='#c0392b'):
    x, y = np.array(p, float) @ b[0], np.array(p, float) @ b[1]
    ax.annotate(text, (x, y), (x+d[0], y+d[1]), fontsize=13, fontweight='bold', color=c, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', color=c, lw=2), bbox=dict(boxstyle='round', fc='white', ec=c))
S = 'study_eye_cam/'
dome, front, axle, back = M('pose/dome.stl'), M(S+'pose_front.stl'), M(S+'pose_axle.stl'), M(S+'pose_back.stl')
brd = [(M(S+n+'.stl'), c) for n, c in (('boards', '#2e7d4f'), ('camera', '#333333'), ('lens', '#111111'), ('spacers', '#111111'), ('plugs', '#c9a227'))]
DK, BL, B2, OR = '#2b2b2e', '#1f8fd0', '#1a78b0', '#f08a24'
REAR = (-.35, -.75, -.8); z0 = (0, 0, 0)
fig, axs = plt.subplots(1, 4, figsize=(27, 8.5)); fig.patch.set_facecolor('white')
b = draw(axs[0], [(dome, DK, z0), (front, BL, (0, 0, -55))], REAR)
tag(axs[0], b, (0, 0, -70), 'eye front goes in first,\npupil hole facing down\ninto the dome', (35, 30))
b = draw(axs[1], [(dome, DK, z0), (front, BL, z0), (axle, OR, (-34, 0, 0))], REAR)
tag(axs[1], b, (-62, 0, -12), 'push the axle in from OUTSIDE,\nthrough the ring on the dome,\nflat side facing up', (10, 38)); tag(axs[1], b, (-16, 0, -15), 'it stops inside\nthis channel', (40, -30))
b = draw(axs[2], [(dome, DK, z0), (front, BL, z0), (axle, OR, z0)] + [(m, c, (0, 0, -42)) for m, c in brd] + [(back, B2, (0, 0, -70))], REAR)
tag(axs[2], b, (0, 0, -32), 'XIAO taped to the back half,\ncamera folded on top of it', (48, 20)); tag(axs[2], b, (-30, 0, -16), '6 wires leave in the\ngroove under the axle', (-42, 22))
b = draw(axs[3], [(dome, DK, z0), (front, BL, z0), (axle, OR, z0), (back, B2, z0)], REAR)
tag(axs[3], b, (0, 0, -29), 'back half clicks on.\nThen the whole thing drops into\nthe frame like the plain eye', (30, 40))
for ax, t in zip(axs, ('STEP 1', 'STEP 2', 'STEP 3', 'STEP 4')): ax.set_title(t, fontsize=18, fontweight='bold')
fig.suptitle('Camera eye, new assembly order (dome lying face-down, seen from the back). Axle is now a separate piece, shown orange', fontsize=19, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig('pictures/16_camera_eye_steps.png', dpi=70)
