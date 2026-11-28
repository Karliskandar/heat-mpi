#!/usr/bin/env python3
"""Plot weak scaling from run_bench.py CSV files (work per process fixed, N grows with P).
Usage: python3 scripts/plot_weak.py out.png file.csv [more.csv]
For each label and P the LAST row in the files is used, so a re-run replaces an earlier row.
Weak-scaling efficiency is T(1) / T(P)."""
import argparse
import collections
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

p = argparse.ArgumentParser()
p.add_argument("png")
p.add_argument("csv", nargs="+")
a = p.parse_args()

latest = collections.defaultdict(dict)  # label -> {P: row}
for path in a.csv:
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            latest[r["label"]][int(r["P"])] = r

fig, axes = plt.subplots(1, 3, figsize=(14, 4))
sizes = ""
for label, by_p in sorted(latest.items()):
    if 1 not in by_p or len(by_p) < 2:
        continue
    ps = sorted(by_p)
    t1 = float(by_p[1]["t_total"])
    times = [float(by_p[q]["t_total"]) for q in ps]
    axes[0].plot(ps, times, "o-", label=label)
    axes[1].plot(ps, [t1 / t for t in times], "o-", label=label)
    axes[2].plot(ps, [float(by_p[q]["comm_share"]) for q in ps], "o-", label=label)
    sizes = ", ".join(f"P={q}: N={by_p[q]['N']}" for q in ps)

axes[0].set_title("Run time (ideal: flat)")
axes[0].set_ylabel("seconds")
axes[0].set_ylim(bottom=0)
axes[1].set_title("Weak-scaling efficiency T(1) / T(P)")
axes[1].axhline(1.0, color="k", linestyle="--", label="ideal")
axes[1].set_ylim(0, 1.2)
axes[2].set_title("Communication share of run time")
axes[2].set_ylim(0, 1)
for ax in axes:
    ax.set_xlabel("processes P")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle(f"Weak scaling, about 1024x1024 grid points per process ({sizes})", fontsize=10)
fig.tight_layout()
fig.savefig(a.png, dpi=150)
print("wrote", a.png)