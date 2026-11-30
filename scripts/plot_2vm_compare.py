#!/usr/bin/env python3
"""Plot strips vs blocks on 2 VMs (heat-lynn + heat-karl) from lynn_2vm_heat_*.csv."""
import csv, glob, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = "results/performance"
rows = []
for f in sorted(glob.glob(os.path.join(d, "lynn_2vm_heat_*.csv"))):
    with open(f) as fh:
        for r in csv.DictReader(fh):
            _, layout, place = r["label"].split("_")  # heat_blocks_node ...
            rows.append(dict(layout=layout, place=place, P=int(r["P"]), N=int(r["N"]),
                             t=float(r["t_total"]), share=float(r["comm_share"])))


def get(layout, place, P, N):
    for r in rows:
        if (r["layout"], r["place"], r["P"], r["N"]) == (layout, place, P, N):
            return r
    return None


Ns = sorted({r["N"] for r in rows})
Ps = sorted({r["P"] for r in rows})
print("N values:", Ns, " P values:", Ps)


def grouped(series, cols, title, outname):
    fig, axs = plt.subplots(1, len(Ps), figsize=(5 * len(Ps), 4), sharey=True)
    if len(Ps) == 1:
        axs = [axs]
    n = len(series)
    w = 0.8 / n
    for ax, P in zip(axs, Ps):
        for i, ((lay, pl), col) in enumerate(zip(series, cols)):
            vals = [(get(lay, pl, P, N) or {}).get("t", 0) for N in Ns]
            ax.bar([k + (i - (n - 1) / 2) * w for k in range(len(Ns))], vals, w,
                   label=f"{lay} {pl}", color=col)
        ax.set_xticks(range(len(Ns)))
        ax.set_xticklabels(Ns)
        ax.set_yscale("log")
        ax.set_xlabel("N")
        ax.set_title(f"P={P}")
        ax.grid(axis="y", alpha=0.3)
    axs[0].set_ylabel("time for 50 steps (s, log scale)")
    axs[0].legend(fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(os.path.join(d, outname), dpi=150)


grouped([("strips", "node"), ("blocks", "node")], ["#4c72b0", "#dd8452"],
        "Strips vs blocks on 2 VMs (heat-lynn + heat-karl), --map-by node",
        "lynn_2vm_strips_vs_blocks.png")
grouped([("strips", "node"), ("strips", "slot"), ("blocks", "node"), ("blocks", "slot")],
        ["#4c72b0", "#a6bddb", "#dd8452", "#fdd0a2"],
        "Placement: node (round-robin) vs slot (fill first VM)",
        "lynn_2vm_node_vs_slot.png")

print("\nlayout place P N time_s comm_share (strips/blocks time ratio for blocks rows)")
for r in sorted(rows, key=lambda r: (r["place"], r["P"], r["N"], r["layout"])):
    extra = ""
    if r["layout"] == "blocks":
        s = get("strips", r["place"], r["P"], r["N"])
        if s:
            extra = f"  x{s['t'] / r['t']:.2f}"
    print(f"{r['layout']:6s} {r['place']:4s} {r['P']} {r['N']:5d} {r['t']:7.2f} {r['share']:.4f}{extra}")