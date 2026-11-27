
from pathlib import Path
import csv
import math
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Locate the repository regardless of the working directory
root = Path(__file__).resolve().parents[1]
results = root / "results" / "serial"

grid_sizes = [16, 32, 64, 128, 256]
rows = []

def get_value(text, pattern):
    match = re.search(pattern, text, re.MULTILINE)
    if match is None:
        raise ValueError(f"Missing expected value: {pattern}")
    return match.group(1)

# Read the actual results from our C++ program
for N in grid_sizes:
    path = results / f"convergence_V_N{N}.txt"
    output = path.read_text()

    steps = int(get_value(output, r"^Step\s+(\d+)"))
    final_time = float(get_value(output, r"^Step\s+\d+\s+time=([0-9.eE+-]+)"))
    err_inf = float(get_value(output, r"^err_inf=([0-9.eE+-]+)"))
    err_l2 = float(get_value(output, r"^err_l2=([0-9.eE+-]+)"))

    if abs(final_time - 0.05) > 1e-10:
        raise ValueError(f"Incorrect final time for N={N}")

    p_obs = ""
    if rows:
        previous = rows[-1]["err_l2"]
        p_obs = math.log2(previous / err_l2)

    rows.append({
        "N": N,
        "h": 1.0 / N,
        "steps": steps,
        "T": final_time,
        "err_inf": err_inf,
        "err_l2": err_l2,
        "p_obs": p_obs,
    })

# Save the completed convergence table
csv_path = results / "convergence_V_table.csv"

with csv_path.open("w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

# Display the table in the terminal
print(f"{'N':>5} {'steps':>8} {'err_inf':>14} {'err_l2':>14} {'p_obs':>8}")

for row in rows:
    order = f"{row['p_obs']:.4f}" if row["p_obs"] != "" else "-"
    print(
        f"{row['N']:5d} {row['steps']:8d} "
        f"{row['err_inf']:14.8g} "
        f"{row['err_l2']:14.8g} {order:>8}"
    )

# Generate the required log-log convergence plot
h_values = [row["h"] for row in rows]
errors = [row["err_l2"] for row in rows]

fig, ax = plt.subplots(figsize=(8, 5))

ax.loglog(
    h_values, errors, "o-",
    linewidth=2, label="Measured L2 error"
)

# Second-order reference line, offset for visibility
reference = [
    0.6 * errors[0] * (h / h_values[0]) ** 2
    for h in h_values
]
ax.loglog(
    h_values, reference, "--",
    label="Second-order reference O(h²)"
)

ax.set_xlabel("Grid spacing h")
ax.set_ylabel("Discrete L2 error")
ax.set_title("Case V: Grid Convergence at T = 0.05")
ax.grid(True, which="both", alpha=0.3)
ax.legend()

fig.tight_layout()

plot_path = results / "convergence_V_loglog.png"
fig.savefig(plot_path, dpi=200)

print(f"\nCSV saved: {csv_path}")
print(f"Plot saved: {plot_path}")
