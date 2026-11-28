from pathlib import Path
from statistics import median
import csv
import math

base = Path("results/performance")
out = base / "lea_strips_scaling_summary"

local = base / "lea_strips_local_yield"

two = base / (
    "lea_strips_2nodes_controlled_20261128T133657Z"
)

three = base / (
    "lea_strips_3nodes_controlled_20261128T142905Z"
)

weak = base / (
    "lea_strips_distributed_weak_20261128T143243Z"
)

raw = []

def collect(folder, N, P, nodes, experiment):
    measurements = []

    for run in (1, 2, 3):
        path = folder / f"strips_N{N}_p{P}_run{run}.txt"

        lines = [
            line for line in path.read_text().splitlines()
            if line.startswith("decomp=strips ")
        ]

        assert len(lines) == 1, path

        f = dict(x.split("=", 1) for x in lines[0].split())

        assert int(f["N"]) == N, path
        assert int(f["P"]) == P, path
        assert int(f["steps"]) == 50, path
        assert f["case"] == "2", path
        assert float(f["r"]) == 0.2, path

        row = {
            "experiment": experiment,
            "N": N,
            "P": P,
            "nodes": nodes,
            "run": run,
            "t_total_s": float(f["t_total"]),
            "t_comp_s": float(f["t_comp"]),
            "t_comm_s": float(f["t_comm"]),
            "source": str(path)
        }

        for key in ("t_total_s", "t_comp_s", "t_comm_s"):
            assert math.isfinite(row[key])
            assert row[key] >= 0

        assert row["t_total_s"] > 0

        raw.append(row)
        measurements.append(row)

    return {
        "N": N,
        "P": P,
        "nodes": nodes,
        "median_total_s": median(
            x["t_total_s"] for x in measurements
        ),
        "median_comp_s": median(
            x["t_comp_s"] for x in measurements
        ),
        "median_comm_s": median(
            x["t_comm_s"] for x in measurements
        )
    }

strong_rows = []

for N in (512, 1024):
    baseline = collect(local, N, 1, 1, "strong")
    T1 = baseline["median_total_s"]

    for row in (
        baseline,
        collect(two, N, 2, 2, "strong"),
        collect(three, N, 3, 3, "strong")
    ):
        row["speedup"] = T1 / row["median_total_s"]
        row["efficiency_percent"] = (
            100 * row["speedup"] / row["P"]
        )
        strong_rows.append(row)

weak_rows = []

for P, N in ((1, 257), (2, 363), (3, 444)):
    row = collect(weak, N, P, P, "weak")
    weak_rows.append(row)

T1 = weak_rows[0]["median_total_s"]

for row in weak_rows:
    row["weak_efficiency_percent"] = (
        100 * T1 / row["median_total_s"]
    )

def save(filename, rows):
    with (out / filename).open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0]),
            lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)

assert len(raw) == 27
assert len(strong_rows) == 6
assert len(weak_rows) == 3

out.mkdir(parents=True, exist_ok=True)

save("raw_measurements.csv", raw)
save("distributed_strong_scaling.csv", strong_rows)
save("distributed_weak_scaling.csv", weak_rows)

print("Validated measurements: 27/27")
print("Strong scaling configurations: 6/6")
print("Weak scaling configurations: 3/3")
print("CSV files generated successfully.")
