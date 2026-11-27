
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Our project folders
root = Path(__file__).resolve().parents[1]
results = root / "results" / "serial"

N = 64
width = N + 1

# Read the binary matrices produced by C++
for name in ["stable", "unstable"]:

    path = results / f"stability_{name}_N64.bin"

    # Little-endian, 8-byte doubles
    u = np.fromfile(path, dtype="<f8")

    if u.size != width * width:
        raise ValueError(f"Invalid matrix size in {path}")

    # Convert flat vector into 2D matrix
    u = u.reshape((width, width))

    # Use a symmetric color scale around zero
    max_abs = np.max(np.abs(u))

    fig, ax = plt.subplots(figsize=(7, 6))

    image = ax.imshow(
        u,
        origin="lower",
        extent=[0, 1, 0, 1],
        cmap="coolwarm",
        vmin=-max_abs,
        vmax=max_abs,
        interpolation="nearest",
    )

    ax.set_title(
        f"{name.capitalize()} simulation — N=64, step=300"
    )
    ax.set_xlabel("x")
    ax.set_ylabel("y")

    fig.colorbar(
        image,
        ax=ax,
        label="Temperature"
    )

    fig.tight_layout()

    output = results / f"stability_{name}_heatmap.png"
    fig.savefig(output, dpi=200)
    plt.close(fig)

    print(f"{name}: min={u.min():.6g}, max={u.max():.6g}")
    print(f"Saved: {output}")

# Plot how the maximum absolute temperature changes
fig, ax = plt.subplots(figsize=(8, 5))

for name in ["stable", "unstable"]:
    data = np.genfromtxt(
        results / f"stability_{name}_N64.csv",
        delimiter=",",
        names=True
    )

    ax.semilogy(
        data["step"],
        data["max_abs"],
        "o-",
        label=f"{name.capitalize()}",
    )

ax.set_xlabel("Simulation step")
ax.set_ylabel("Maximum absolute temperature (log scale)")
ax.set_title("Task 6.7 — Stability limit experiment")
ax.grid(True, which="both", alpha=0.3)
ax.legend()

fig.tight_layout()

output = results / "stability_comparison.png"
fig.savefig(output, dpi=200)
plt.close(fig)

print(f"Saved: {output}")
