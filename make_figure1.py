import matplotlib
matplotlib.rcParams['font.family'] = 'IPAGothic'
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib.patches import Polygon
import numpy as np

fig = plt.figure(figsize=(14, 10), dpi=150)
fig.patch.set_facecolor('white')

ax1 = fig.add_axes([0.03, 0.04, 0.44, 0.90])
ax2 = fig.add_axes([0.53, 0.04, 0.44, 0.90])

BONE_FC = '#F2E0A0'; BONE_EC = '#8A6820'
BLAD_FC = '#D0E8F8'; BLAD_EC = '#3A70A8'
PROS_FC = '#E8C4DC'; PROS_EC = '#904070'
CS_FC   = '#D07855'; CS_EC   = '#904030'
CU_FC   = '#8DC0DC'; CU_EC   = '#3A7A9A'
SOFT_FC = '#F5EDE0'
SKIN_FC = '#F5DFC8'; SKIN_EC = '#C09060'
MUSC_FC = '#DEC8C0'; MUSC_EC = '#9A7068'
RED     = '#CC2020'

for ax in [ax1, ax2]:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.set_aspect('equal')
    ax.axis('off')


def catmull_rom(pts, n_per_seg=25):
    pts = np.array(pts, dtype=float)
    p0  = 2*pts[0] - pts[1]
    pn  = 2*pts[-1] - pts[-2]
    ext = np.vstack([p0, pts, pn])
    out = []
    for i in range(1, len(ext)-2):
        P  = ext[i-1:i+3]
        endpoint = (i == len(ext)-3)
        for t in np.linspace(0, 1, n_per_seg, endpoint=endpoint):
            T = np.array([1, t, t**2, t**3])
            M = 0.5*np.array([[0,2,0,0],[-1,0,1,0],
                               [2,-5,4,-1],[-1,3,-3,1]])
            out.append(T @ M @ P)
    return np.array(out)


def arc_interp(key_pts, smooth_pts, key_w):
    def clen(p):
        d = np.diff(p, axis=0)
        return np.r_[0, np.cumsum(np.hypot(d[:,0], d[:,1]))]
    sk = clen(np.array(key_pts)); sk /= sk[-1]
    ss = clen(smooth_pts);        ss /= ss[-1]
    return np.interp(ss, sk, key_w)


def tube_draw(ax, pts, wo, wi=None,
              fc_o=CS_FC, ec_o=CS_EC,
              fc_i=CU_FC, ec_i=CU_EC,
              lw=1.8, zorder=5):
    pts = np.array(pts, dtype=float)
    wo  = np.array(wo,  dtype=float)
    n   = len(pts)
    perps = []
    for i in range(n):
        if   i==0:   tang = pts[1]-pts[0]
        elif i==n-1: tang = pts[-1]-pts[-2]
        else:        tang = pts[i+1]-pts[i-1]
        m = np.hypot(tang[0], tang[1])
        tang = tang/m if m>1e-9 else np.array([1.,0.])
        perps.append(np.array([-tang[1], tang[0]]))
    perps = np.array(perps)
    up = pts+perps*wo[:,None]; lo = pts-perps*wo[:,None]
    ax.fill(list(up[:,0])+list(lo[::-1,0]),
            list(up[:,1])+list(lo[::-1,1]),
            fc=fc_o, ec='none', zorder=zorder)
    ax.plot(up[:,0], up[:,1], c=ec_o, lw=lw, zorder=zorder+1)
    ax.plot(lo[:,0], lo[:,1], c=ec_o, lw=lw, zorder=zorder+1)
    if wi is not None:
        wi = np.array(wi, dtype=float)
        up_i = pts+perps*wi[:,None]; lo_i = pts-perps*wi[:,None]
        ax.fill(list(up_i[:,0])+list(lo_i[::-1,0]),
                list(up_i[:,1])+list(lo_i[::-1,1]),
                fc=fc_i, ec='none', zorder=zorder+2)
        ax.plot(up_i[:,0], up_i[:,1], c=ec_i, lw=lw*0.7, zorder=zorder+3)
        ax.plot(lo_i[:,0], lo_i[:,1], c=ec_i, lw=lw*0.7, zorder=zorder+3)


def draw_panel(ax, injury=False):
    ax.set_facecolor('#F8F5F0')
    ax.add_patch(Polygon([[0,0],[10,0],[10,14],[0,14]],
                          fc=SOFT_FC, ec='none', zorder=0))

    # ── BLADDER  center=(5.5, 11.6)  rx=2.5  ry=1.7 ──────────────
    # leftmost x=3.0  bottommost y=9.9
    bcx, bcy, brx, bry = 5.5, 11.6, 2.5, 1.7
    ax.add_patch(mp.Ellipse((bcx,bcy), brx*2, bry*2,
                              fc=BLAD_FC, ec=BLAD_EC, lw=2.5, zorder=5))
    ax.add_patch(mp.Ellipse((bcx-.1,bcy+.1), brx*1.6, bry*1.55,
                              fc='#EAF4FC', ec='none', zorder=6))

    # ── PROSTATE  center=(6.5,8.8)  left x=5.25 ──────────────────
    # (bladder and prostate nearly touch; no neck polygon)
    pcx, pcy, prx, pry = 6.5, 8.8, 1.25, 1.0
    ax.add_patch(mp.Ellipse((pcx,pcy), prx*2, pry*2,
                              fc=PROS_FC, ec=PROS_EC, lw=2.5, zorder=6))

    # ── PUBIC BONE  (smaller, stays well left of bladder) ─────────
    # Symphysis top at y≈10.8, leftmost x=1.2 → no overlap with
    # bladder (bladder leftmost x=3.0 at y=11.6; bone at x=3.0
    # is only ~y=10.3 which is below bladder bottom there)
    pub_o = np.array([
        [1.2, 10.8],   # symphysis top-left
        [2.6, 10.8],   # symphysis top-right
        [3.0, 10.0],
        [3.3,  9.2],
        [3.6,  8.6],
        [3.8,  8.1],
        [4.0,  7.7],   # posterior tip upper
        [3.8,  7.3],   # posterior tip lower
        [3.3,  7.5],   # inferior surface ← compression zone
        [2.6,  8.0],
        [1.9,  8.6],
        [1.4,  9.2],
        [1.2,  9.9],   # symphysis left lower
    ])
    ax.add_patch(Polygon(pub_o, fc=BONE_FC, ec=BONE_EC, lw=2.8, zorder=8))
    pub_i = np.array([
        [1.5,10.4],[2.3,10.4],[2.7, 9.8],[3.0, 9.1],
        [3.3, 8.5],[3.5, 8.0],[3.7, 7.7],[3.4, 7.5],
        [2.9, 7.7],[2.3, 8.2],[1.7, 8.7],[1.4, 9.3],
        [1.4,10.0]])
    ax.add_patch(Polygon(pub_i, fc='#FFFAE8', ec=BONE_EC,
                          lw=0.8, alpha=0.6, zorder=9))
    for xh in np.linspace(1.4, 2.2, 4):
        ax.plot([xh,xh],[9.6,10.3], c=BONE_EC,lw=0.75,alpha=0.40,zorder=9)
    for frac in np.linspace(0.2, 0.75, 4):
        pa = pub_o[4]+frac*(pub_o[8]-pub_o[4])
        pb = pub_o[12]+frac*(pub_o[6]-pub_o[12])
        ax.plot([pa[0],pb[0]],[pa[1],pb[1]],
                c=BONE_EC, lw=0.70, alpha=0.38, zorder=9)

    # ── PELVIC FLOOR ──────────────────────────────────────────────
    pf = np.array([[2.5,7.28],[7.0,7.28],[7.1,6.82],[2.5,6.82]])
    ax.add_patch(Polygon(pf, fc=MUSC_FC, ec=MUSC_EC,
                          lw=1.2, alpha=0.55, zorder=6))

    # ── FULL URETHRA: bladder → prostate → membranous → bulbar ────
    # Drawn as one continuous Catmull-Rom path.
    # Starts inside the bladder (CU_FC overlapping BLAD_FC
    # shows the bladder outlet connection clearly).
    if injury:
        bul_y  = 6.50 + 0.22
        bul_wo = 0.36
    else:
        bul_y  = 6.50
        bul_wo = 0.70

    # ---- Part 1: bladder-to-pelvic-floor  (lumen only) -----------
    upper_key = [
        [pcx,    bcy+0.5],  # well inside bladder
        [pcx,    bcy],      # bladder center level
        [pcx,    9.90],     # bladder bottom / neck area
        [pcx,    9.50],     # entering prostate
        [pcx,    pcy],      # prostate center
        [pcx,    pcy-pry+0.1],  # lower prostate
        [pcx-0.05, 7.88],   # prostate apex
        [6.25,   7.42],     # membranous urethra
        [5.92,   7.08],     # pelvic floor junction ← CS tube starts
    ]
    upper_w = [0.14,0.14,0.13,0.13,0.13,0.12,0.11,0.11,0.12]

    mem_s  = catmull_rom(upper_key, n_per_seg=20)
    mem_ws = arc_interp(upper_key, mem_s, upper_w)
    # Draw on top of bladder + prostate to show connection
    tube_draw(ax, mem_s, mem_ws, None,
              fc_o=CU_FC, ec_o=CU_EC, lw=1.3, zorder=8)

    # ---- Part 2: CS tube  (membranous/pelvic-floor → bulbar end) -
    key_pts = [
        [5.92, 7.08],          # shared junction with Part 1
        [5.42, 6.82],
        [4.82, 6.65],
        [4.22, bul_y+0.06],
        [3.72, bul_y],         # bulbar PEAK
        [3.20, bul_y-0.04],
        [2.60, 5.80],          # distal bulbar (stop here)
    ]
    key_wo = [
        0.28, 0.44, 0.60,
        bul_wo*0.90, bul_wo, bul_wo*0.88,
        0.35,
    ]
    key_wi = [w*0.38 for w in key_wo]

    smooth = catmull_rom(key_pts, n_per_seg=25)
    wo_s   = arc_interp(key_pts, smooth, key_wo)
    wi_s   = arc_interp(key_pts, smooth, key_wi)

    tube_draw(ax, smooth, wo_s, wi_s,
              fc_o=CS_FC, ec_o=CS_EC,
              fc_i=CU_FC, ec_i=CU_EC,
              lw=1.8, zorder=6)

    # ── PERINEAL SKIN ─────────────────────────────────────────────
    SKIN_Y = 3.0
    ax.add_patch(Polygon([[0,SKIN_Y-.25],[10,SKIN_Y-.25],
                           [10,SKIN_Y+.25],[0,SKIN_Y+.25]],
                          fc=SKIN_FC, ec=SKIN_EC, lw=1.5, zorder=2))

    # ── INJURY: compressed bulbar + dashed ellipse only ───────────
    if injury:
        bul_cx = 3.72
        ax.add_patch(mp.Ellipse((bul_cx, bul_y), 1.55*2.4, bul_wo*3.6,
                                 fc='none', ec=RED, lw=2.6,
                                 ls='--', zorder=12))

    # ── PANEL LABEL ───────────────────────────────────────────────
    lbl = 'B' if injury else 'A'
    ax.text(0.4, 13.5, lbl, fontsize=22, fontweight='bold',
            va='top', ha='left', color='#222222', zorder=20)


draw_panel(ax1, injury=False)
draw_panel(ax2, injury=True)

fig.add_artist(plt.Line2D([0.505,0.505],[0.02,0.98],
                           transform=fig.transFigure,
                           color='#CCCCCC', lw=1.5))

plt.savefig('/home/user/EPA_figure1.png', dpi=150,
            bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure1.pdf', bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure1.svg', bbox_inches='tight', facecolor='white')
print('Done.')
plt.close()
