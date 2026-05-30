import matplotlib
matplotlib.rcParams['font.family'] = 'IPAGothic'
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib.patches import Polygon
import numpy as np

# Same grayscale palette as Figure 4
CS  = '#A8A8A8'; CSE = '#484848'
CU  = '#F2F2F2'; CUE = '#7A7A7A'
BLK = '#111111'

CW = 1.40; UW = 0.68
CX = 5.0

fig = plt.figure(figsize=(12, 10), dpi=150)
fig.patch.set_facecolor('white')
ax1 = fig.add_axes([0.02, 0.06, 0.45, 0.86])
ax2 = fig.add_axes([0.53, 0.06, 0.45, 0.86])

for ax in [ax1, ax2]:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_facecolor('white')

GAP_TOP = 7.5   # distal cut face y
GAP_BOT = 6.5   # proximal cut face y
DIST_TOP = 13.0
PROX_BOT = 1.0


def draw_anatomy(ax):
    for (ybot, ytop) in [(GAP_TOP, DIST_TOP), (PROX_BOT, GAP_BOT)]:
        is_dist = (ybot == GAP_TOP)
        cut_y = ybot if is_dist else ytop
        far_y = ytop if is_dist else ybot

        # CS fill (no border on cut face)
        ax.add_patch(mp.Rectangle((CX - CW, ybot), CW * 2, ytop - ybot,
                                   fc=CS, ec='none', zorder=2))
        # CS side borders
        for s in [-1, +1]:
            ax.plot([CX + s*CW]*2, [ybot, ytop], c=CSE, lw=2.2, zorder=2,
                    solid_capstyle='butt')
        # CS cut face (only the CS strip, not over lumen)
        for xs, xe in [(CX - CW, CX - UW), (CX + UW, CX + CW)]:
            ax.plot([xs, xe], [cut_y, cut_y], c=CSE, lw=2.2, zorder=2)

        # Lumen fill
        ax.add_patch(mp.Rectangle((CX - UW, ybot), UW * 2, ytop - ybot,
                                   fc=CU, ec='none', zorder=3))
        for s in [-1, +1]:
            ax.plot([CX + s*UW]*2, [ybot, ytop], c=CUE, lw=1.5, zorder=3,
                    solid_capstyle='butt')
        # Lumen cut face
        ax.plot([CX - UW, CX + UW], [cut_y, cut_y], c=CUE, lw=1.5, zorder=4)

        # Far-end cap
        ax.add_patch(mp.Ellipse((CX, far_y), CW * 2, 0.65,
                                 fc=CS, ec=CSE, lw=2.2, zorder=3))
        ax.add_patch(mp.Ellipse((CX, far_y), UW * 2, 0.38,
                                 fc=CU, ec=CUE, lw=1.5, zorder=4))


def qbez(P0, Pc, P2, n=50):
    t = np.linspace(0, 1, n)
    return ((1-t)**2*P0[0] + 2*(1-t)*t*Pc[0] + t**2*P2[0],
            (1-t)**2*P0[1] + 2*(1-t)*t*Pc[1] + t**2*P2[1])


def draw_suture(ax, side, y_d_out, y_d_in, y_p_in, y_p_out):
    """
    Draw one full suture.
    side: +1 = right wall, -1 = left wall
    y_d_out / y_d_in: outer/inner surface y of distal bite
    y_p_in  / y_p_out: inner/outer surface y of proximal bite
    Perpendicular: y_d_out==y_d_in and y_p_in==y_p_out
    Oblique:       y values differ (diagonal needle path)
    """
    x_out = CX + side * CW   # outer CS surface
    x_in  = CX + side * UW   # inner CS/mucosa surface

    pd_out = np.array([x_out, y_d_out])
    pd_in  = np.array([x_in,  y_d_in])
    pp_in  = np.array([x_in,  y_p_in])
    pp_out = np.array([x_out, y_p_out])

    # --- needle track through distal wall (solid line inside tissue)
    ax.plot([pd_out[0], pd_in[0]], [pd_out[1], pd_in[1]],
            c=BLK, lw=2.5, zorder=8, solid_capstyle='round')
    ax.plot(pd_out[0], pd_out[1], 'o', c=BLK, ms=5.5, zorder=10)
    ax.plot(pd_in[0],  pd_in[1],  's', c='white', ms=5,
            markeredgecolor=BLK, markeredgewidth=1.5, zorder=10)

    # --- lumen thread (dashed)
    gap_mid = np.array([x_in, (GAP_TOP + GAP_BOT) / 2])
    bx, by = qbez(pd_in, gap_mid, pp_in)
    ax.plot(bx, by, c=BLK, lw=1.5, ls='--', dashes=(4, 3),
            zorder=6, alpha=0.75)

    # --- needle track through proximal wall
    ax.plot([pp_in[0], pp_out[0]], [pp_in[1], pp_out[1]],
            c=BLK, lw=2.5, zorder=8, solid_capstyle='round')
    ax.plot(pp_in[0],  pp_in[1],  's', c='white', ms=5,
            markeredgecolor=BLK, markeredgewidth=1.5, zorder=10)
    ax.plot(pp_out[0], pp_out[1], 'o', c=BLK, ms=5.5, zorder=10)

    # --- external thread arc (outside the tube)
    ctrl = np.array([x_out + side * 1.4, (y_d_out + y_p_out) / 2])
    bx, by = qbez(pd_out, ctrl, pp_out)
    ax.plot(bx, by, c=BLK, lw=2.8, zorder=7, solid_capstyle='round')

    # knot dot at bezier mid-point (t≈0.5)
    kx = 0.25*pd_out[0] + 0.50*ctrl[0] + 0.25*pp_out[0]
    ky = 0.25*pd_out[1] + 0.50*ctrl[1] + 0.25*pp_out[1]
    ax.plot(kx, ky, 'o', c=BLK, ms=9, zorder=11)


def angle_marker(ax, side, y_bite, cut_y, oblique=False):
    """Draw angle arc at the cut face to indicate suture angle."""
    x_out = CX + side * CW
    x_in  = CX + side * UW
    # The suture line goes from (x_out, y_bite_out) to (x_in, y_bite_in)
    # The cut face is horizontal at cut_y
    # We draw an arc between the cut face tangent and the suture direction
    r = 0.45
    # Angle of suture bite relative to horizontal
    if oblique:
        # bite angle ~45 deg (diagonal)
        arc_start = 0; arc_end = 45 if side > 0 else 135
        lbl_ang = 22 if side > 0 else 158
    else:
        # bite angle 90 deg
        arc_start = 0; arc_end = 90
        # draw small right-angle box instead of arc
        box_size = 0.30
        # right-angle box at intersection of suture and cut face
        xa = x_out - side * 0 if oblique else x_out
        ya = cut_y
        corners = [(xa, ya),
                   (xa, ya + box_size),
                   (xa - side * box_size, ya + box_size),
                   (xa - side * box_size, ya)]
        ax.add_patch(Polygon(corners, fc='none', ec='#555555',
                              lw=1.4, zorder=12))
        return
    # Arc
    angs = np.linspace(np.radians(arc_start),
                        np.radians(arc_end), 30)
    ax.plot(x_out + r * np.cos(angs),
            cut_y  + r * np.sin(angs),
            c='#555555', lw=1.4, zorder=12)


# ══════════════════════════════════════════════════════════════
# PANEL A  —  斜め掛け  (oblique, incorrect)
# ══════════════════════════════════════════════════════════════
ax = ax1
draw_anatomy(ax)

# Right side sutures (oblique): outer entry far from cut, inner exit near cut
OBLD = 1.1   # outer entry distance from cut face (large = far)
OBLN = 0.20  # inner exit distance from cut face (small = near)

for offset in [0.0, -0.55]:  # two sutures, slightly offset for clarity
    draw_suture(ax, side=+1,
                y_d_out = GAP_TOP + OBLD + offset,
                y_d_in  = GAP_TOP + OBLN + offset * 0.2,
                y_p_in  = GAP_BOT - OBLN - offset * 0.2,
                y_p_out = GAP_BOT - OBLD - offset)

# Left side sutures (mirror)
for offset in [0.0, -0.55]:
    draw_suture(ax, side=-1,
                y_d_out = GAP_TOP + OBLD + offset,
                y_d_in  = GAP_TOP + OBLN + offset * 0.2,
                y_p_in  = GAP_BOT - OBLN - offset * 0.2,
                y_p_out = GAP_BOT - OBLD - offset)

# Angle indicator on right wall at cut face (acute angle)
# Draw the angle arc between cut-face horizontal and the suture line
x_out_R = CX + CW
cut_y_d = GAP_TOP

# Compute suture direction unit vector (distal right, suture 1 = offset 0)
dy_bite = -(OBLD - OBLN)  # inner is closer to cut = downward slant (negative dy)
dx_bite = -(CW - UW)      # going inward = -x for right side
ang_bite = np.degrees(np.arctan2(dy_bite, dx_bite))  # negative angle
r_arc = 0.55
# Arc from 0° (horizontal = cut face tangent direction from outer wall) to angle of bite
ang_start = 90   # pointing upward along cut face
ang_end   = 90 + abs(ang_bite)
if ang_end > 180: ang_end = 180
angs = np.linspace(np.radians(ang_start), np.radians(ang_end), 30)
ax.plot(x_out_R + r_arc * np.cos(angs),
        cut_y_d  + r_arc * np.sin(angs),
        c='#444444', lw=1.6, zorder=12)
# Tick marks at arc ends
for ang in [ang_start, ang_end]:
    ar = np.radians(ang)
    ax.plot([x_out_R + (r_arc-0.14)*np.cos(ar),
             x_out_R + (r_arc+0.14)*np.cos(ar)],
            [cut_y_d + (r_arc-0.14)*np.sin(ar),
             cut_y_d + (r_arc+0.14)*np.sin(ar)],
            c='#444444', lw=1.4, zorder=12)

ax.text(0.5, 13.5, 'A', fontsize=22, fontweight='bold',
        va='top', ha='left', color='#222222', zorder=20)
ax.text(5.0, 0.3, '斜め掛け', fontsize=15, ha='center', va='bottom',
        color='#222222', zorder=20)


# ══════════════════════════════════════════════════════════════
# PANEL B  —  垂直  (perpendicular, correct)
# ══════════════════════════════════════════════════════════════
ax = ax2
draw_anatomy(ax)

PERP_D = 0.65   # bite distance from cut face (same for both outer and inner)

for offset in [0.0, -0.55]:
    draw_suture(ax, side=+1,
                y_d_out = GAP_TOP + PERP_D + offset,
                y_d_in  = GAP_TOP + PERP_D + offset,  # same y = perpendicular
                y_p_in  = GAP_BOT - PERP_D - offset,
                y_p_out = GAP_BOT - PERP_D - offset)

for offset in [0.0, -0.55]:
    draw_suture(ax, side=-1,
                y_d_out = GAP_TOP + PERP_D + offset,
                y_d_in  = GAP_TOP + PERP_D + offset,
                y_p_in  = GAP_BOT - PERP_D - offset,
                y_p_out = GAP_BOT - PERP_D - offset)

# Right-angle box at cut face to indicate 90°
box = 0.34
for (x0, y0, sx, sy) in [
    (CX + CW, GAP_TOP, -1, +1),   # right side distal
    (CX + CW, GAP_BOT, -1, -1),   # right side proximal
    (CX - CW, GAP_TOP, +1, +1),   # left side distal
    (CX - CW, GAP_BOT, +1, -1),   # left side proximal
]:
    corners = np.array([
        [x0,          y0],
        [x0,          y0 + sy*box],
        [x0 + sx*box, y0 + sy*box],
        [x0 + sx*box, y0],
    ])
    ax.add_patch(Polygon(corners, fc='none', ec='#444444',
                          lw=1.6, zorder=12))

ax.text(0.5, 13.5, 'B', fontsize=22, fontweight='bold',
        va='top', ha='left', color='#222222', zorder=20)
ax.text(5.0, 0.3, '垂直', fontsize=15, ha='center', va='bottom',
        color='#222222', zorder=20)


# Vertical divider
fig.add_artist(plt.Line2D([0.505, 0.505], [0.02, 0.98],
                           transform=fig.transFigure,
                           color='#CCCCCC', lw=1.5))

plt.savefig('/home/user/EPA_figure_suture.png', dpi=150,
            bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure_suture.pdf', bbox_inches='tight', facecolor='white')
plt.savefig('/home/user/EPA_figure_suture.svg', bbox_inches='tight', facecolor='white')
print('Done.')
plt.close()
