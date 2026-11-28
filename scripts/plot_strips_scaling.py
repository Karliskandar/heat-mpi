from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

base = Path(
    "results/performance/lea_strips_scaling_summary"
)

def load(name):
    with (base / name).open() as f:
        return [
            {k: float(v) for k, v in row.items()}
            for row in csv.DictReader(f)
        ]

strong = load("distributed_strong_scaling.csv")
weak = load("distributed_weak_scaling.csv")

assert len(strong) == 6
assert len(weak) == 3

plt.rcParams.update({
    "font.size": 11,
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False
})

def finish(fig, ax, filename, title, ylabel):
    ax.set_title(title)
    ax.set_xlabel("Number of MPI processes P")
    ax.set_ylabel(ylabel)
    ax.set_xticks([1, 2, 3])
    ax.grid(True, which="both", alpha=0.25)
    ax.legend()
    fig.tight_layout()

    fig.savefig(base / filename, dpi=300)
    plt.close(fig)

def strong_plot(key, filename, title, ylabel,
                ideal=None):

    fig, ax = plt.subplots(figsize=(8, 5))

    for N in (512, 1024):
        rows = sorted(
            [r for r in strong if r["N"] == N],
            key=lambda r: r["P"]
        )

        ax.plot(
            [r["P"] for r in rows],
            [r[key] for r in rows],
            marker="o",
            linewidth=2,
            label=f"N={N}"
        )

    if ideal is not None:
        ax.plot(
            [1, 2, 3],
            ideal,
            linestyle="--",
            label="Ideal"
        )

    ax.set_yscale("log")
    finish(fig, ax, filename, title, ylabel)

strong_plot(
    "median_total_s",
    "strong_runtime.png",
    "1D MPI strips - Distributed strong scaling",
    "Median execution time (s)"
)

strong_plot(
    "speedup",
    "strong_speedup.png",
    "1D MPI strips - Distributed speedup",
    "Speedup",
    ideal=[1, 2, 3]
)

strong_plot(
    "efficiency_percent",
    "strong_efficiency.png",
    "1D MPI strips - Distributed efficiency",
    "Efficiency (%)",
    ideal=[100, 100, 100]
)

fig, ax = plt.subplots(figsize=(9, 5.5))

for N in (512, 1024):
    rows = sorted(
        [r for r in strong if r["N"] == N],
        key=lambda r: r["P"]
    )

    p = [r["P"] for r in rows]

    ax.plot(
        p,
        [r["median_comp_s"] for r in rows],
        marker="o",
        linestyle="--",
        label=f"N={N}: computation"
    )

    ax.plot(
        p,
        [r["median_comm_s"] for r in rows],
        marker="s",
        linewidth=2,
        label=f"N={N}: communication"
    )

ax.set_yscale("log")

finish(
    fig, ax,
    "strong_communication.png",
    "1D MPI strips - Computation and communication",
    "Median reported time (s)"
)

weak.sort(key=lambda r: r["P"])

for key, filename, title, ylabel in (
    (
        "median_total_s",
        "weak_runtime.png",
        "1D MPI strips - Distributed weak scaling",
        "Median execution time (s)"
    ),
    (
        "weak_efficiency_percent",
        "weak_efficiency.png",
        "1D MPI strips - Weak scaling efficiency",
        "Weak scaling efficiency (%)"
    )
):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        [r["P"] for r in weak],
        [r[key] for r in weak],
        marker="o",
        linewidth=2,
        label="Measured"
    )

    ax.axhline(
        weak[0][key],
        linestyle="--",
        label="Ideal"
    )

    ax.set_yscale("log")
    finish(fig, ax, filename, title, ylabel)

print("Generated 6 distributed scaling figures.")
