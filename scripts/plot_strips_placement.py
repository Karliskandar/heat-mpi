from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

base = Path("results/performance/lea_placement_summary")

with (base / "placement_summary.csv").open() as f:
    rows = list(csv.DictReader(f))

assert len(rows) == 6

rows.sort(key=lambda x: (int(x["N"]), int(x["P"])))

labels = [
    f"N={x['N']}\nP={x['P']}"
    for x in rows
]

positions = np.arange(len(rows))
width = 0.36

plt.rcParams.update({
    "font.size": 11,
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False
})

metrics = [
    ("total", "Total execution time"),
    ("comp", "Computation time"),
    ("comm", "Communication time")
]

for metric, title in metrics:

    node = [
        float(x[f"node_{metric}_s"])
        for x in rows
    ]

    slot = [
        float(x[f"slot_{metric}_s"])
        for x in rows
    ]

    fig, ax = plt.subplots(figsize=(10, 5.5))

    ax.bar(
        positions - width / 2,
        node,
        width,
        label="By node - distributed",
        color="#2563eb"
    )

    ax.bar(
        positions + width / 2,
        slot,
        width,
        label="By slot - single VM",
        color="#0d9488"
    )

    ax.set_yscale("log")
    ax.set_ylabel("Time (seconds, log scale)")
    ax.set_xticks(positions, labels)
    ax.set_title(f"1D MPI strips - {title}")
    ax.legend()

    ax.grid(
        axis="y",
        which="both",
        alpha=0.25
    )

    fig.tight_layout()

    fig.savefig(
        base / f"placement_{metric}.png",
        dpi=300
    )

    plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 5.5))

for P in (4, 8):

    group = [
        x for x in rows
        if int(x["P"]) == P
    ]

    sizes = [int(x["N"]) for x in group]

    ratios = [
        float(x["node_to_slot_time_ratio"])
        for x in group
    ]

    ax.plot(
        sizes,
        ratios,
        marker="o",
        linewidth=2,
        label=f"P={P}"
    )

ax.set_xscale("log", base=2)
ax.set_yscale("log")

ax.set_xticks(
    [512, 2048, 8192],
    ["512", "2048", "8192"]
)

ax.set_xlabel("Grid size N")
ax.set_ylabel("T_node / T_slot")
ax.set_title("1D MPI strips - Placement time ratio")
ax.axhline(1, linestyle="--", color="gray")
ax.legend()
ax.grid(alpha=0.25, which="both")

fig.tight_layout()

fig.savefig(
    base / "placement_ratio.png",
    dpi=300
)

plt.close(fig)

print("Generated four placement figures.")
