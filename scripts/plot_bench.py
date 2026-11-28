#!/usr/bin/env python3
"""Plot speed-up, efficiency and communication share from run_bench.py CSV files.
Usage: python3 scripts/plot_bench.py out.png file1.csv [file2.csv ...] [--label blocks]
Speed-up is T1/TP, where T1 is the same label and N at P=1."""
import argparse
import collections
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

p = argparse.ArgumentParser()
p.add_argument("png")
p.add_argument("csv", nargs="+")
p.add_argument("--label", default=None, help="only plot this label (e.g. blocks)")
a = p.parse_args()

rows = []
for path in a.csv:
    with open(path, newline="") as f:
        rows += list(csv.DictReader(f))

groups = collections.defaultdict(dict)  # (label, N) -> {P: row}; a later row replaces an earlier one
for r in rows:
    if a.label and r["label"] != a.label:
        continue
    groups[(r["label"], int(r["N"]))][int(r["P"])] = r

fig, axes = plt.subplots(1, 3, figsize=(14, 4))
max_p = 1
for (label, N), by_p in sorted(groups.items()):
    if 1 not in by_p or len(by_p) < 2:
        continue
    ps = sorted(by_p)
    max_p = max(max_p, ps[-1])
    t1 = float(by_p[1]["t_total"])
    speedup = [t1 / float(by_p[q]["t_total"]) for q in ps]
    name = f"{label} N={N}"
    axes[0].plot(ps, speedup, "o-", label=name)
    axes[1].plot(ps, [s / q for s, q in zip(speedup, ps)], "o-", label=name)
    axes[2].plot(ps, [float(by_p[q]["comm_share"]) for q in ps], "o-", label=name)

axes[0].plot([1, max_p], [1, max_p], "k--", label="ideal")
axes[1].axhline(1.0, color="k", linestyle="--", label="ideal")
axes[0].set_title("Speed-up S(P) = T1 / TP")
axes[1].set_title("Efficiency E(P) = S(P) / P")
axes[2].set_title("Communication share of run time")
for ax in axes:
    ax.set_xlabel("processes P")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
axes[1].set_ylim(0, 1.1)
axes[2].set_ylim(0, 1)
fig.tight_layout()
fig.savefig(a.png, dpi=150)
print("wrote", a.png)
