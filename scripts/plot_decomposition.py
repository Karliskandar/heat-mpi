#!/usr/bin/env python3
"""Draw the 2x2 block decomposition with ghost frames and halo exchanges (report figure).
Usage: python3 scripts/plot_decomposition.py out.png"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

out = sys.argv[1] if len(sys.argv) > 1 else "decomposition.png"
B, S = 4, 8  # owned cells per block side; spacing between block origins (leaves a gap for the arrows)
colors = ["#4C78A8", "#F58518", "#54A24B", "#B279A2"]
fig, ax = plt.subplots(figsize=(8, 9))


def rect(x, y, w, h, **kw):
    ax.add_patch(Rectangle((x, y), w, h, **kw))


for cy in range(2):
    for cx in range(2):
        r = cy * 2 + cx
        x0, y0 = 1 + cx * S, 1 + cy * S
        c = colors[r]
        rect(x0, y0, B, B, facecolor=c, edgecolor="white", linewidth=1.5)
        for k in range(1, B):
            ax.plot([x0 + k, x0 + k], [y0, y0 + B], color="white", lw=0.6)
            ax.plot([x0, x0 + B], [y0 + k, y0 + k], color="white", lw=0.6)
        ax.text(x0 + B / 2, y0 + B / 2, f"rank {r}\n(py={cy}, px={cx})", ha="center", va="center",
                color="white", fontsize=11, fontweight="bold")
        sides = [(x0 - 1, y0, 1, B, cx == 0), (x0 + B, y0, 1, B, cx == 1),
                 (x0, y0 - 1, B, 1, cy == 0), (x0, y0 + B, B, 1, cy == 1)]
        for gx, gy, gw, gh, physical in sides:
            if physical:
                rect(gx, gy, gw, gh, facecolor="#BBBBBB", edgecolor="#888888", linewidth=0.8)
            else:
                rect(gx, gy, gw, gh, facecolor="white", edgecolor=c, linewidth=1.2, linestyle="--", hatch="///")
        for gx, gy in [(x0 - 1, y0 - 1), (x0 + B, y0 - 1), (x0 - 1, y0 + B), (x0 + B, y0 + B)]:
            rect(gx, gy, 1, 1, facecolor="white", edgecolor="#999999", linewidth=0.6, linestyle=":")

arrow = dict(arrowstyle="-|>", lw=2, color="black")
for cy in range(2):  # column halos: left-right neighbours
    y0 = 1 + cy * S
    ax.annotate("", xy=(1 + S - 0.5, y0 + 1.5), xytext=(1 + B - 0.5, y0 + 1.5), arrowprops=arrow)
    ax.annotate("", xy=(1 + B + 0.5, y0 + 2.5), xytext=(1 + S + 0.5, y0 + 2.5), arrowprops=arrow)
    ax.text(7, y0 + 0.7, "column halos", ha="center", va="center", fontsize=8)
for cx in range(2):  # row halos: bottom-top neighbours
    x0 = 1 + cx * S
    ax.annotate("", xy=(x0 + 1.5, 1 + S - 0.5), xytext=(x0 + 1.5, 1 + B - 0.5), arrowprops=arrow)
    ax.annotate("", xy=(x0 + 2.5, 1 + B + 0.5), xytext=(x0 + 2.5, 1 + S + 0.5), arrowprops=arrow)
    ax.text(x0 + 2.9, 7, "row halos", ha="left", va="center", fontsize=8)

ax.set_xlim(-0.5, 15)
ax.set_ylim(-0.5, 15)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("2D block decomposition on a 2x2 process grid (8x8 interior points, 4x4 per rank)", fontsize=11)
handles = [Patch(facecolor="#4C78A8", label="owned points of a rank (own colour per rank)"),
           Patch(facecolor="white", edgecolor="black", hatch="///", linestyle="--",
                 label="halo: copy of a neighbour's edge row or column, refreshed every step"),
           Patch(facecolor="#BBBBBB", edgecolor="#888888", label="physical boundary: ghost cell holds the fixed boundary value"),
           Patch(facecolor="white", edgecolor="#999999", linestyle=":", label="corner ghost cell: never used by the 5-point stencil")]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), fontsize=9, frameon=False)
fig.savefig(out, dpi=150, bbox_inches="tight")
print("wrote", out)