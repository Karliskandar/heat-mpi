from pathlib import Path
import csv
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
base = root / "results/network/lea_pingpong_quick"

with (base / "network_summary.csv").open() as f:
    summary = list(csv.DictReader(f))

assert len(summary) == 5

labels = [
    "Local 1",
    "Local 2",
    "Local 3",
    "Lea-Karl A",
    "Lea-Karl B",
]

plt.rcParams.update({
    "font.size": 11,
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# Figure 1: all measured communication times

fig, ax = plt.subplots(figsize=(10, 6))

for row, label in zip(summary, labels):

    with (base / row["dataset"]).open() as f:
        data = list(csv.DictReader(f))

    x = [int(r["bytes"]) for r in data]
    y = [float(r["oneway_seconds"]) for r in data]

    ax.plot(x, y, marker="o", label=label)

ax.set_xscale("log", base=2)
ax.set_yscale("log")
ax.set_xlabel("Message size (bytes)")
ax.set_ylabel("Estimated one-way time (s)")
ax.set_title("MPI ping-pong: local vs distributed")
ax.grid(alpha=0.25, which="both")
ax.legend()

fig.tight_layout()
fig.savefig(base / "pingpong_latency.png", dpi=300)
plt.close(fig)

# Figure 2: startup latency

fig, ax = plt.subplots(figsize=(9, 5.5))

values = [float(r["ts_us"]) for r in summary]

ax.bar(labels, values)
ax.set_yscale("log")
ax.set_ylabel("Estimated startup latency (us)")
ax.set_title("MPI startup latency comparison")
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(base / "startup_latency.png", dpi=300)
plt.close(fig)

# Figure 3: estimated bandwidth

fig, ax = plt.subplots(figsize=(9, 5.5))

values = [
    float(r["bandwidth_MB_s"]) for r in summary
]

ax.bar(labels, values)
ax.set_yscale("log")
ax.set_ylabel("Estimated bandwidth (MB/s)")
ax.set_title("Effective MPI communication bandwidth")
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(base / "bandwidth.png", dpi=300)
plt.close(fig)

# Figure 4: distributed large-message regression

fig, ax = plt.subplots(figsize=(9, 5.5))

for row, label in zip(summary, labels):

    if row["environment"] != "distributed":
        continue

    with (base / row["dataset"]).open() as f:
        data = list(csv.DictReader(f))

    data = [
        r for r in data
        if int(r["bytes"]) >= 131072
    ]

    x = np.array([
        float(r["bytes"]) for r in data
    ])

    y = np.array([
        float(r["oneway_seconds"]) for r in data
    ])

    tw = float(row["tw_s_per_byte"])
    intercept = float(row["large_fit_intercept_us"]) / 1e6
    r2 = float(row["r_squared"])

    curve = np.linspace(x.min(), x.max(), 200)

    points = ax.scatter(
        x / 1024,
        y,
        label=f"{label} measured"
    )

    ax.plot(
        curve / 1024,
        intercept + tw * curve,
        linestyle="--",
        color=points.get_facecolor()[0],
        label=f"{label} fit, R2={r2:.4f}"
    )

ax.set_xlabel("Message size (KiB)")
ax.set_ylabel("Estimated one-way time (s)")
ax.set_title("Distributed MPI communication model")
ax.grid(alpha=0.25)
ax.legend()

fig.tight_layout()
fig.savefig(base / "distributed_regression.png", dpi=300)
plt.close(fig)

print("Generated four communication figures.")
