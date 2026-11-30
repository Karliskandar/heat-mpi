#!/usr/bin/env python3
"""3-VM plots: predicted vs measured (pair runs) and strong scaling (strips vs blocks)."""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = "results/performance"
STEPS = 50


def read(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return list(csv.DictReader(f))


def meas(path):
    return {(int(r["P"]), int(r["N"])): float(r["t_total"]) for r in read(path)}


def model(name):
    out = {}
    for r in read(f"{D}/lynn_prediction_{name}.csv"):
        out[(r["kind"], int(r["P"]), int(r["N"]))] = (float(r["t_step"]), float(r["speedup"]))
    return out


b1 = meas(f"{D}/lynn_3vm_pair_blocks.csv")
st = meas(f"{D}/lynn_3vm_pair_strips.csv")
b2 = meas(f"{D}/lynn_3vm_pair_blocks2.csv")
mod = model("measured_3vm")
fast = model("ts1us_bw1GBs")
Ns = [512, 2048, 8192]

# ---- Figure 1: predicted vs measured, P=6 and P=8 ----
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
lines = ["P  N     blocks1  strips  blocks2  strips/blocks2  model_blocks  model_strips"]
for ax, P in zip(axs, (6, 8)):
    w = 0.16
    series = [
        ("blocks run 1 (mostly direct)", [b1.get((P, N), 0) for N in Ns], "#1f77b4", None),
        ("blocks run 2 (relay)", [b2.get((P, N), 0) for N in Ns], "#6baed6", None),
        ("strips (relay)", [st.get((P, N), 0) for N in Ns], "#d62728", None),
        ("model blocks", [mod.get(("blocks", P, N), (0, 0))[0] * STEPS for N in Ns], "white", "//"),
        ("model strips", [mod.get(("strips", P, N), (0, 0))[0] * STEPS for N in Ns], "white", "xx"),
    ]
    for i, (lab, vals, col, hatch) in enumerate(series):
        ax.bar([k + (i - 2) * w for k in range(3)], vals, w, label=lab, color=col,
               edgecolor="black", hatch=hatch)
    ax.set_xticks(range(3)); ax.set_xticklabels(Ns)
    ax.set_yscale("log"); ax.set_xlabel("N"); ax.set_title(f"P={P} (3 VMs, node placement)")
    for N in Ns:
        a, s, c = b1.get((P, N)), st.get((P, N)), b2.get((P, N))
        mb = mod.get(("blocks", P, N), (0, 0))[0] * STEPS
        ms = mod.get(("strips", P, N), (0, 0))[0] * STEPS
        ratio = (s / c) if s and c else 0
        lines.append(f"{P}  {N:<5} {a or 0:8.2f} {s or 0:7.2f} {c or 0:8.2f} {ratio:10.2f}      {mb:10.2f}   {ms:10.2f}")
axs[0].set_ylabel("time for 50 steps (s, log scale)")
axs[0].legend(fontsize=8)
fig.suptitle("Predicted (model, measured ts/tw) vs measured, 3 VMs")
fig.tight_layout()
fig.savefig(f"{D}/lynn_3vm_pred_vs_meas.png", dpi=150)
with open(f"{D}/lynn_3vm_summary.txt", "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- Figure 2: strong scaling (needs lynn_3vm_scaling_*.csv) ----
sc = {l: meas(f"{D}/lynn_3vm_scaling_{l}.csv") for l in ("strips", "blocks")}
if any(sc.values()):
    Pall = [1, 2, 3, 4, 6]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, N in zip(axs, Ns):
        for l, col in (("strips", "#d62728"), ("blocks", "#1f77b4")):
            t1 = sc[l].get((1, N))
            ps = [P for P in Pall if (P, N) in sc[l]]
            if t1:
                ax.plot(ps, [t1 / sc[l][(P, N)] for P in ps], "o-", color=col, label=f"{l} measured")
            ax.plot(Pall, [mod.get((l, P, N), (0, 0))[1] for P in Pall], "x:", color=col,
                    label=f"{l} model (measured net)")
        ax.plot(Pall, [fast.get(("blocks", P, N), (0, 0))[1] for P in Pall], "--", color="green",
                label="model ts=1us, 1 GB/s")
        ax.plot(Pall, Pall, ":", color="gray", label="ideal")
        ax.set_yscale("log"); ax.set_xlabel("P"); ax.set_ylabel("speedup S = T1/TP")
        ax.set_title(f"N={N}"); ax.set_xticks(Pall)
    axs[0].legend(fontsize=7)
    fig.suptitle("Strong scaling over 3 VMs (baseline P=1)")
    fig.tight_layout()
    fig.savefig(f"{D}/lynn_3vm_scaling.png", dpi=150)
    print("wrote scaling plot")
else:
    print("no scaling csv yet, skipped figure 2")