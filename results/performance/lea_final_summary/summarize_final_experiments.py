from pathlib import Path
import csv
import statistics as st
import math
import argparse

base = Path(__file__).resolve().parent
results = base.parents[1]

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, default=base)
args = parser.parse_args()

output = args.output
output.mkdir(parents=True, exist_ok=True)

def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def save(name, rows):
    with (output / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("Generated:", name)

author = "Member 2 - Lea"

# Distributed performance

folder = (
    results / "performance"
    / "lea_final_distributed_20261130T174718Z"
)

statuses = {
    (int(x["N"]), int(x["P"]), int(x["run"])): x["status"]
    for x in load(folder / "status.csv")
}

raw = []
summary = []

for N in (2048, 8192):
    for P in (2, 3):
        group = []

        for run in (1, 2, 3):
            assert statuses[(N, P, run)] == "COMPLETE"

            path = folder / f"strips_N{N}_p{P}_run{run}.txt"

            lines = [
                x for x in path.read_text().splitlines()
                if x.startswith("decomp=strips ")
            ]

            assert len(lines) == 1, path

            f = dict(x.split("=", 1) for x in lines[0].split())

            assert int(f["N"]) == N
            assert int(f["P"]) == P
            assert int(f["steps"]) == 50
            assert f["case"] == "2"
            assert float(f["r"]) == 0.2

            row = {
                "contributor": author,
                "N": N,
                "P": P,
                "nodes": P,
                "run": run,
                "total_s": float(f["t_total"]),
                "comp_s": float(f["t_comp"]),
                "comm_s": float(f["t_comm"])
            }

            assert all(
                math.isfinite(row[k]) and row[k] >= 0
                for k in ("total_s", "comp_s", "comm_s")
            )

            group.append(row)
            raw.append(row)

        times = [x["total_s"] for x in group]

        summary.append({
            "contributor": author,
            "N": N,
            "P": P,
            "nodes": P,
            "repetitions": len(group),
            "median_total_s": st.median(times),
            "min_total_s": min(times),
            "max_total_s": max(times),
            "spread_s": max(times) - min(times),
            "median_comp_s": st.median(
                x["comp_s"] for x in group
            ),
            "median_comm_s": st.median(
                x["comm_s"] for x in group
            )
        })

assert len(raw) == 12
assert len(summary) == 4

save("raw_measurements.csv", raw)
save("performance_summary.csv", summary)

# Network characterization

datasets = {
    "Lea-Karl": "lea_karl_final_quick_20261130T163504Z",
    "Lea-Lynn": "lea_lynn_quick_20261130T162444Z",
    "Karl-Lynn": "karl_lynn_quick_20261130T162952Z"
}

expected = {2**i for i in range(3, 21)}

raw = []
summary = []

for pair, name in datasets.items():

    rows = load(results / "network" / name / "run1.csv")

    assert len(rows) == 18
    assert {int(x["bytes"]) for x in rows} == expected

    for x in rows:
        m = int(x["bytes"])
        reps = int(x["repetitions"])
        rtt = float(x["roundtrip_seconds"])
        one = float(x["oneway_seconds"])

        assert reps > 0
        assert math.isfinite(one) and one > 0
        assert math.isclose(rtt, 2*one, rel_tol=1e-8)

        raw.append({
            "contributor": author,
            "pair": pair,
            "bytes": m,
            "repetitions": reps,
            "roundtrip_seconds": rtt,
            "oneway_seconds": one
        })

    small = [
        float(x["oneway_seconds"])
        for x in rows if int(x["bytes"]) <= 256
    ]

    large = [
        (int(x["bytes"]), float(x["oneway_seconds"]))
        for x in rows if int(x["bytes"]) >= 131072
    ]

    ts = st.median(small)
    X, Y = zip(*large)

    tw, intercept = st.linear_regression(X, Y)

    assert tw > 0

    predicted = [intercept + tw*m for m in X]

    ss_res = sum(
        (y-p)**2 for y,p in zip(Y, predicted)
    )

    ss_tot = sum((y-st.mean(Y))**2 for y in Y)

    summary.append({
        "contributor": author,
        "pair": pair,
        "dataset": name,
        "measurements": len(rows),
        "ts_us": ts*1e6,
        "tw_s_per_byte": tw,
        "bandwidth_MB_s": 1/tw/1e6,
        "large_fit_intercept_us": intercept*1e6,
        "r_squared": 1-ss_res/ss_tot
    })

assert len(raw) == 54
assert len(summary) == 3

save("final_network_raw.csv", raw)
save("final_network_summary.csv", summary)

print("Performance measurements: 12/12")
print("Network measurements: 54/54")
print("FINAL ANALYSIS REPRODUCED")
