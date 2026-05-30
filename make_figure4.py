import matplotlib
matplotlib.rcParams['font.family'] = 'IPAGothic'
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib.patches import Polygon, FancyBboxPatch
import numpy as np

fig = plt.figure(figsize=(22, 15), dpi=150)
fig.patch.set_facecolor('white')

ax1 = fig.add_axes([0.01, 0.06, 0.30, 0.88])
ax2 = fig.add_axes([0.345, 0.06, 0.30, 0.88])
ax3 = fig.add_axes([0.675, 0.06, 0.295, 0.88])

for ax in [ax1, ax2, ax3]:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 17)
    ax.set_aspect('equal')
    ax.axis('off')

# ── Grayscale palette ──────────────────────────────────────────
CF  = '#DDDDDD'; CFE = '#888888'   # fat pad
CS  = '#A8A8A8'; CSE = '#484848'   # corpus spongiosum
CU  = '#F2F2F2'; CUE = '#7A7A7A'   # urethra lumen
SC  = '#666666'; SCE = '#333333'   # scar
BLK = '#111111'                    # suture / needle / cut line

CW = 1.40;  UW = 0.68


def fat_pad(ax, ctop=6.2, h=4.5, cx=5, w=8.8):
    pts = np.array([[cx-w/2, ctop], [cx+w/2, ctop],
                    [cx+w*0.30, ctop-h], [cx, ctop-h-0.4],
                    [cx-w*0.30, ctop-h]])
    ax.add_patch(Polygon(pts, fc=CF, ec=CFE, lw=2.5, zorder=1))
    rng = np.random.RandomState(7)
    for _ in range(35):
        tx = cx + rng.uniform(-3.2, 3.2)
        ty = ctop - rng.uniform(0.6, h-0.3)
        ax.add_patch(mp.Arc((tx, ty), 0.42, 0.35,
                            angle=rng.uniform(0, 180),
                            theta1=0, theta2=220,
                            color=CFE, lw=0.9, zorder=2))


def tube(ax, cx, y0, y1, z=3, fc=None, ec=None):
    fc = fc or CS; ec = ec or CSE
    ax.add_patch(mp.Rectangle((cx-CW, y0), CW*2, y1-y0,
                                fc=fc, ec=ec, lw=2, zorder=z))
    ax.add_patch(mp.Rectangle((cx-UW, y0), UW*2, y1-y0,
                                fc=CU, ec=CUE, lw=1.8, zorder=z+1))


def cap(ax, cx, cy, z=5, fc=None, ec=None):
    fc = fc or CS; ec = ec or CSE
    ax.add_patch(mp.Ellipse((cx, cy), CW*2, 0.65,
                              fc=fc, ec=ec, lw=2, zorder=z))
    ax.add_patch(mp.Ellipse((cx, cy), UW*2, 0.38,
                              fc=CU, ec=CUE, lw=1.5, zorder=z+1))


def scar_texture(ax, cx, y0, y1):
    rng = np.random.RandomState(13)
    for _ in range(20):
        tx = cx + rng.uniform(-CW+0.1, CW-0.1)
        ty = y0 + rng.uniform(0.05, y1-y0-0.05)
        ax.add_patch(mp.Arc((tx, ty), 0.35, 0.28,
                            angle=rng.uniform(0, 180),
                            theta1=0, theta2=200,
                            color=SCE, lw=1.0, zorder=5))


# ============================================================
# PANEL A  ― Nelaton sling (dorsal) + no SCAR_BOT bar
# ============================================================
ax = ax1
fat_pad(ax)

SCAR_BOT = 7.0
SCAR_TOP = 9.2
CUT_Y    = 6.5
MOB_DIST = SCAR_TOP + 3.0

# ── Dissection spaces ────────────────────────────────────────
for y0, y1 in [(4.4, CUT_Y + 0.05), (SCAR_TOP - 0.05, MOB_DIST)]:
    ax.add_patch(mp.Rectangle((5-CW-0.45, y0), (CW+0.45)*2, y1-y0,
                               fc='#F5F2EE', ec='none', zorder=2))
    for side in [-1, +1]:
        ax.plot([5+side*(CW+0.45), 5+side*(CW+0.45)], [y0, y1],
                c='#AAAAAA', lw=1.2, ls=(0,(4,3)), zorder=3)

# ── Bottom circle ─────────────────────────────────────────────
ax.add_patch(mp.Circle((5, 4.4), 1.55, fc=CS, ec=CSE, lw=2.5, zorder=4))
ax.add_patch(mp.Circle((5, 4.4), 0.72, fc=CU, ec=CUE, lw=2,   zorder=5))

# ── PROXIMAL TUBE without top edge (eliminates bar at SCAR_BOT)
# Draw fill + side borders only; top border intentionally omitted
for fc_c, ec_c, hw, z in [(CS, CSE, CW, 3), (CU, CUE, UW, 4)]:
    ax.add_patch(mp.Rectangle((5-hw, 4.4), hw*2, SCAR_BOT-4.4,
                               fc=fc_c, ec='none', zorder=z))
    for sign in [-1, +1]:
        ax.plot([5+sign*hw, 5+sign*hw], [4.4, SCAR_BOT],
                c=ec_c, lw=2, zorder=z, solid_capstyle='butt')

# ── SCAR BLOCK without bottom edge ───────────────────────────
ax.add_patch(mp.Rectangle((5-CW, SCAR_BOT), CW*2, SCAR_TOP-SCAR_BOT,
                           fc=SC, ec='none', zorder=3))
scar_texture(ax, 5, SCAR_BOT, SCAR_TOP)
# Sides + top only (no bottom = no bar at SCAR_BOT)
for sign in [-1, +1]:
    ax.plot([5+sign*CW, 5+sign*CW], [SCAR_BOT, SCAR_TOP],
            c=SCE, lw=2, zorder=3, solid_capstyle='butt')
ax.plot([5-CW, 5+CW], [SCAR_TOP, SCAR_TOP], c=SCE, lw=2, zorder=3)
# Cap at SCAR_TOP only
ax.add_patch(mp.Ellipse((5, SCAR_TOP), CW*2, 0.55,
                          fc=SC, ec=SCE, lw=2, zorder=4))

# ── DISTAL TUBE ───────────────────────────────────────────────
tube(ax, 5, SCAR_TOP, 15.2)

# ── NELATON CATHETER SLING (passes DORSAL to urethra) ─────────
# Representation: two free arms on each side + dashed dorsal arch
# The loop wraps around the outside of the tube at SLING_Y
SLING_Y  = 5.7            # level where sling grips the urethra
gap      = 0.42           # lateral gap beyond tube edge
arm_xL   = 5 - (CW+gap)  # = 3.18
arm_xR   = 5 + (CW+gap)  # = 6.82
NEC = '#404040'
NLW = 3.2

# Vertical free arms hanging down from sling level
for arm_x in [arm_xL, arm_xR]:
    ax.plot([arm_x, arm_x], [3.2, SLING_Y],
            c=NEC, lw=NLW, solid_capstyle='round', zorder=8)
    ax.plot(arm_x, 3.2, 'o', c=NEC, ms=8, zorder=9)  # end tip

# Short horizontal segments connecting arms to tube wall
ax.plot([arm_xL, 5-CW], [SLING_Y, SLING_Y], c=NEC, lw=NLW, zorder=8)
ax.plot([5+CW,  arm_xR], [SLING_Y, SLING_Y], c=NEC, lw=NLW, zorder=8)

# Dorsal arch behind tube: dashed line (lower zorder = behind tube)
ax.plot([5-CW, 5+CW], [SLING_Y, SLING_Y],
        c=NEC, lw=NLW, ls='--', dashes=(5,3), zorder=2, alpha=0.65)

# ── Cut line ──────────────────────────────────────────────────
ax.plot([5-CW-0.55, 5+CW+0.55], [CUT_Y, CUT_Y],
        c=BLK, lw=5.5, solid_capstyle='round', zorder=10)

# ============================================================
# PANEL B  ─  5 & 7 o'clock only (正中糸削除)
# ============================================================
ax = ax2
fat_pad(ax)
ax.add_patch(mp.Circle((5, 4.4), 1.55, fc=CS, ec=CSE, lw=2.5, zorder=2))
ax.add_patch(mp.Circle((5, 4.4), 0.72, fc=CU, ec=CUE, lw=2,   zorder=3))

PB = 6.8;  DT = 8.1
tube(ax, 5, 4.4, PB); cap(ax, 5, PB)
tube(ax, 5, DT, 15.2); cap(ax, 5, DT)

GAP_Y  = (PB + DT) / 2   # 7.45
TAIL   = 2.0
BITE_H = CW - UW + 0.25  # 0.97
NR     = 0.19             # needle arc radius


def draw_needle(ax, xk, yk, ux, uy, col, lw=2.3):
    """C-arc needle at (xk,yk) oriented outward along (ux,uy)."""
    nc_x = xk + ux * NR
    nc_y = yk + uy * NR
    a = np.degrees(np.arctan2(uy, ux))
    ax.add_patch(mp.Arc((nc_x, nc_y), NR*2, NR*2,
                        angle=0, theta1=a+90, theta2=a+270,
                        color=col, lw=lw+0.4, zorder=11,
                        capstyle='round'))
    # pointed tip at theta2 end (a-90)
    t2r = np.radians(a - 90)
    tx = nc_x + NR * np.cos(t2r)
    ty = nc_y + NR * np.sin(t2r)
    ts = 0.075
    px, py = -uy, ux
    pts_t = np.array([[tx + px*ts,    ty + py*ts],
                      [tx - px*ts,    ty - py*ts],
                      [tx + ux*ts*1.8, ty + uy*ts*1.8]])
    ax.add_patch(Polygon(pts_t, fc=col, ec=col, zorder=12, linewidth=0))


def needle_tail(kd, ux, uy):
    """Return the tail (thread-attachment) point of the needle.
    Tail = theta1 end of the arc = nc + NR*(-uy, ux)."""
    return kd + NR * np.array([ux - uy, uy + ux])


def suture_arc(ax, x_wall, y_d, y_p, col=BLK, lw=2.1):
    if   x_wall < 5 - 0.05: dx_in = +1.0
    elif x_wall > 5 + 0.05: dx_in = -1.0
    else:                    dx_in =  0.0

    def rddir(xw, yw):
        dx, dy = xw - 5, yw - GAP_Y
        m = max(np.hypot(dx, dy), 0.01)
        return dx/m, dy/m

    ux_d, uy_d = rddir(x_wall, y_d)
    ux_p, uy_p = rddir(x_wall, y_p)

    kd = np.array([x_wall + ux_d*TAIL, y_d + uy_d*TAIL])
    wd = np.array([x_wall, y_d])
    kp = np.array([x_wall + ux_p*TAIL, y_p + uy_p*TAIL])
    wp = np.array([x_wall, y_p])

    if abs(dx_in) > 0.01:
        id_  = np.array([x_wall + dx_in * BITE_H, y_d])
        ip_  = np.array([x_wall + dx_in * BITE_H, y_p])
        md_d = np.array([x_wall + dx_in * (CW - UW), y_d])
        md_p = np.array([x_wall + dx_in * (CW - UW), y_p])
    else:
        id_  = np.array([x_wall - ux_d * BITE_H, y_d - uy_d * BITE_H])
        ip_  = np.array([x_wall - ux_p * BITE_H, y_p - uy_p * BITE_H])
        md_d = wd - np.array([ux_d, uy_d]) * (CW - UW)
        md_p = wp - np.array([ux_p, uy_p]) * (CW - UW)

    def qbez(P0, Pc, P2, n=60):
        t = np.linspace(0, 1, n)
        return ((1-t)**2*P0[0]+2*(1-t)*t*Pc[0]+t**2*P2[0],
                (1-t)**2*P0[1]+2*(1-t)*t*Pc[1]+t**2*P2[1])

    if abs(dx_in) > 0.01:
        out_d = out_p = np.array([-dx_in, 0.0])
    else:
        out_d = np.array([-1.1, 0.0])
        out_p = np.array([+1.1, 0.0])

    def bow(P0, P2, ov):
        return (P0 + P2) / 2 + np.array(ov)

    # Needle drawn first
    draw_needle(ax, kd[0], kd[1], ux_d, uy_d, col, lw)

    # External arc: from needle TAIL to wall (thread attaches at tail, not mid-arc)
    td = needle_tail(kd, ux_d, uy_d)
    cpe_d = (td + wd) / 2 + out_d * 1.20
    bx, by = qbez(td, cpe_d, wd)
    ax.plot(bx, by, c=col, lw=lw, solid_capstyle='round', zorder=9)

    # Bite distal: CS layer then mucosa
    if abs(dx_in) > 0.01:
        by_off = np.array([0.0, (-0.13 if y_d > GAP_Y else 0.13)])
    else:
        by_off = out_d * 0.18
    bx, by = qbez(wd,  bow(wd,  md_d, by_off*0.6), md_d)
    ax.plot(bx, by, c=col, lw=lw*0.78, ls='--', dashes=(5,3),
            zorder=8, alpha=0.80)
    bx, by = qbez(md_d, bow(md_d, id_, by_off*0.4), id_)
    ax.plot(bx, by, c=col, lw=lw*0.95, ls='--', dashes=(3,2),
            zorder=8, alpha=0.95)
    ax.plot(md_d[0], md_d[1], 'o', ms=4,
            mfc='white', mec=col, mew=1.2, zorder=11)

    # Gap crossing
    cp_gap = (id_ + ip_) / 2 + out_d * 0.20
    bx, by = qbez(id_, cp_gap, ip_)
    ax.plot(bx, by, c=col, lw=lw*0.65, ls=(0,(3,2)),
            zorder=8, alpha=0.85)

    # Bite proximal: mucosa then CS
    if abs(dx_in) > 0.01:
        by_off = np.array([0.0, (0.13 if y_p < GAP_Y else -0.13)])
    else:
        by_off = out_p * 0.18
    bx, by = qbez(ip_,  bow(ip_,  md_p, by_off*0.4), md_p)
    ax.plot(bx, by, c=col, lw=lw*0.95, ls='--', dashes=(3,2),
            zorder=8, alpha=0.95)
    bx, by = qbez(md_p, bow(md_p, wp, by_off*0.6), wp)
    ax.plot(bx, by, c=col, lw=lw*0.78, ls='--', dashes=(5,3),
            zorder=8, alpha=0.80)
    ax.plot(md_p[0], md_p[1], 'o', ms=4,
            mfc='white', mec=col, mew=1.2, zorder=11)

    # External arc: proximal (wp → kp), knot dot at kp
    cpe_p = (wp + kp) / 2 + out_p * 1.20
    bx, by = qbez(wp, cpe_p, kp)
    ax.plot(bx, by, c=col, lw=lw, solid_capstyle='round', zorder=9)
    ax.add_patch(mp.Circle((kp[0], kp[1]), 0.07,
                             fc=col, ec=col, zorder=10))


# 5 o'clock and 7 o'clock only (正中6時の糸は削除)
suture_arc(ax, 5+CW, DT, PB, BLK)   # 5 o'clock
suture_arc(ax, 5-CW, DT, PB, BLK)   # 7 o'clock

# ============================================================
# PANEL C  ─  cross-section (grayscale)
# ============================================================
ax = ax3

ICX, ICY = 5, 9.2
R_CS  = 3.0
R_MUC = 1.9
R_LUM = 1.3

ax.add_patch(mp.Circle((ICX,ICY), R_CS,  fc=CS,       ec=CSE,       lw=3,   zorder=2))
ax.add_patch(mp.Circle((ICX,ICY), R_MUC, fc='#D8D8D8', ec='#888888', lw=1.8, zorder=3))
ax.add_patch(mp.Circle((ICX,ICY), R_LUM, fc=CU,       ec=CUE,       lw=2.5, zorder=4))

suture_map = {
    '12': (90,  True),
    '11': (115, True),
    '1':  (65,  True),
    '3':  (20,  False),
    '9':  (160, False),
    '5':  (315, False),
    '7':  (225, False),
    '6':  (270, False),
}

R_KNOT  = R_CS + 0.42
R_INNER = R_MUC - 0.05

for label, (deg, is_dorsal) in suture_map.items():
    rad = np.deg2rad(deg)
    col = '#000000' if is_dorsal else '#505050'
    ms  = 9 if is_dorsal else 7
    lw  = 2.5 if is_dorsal else 2.0
    xk = ICX + R_KNOT  * np.cos(rad)
    yk = ICY + R_KNOT  * np.sin(rad)
    xi = ICX + R_INNER * np.cos(rad)
    yi = ICY + R_INNER * np.sin(rad)
    ax.plot([xk, xi], [yk, yi], c=col, lw=lw, zorder=6)
    ax.plot(xk, yk, 'o', c=col, ms=ms, zorder=7)
    ax.plot(xi, yi, 's', c=col, ms=4, mfc='none', mew=1.5, zorder=7)

# Pitch brace for 11-12-1 tight cluster
brace_r = R_KNOT + 1.05
angs = np.linspace(np.deg2rad(65), np.deg2rad(115), 40)
ax.plot(ICX + brace_r*np.cos(angs), ICY + brace_r*np.sin(angs),
        c='#000000', lw=2.2, ls='--', zorder=7)
for end_deg in [65, 115]:
    er = np.deg2rad(end_deg)
    ax.plot([ICX+(brace_r-0.22)*np.cos(er), ICX+(brace_r+0.22)*np.cos(er)],
            [ICY+(brace_r-0.22)*np.sin(er), ICY+(brace_r+0.22)*np.sin(er)],
            c='#000000', lw=2, zorder=7)

# Dividers
for xf in [0.335, 0.665]:
    fig.add_artist(plt.Line2D([xf, xf], [0.04, 0.96],
                               transform=fig.transFigure,
                               color='#CCCCCC', lw=1.5))

plt.savefig('/home/user/EPA_figure4.png', dpi=150,
            bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure4.pdf', bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure4.svg', bbox_inches='tight', facecolor='white')
print('Done.')
plt.close()
