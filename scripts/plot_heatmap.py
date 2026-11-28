#!/usr/bin/env python3
"""Heat map of a raw-double solver output file (N+1 x N+1 grid, row-major).
Usage: python3 scripts/plot_heatmap.py input.bin output.png [--title "text"]"""
import argparse
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

p = argparse.ArgumentParser()
p.add_argument("bin")
p.add_argument("png")
p.add_argument("--title", default="")
a = p.parse_args()

u = np.fromfile(a.bin, dtype=np.float64)
w = int(round(math.sqrt(u.size)))
if w * w != u.size:
    sys.exit(f"{a.bin}: {u.size} values is not a square grid")
u = u.reshape(w, w)  # index [j, i]: row j is y, column i is x

fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(u, origin="lower", extent=[0, 1, 0, 1], cmap="inferno")
fig.colorbar(im, ax=ax, label="u(x, y)")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title(a.title)
fig.savefig(a.png, dpi=150, bbox_inches="tight")
print("wrote", a.png)