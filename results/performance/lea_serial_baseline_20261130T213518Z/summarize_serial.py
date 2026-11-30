from pathlib import Path
import csv
import statistics as st
import math

base = Path(__file__).resolve().parent

with (base / "status.csv").open() as f:
    completed = {
        (int(x["N"]), int(x["run"]))
        for x in csv.DictReader(f)
        if x["status"] == "COMPLETE"
    }

rows = []

for N in (512, 1024, 2048):
    times = []

    for run in (1, 2, 3):
        assert (N, run) in completed

        path = base / f"serial_N{N}_run{run}.txt"

        line = path.read_text().strip()

        fields = dict(
            x.split("=", 1) for x in line.split()
        )

        assert fields["decomp"] == "serial"
        assert int(fields["P"]) == 1
        assert int(fields["N"]) == N
        assert fields["case"] == "2"
        assert int(fields["steps"]) == 50
        assert float(fields["r"]) == 0.2
        assert float(fields["t_comm"]) == 0

        t = float(fields["t_comp"])

        assert math.isfinite(t) and t > 0

        times.append(t)

    median = st.median(times)

    rows.append({
        "contributor": "Member 2 - Lea",
        "machine": "heat-lea",
        "N": N,
        "P": 1,
        "steps": 50,
        "repetitions": 3,
        "median_comp_s": median,
        "min_comp_s": min(times),
        "max_comp_s": max(times),
        "seconds_per_step": median / 50,
        "ns_per_grid_node_per_step":
            median * 1e9 / (50 * (N+1)**2),
        "ns_per_interior_node_per_step":
            median * 1e9 / (50 * (N-1)**2)
    })

with (base / "serial_summary.csv").open(
    "w", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(rows[0]),
        lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)

for row in rows:
    print(
        f"N={row['N']} | "
        f"median={row['median_comp_s']:.9f}s | "
        f"ns/interior node/step="
        f"{row['ns_per_interior_node_per_step']:.4f}"
    )

assert len(completed) == 9

print("SERIAL ANALYSIS PASSED: 9/9")
