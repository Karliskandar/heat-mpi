from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

base = Path(__file__).resolve().parent

def load(name):
    with (base / name).open() as f:
        return list(csv.DictReader(f))

def save(fig, name):
    fig.tight_layout()
    fig.savefig(base / name, dpi=300)
    plt.close(fig)
    print("Generated:", name)

performance = load("performance_summary.csv")
network = load("final_network_summary.csv")
raw = load("final_network_raw.csv")

assert len(performance) == 4
assert len(network) == 3
assert len(raw) == 54

plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

labels = [
    f"N={x['N']}\nP={x['P']}"
    for x in performance
]

pos = np.arange(len(labels))

# 1. Runtime and experimental spread

med = np.array([
    float(x["median_total_s"]) for x in performance
])

low = np.array([
    float(x["min_total_s"]) for x in performance
])

high = np.array([
    float(x["max_total_s"]) for x in performance
])

fig, ax = plt.subplots(figsize=(9, 5.5))

ax.bar(
    pos, med,
    yerr=[med-low, high-med],
    capsize=6,
    color="#4472C4"
)

ax.set_xticks(pos, labels)
ax.set_ylabel("Execution time (s)")
ax.set_title("Distributed 1D MPI - Median runtime and range")
ax.grid(axis="y", alpha=0.25)

save(fig, "final_distributed_runtime.png")

# 2. Computation versus communication

comp = [
    float(x["median_comp_s"]) for x in performance
]

comm = [
    float(x["median_comm_s"]) for x in performance
]

fig, ax = plt.subplots(figsize=(9, 5.5))

ax.bar(
    pos-0.18, comp, 0.36,
    label="Computation",
    color="#4472C4"
)

ax.bar(
    pos+0.18, comm, 0.36,
    label="Communication",
    color="#ED7D31"
)

ax.set_xticks(pos, labels)
ax.set_ylabel("Measured time (s)")
ax.set_title("Computation versus communication")
ax.legend()
ax.grid(axis="y", alpha=0.25)

save(fig, "final_computation_communication.png")

# 3. Ping-pong measurements

fig, ax = plt.subplots(figsize=(9, 5.5))

for pair in network:
    name = pair["pair"]

    rows = sorted(
        [x for x in raw if x["pair"] == name],
        key=lambda x: int(x["bytes"])
    )

    ax.plot(
        [int(x["bytes"]) for x in rows],
        [float(x["oneway_seconds"]) for x in rows],
        marker="o",
        label=name
    )

ax.set_xscale("log", base=2)
ax.set_yscale("log")
ax.set_xlabel("Message size (bytes)")
ax.set_ylabel("Estimated one-way time (s)")
ax.set_title("MPI ping-pong - Three inter-VM links")
ax.legend()
ax.grid(alpha=0.25, which="both")

save(fig, "final_network_pingpong.png")

# 4. Startup latency

pairs = [x["pair"] for x in network]

latency = [
    float(x["ts_us"])/1000 for x in network
]

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(pairs, latency, color="#4472C4")
ax.bar_label(bars, fmt="%.3f")
ax.set_ylabel("Startup latency (ms)")
ax.set_title("MPI startup latency by machine pair")
ax.set_ylim(0, max(latency)*1.2)
ax.grid(axis="y", alpha=0.25)

save(fig, "final_network_latency.png")

# 5. Effective bandwidth

bandwidth = [
    float(x["bandwidth_MB_s"]) for x in network
]

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(pairs, bandwidth, color="#70AD47")
ax.bar_label(bars, fmt="%.3f")
ax.set_ylabel("Effective bandwidth (MB/s)")
ax.set_title("MPI effective bandwidth by machine pair")
ax.set_ylim(0, max(bandwidth)*1.2)
ax.grid(axis="y", alpha=0.25)

save(fig, "final_network_bandwidth.png")

# 6. Large-message regression

fig, ax = plt.subplots(figsize=(9, 5.5))

for pair in network:
    name = pair["pair"]

    rows = sorted(
        [
            x for x in raw
            if x["pair"] == name
            and int(x["bytes"]) >= 131072
        ],
        key=lambda x: int(x["bytes"])
    )

    m = np.array([
        int(x["bytes"]) for x in rows
    ])

    t = np.array([
        float(x["oneway_seconds"]) for x in rows
    ])

    tw = float(pair["tw_s_per_byte"])
    intercept = (
        float(pair["large_fit_intercept_us"])/1e6
    )

    r2 = float(pair["r_squared"])

    points = ax.scatter(
        m/1024, t,
        label=f"{name} measured"
    )

    ax.plot(
        m/1024,
        intercept + tw*m,
        linestyle="--",
        color=points.get_facecolors()[0],
        label=f"{name} fit (R²={r2:.4f})"
    )

ax.set_xlabel("Message size (KiB)")
ax.set_ylabel("Estimated one-way time (s)")
ax.set_title("Large-message regression - MPI communication")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)

save(fig, "final_network_regression.png")

print("ALL SIX FINAL FIGURES GENERATED")
