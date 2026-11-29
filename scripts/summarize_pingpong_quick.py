from pathlib import Path
import csv
import math
import numpy as np

root = Path(__file__).resolve().parents[1]
base = root / "results/network/lea_pingpong_quick"

expected = {2**i for i in range(3, 21)}

datasets = [
    ("local", base / "local/run1.csv"),
    ("local", base / "local/run2.csv"),
    ("local", base / "local/run3.csv"),
    ("distributed", base / "distributed/lea_karl_runA.csv"),
    ("distributed", base / "distributed/lea_karl_runB.csv"),
]

summary = []

for environment, path in datasets:

    with path.open() as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 18, path

    assert {int(r["bytes"]) for r in rows} == expected, path

    assert all(
        int(r["repetitions"]) > 0
        and math.isfinite(float(r["oneway_seconds"]))
        and float(r["oneway_seconds"]) > 0
        and math.isclose(
            float(r["roundtrip_seconds"]),
            2 * float(r["oneway_seconds"]),
            rel_tol=1e-8
        )
        for r in rows
    ), path

    x = np.array([float(r["bytes"]) for r in rows])
    y = np.array([float(r["oneway_seconds"]) for r in rows])

    small = x <= 256
    large = x >= 131072

    ts = float(np.median(y[small]))
    tw, intercept = np.polyfit(x[large], y[large], 1)

    assert tw > 0, path

    predicted = intercept + tw * x[large]

    ss_res = np.sum((y[large] - predicted)**2)
    ss_tot = np.sum((y[large] - np.mean(y[large]))**2)

    r2 = 1 - ss_res / ss_tot

    summary.append({
        "contributor": "Member 2 - Lea",
        "environment": environment,
        "dataset": path.relative_to(base).as_posix(),
        "measurements": len(rows),
        "small_samples": int(sum(small)),
        "large_samples": int(sum(large)),
        "ts_us": ts * 1e6,
        "tw_s_per_byte": tw,
        "bandwidth_MB_s": 1 / tw / 1e6,
        "large_fit_intercept_us": intercept * 1e6,
        "r_squared": r2,
        "negative_fitted_times": int(sum(predicted < 0)),
    })

    print(
        f"{environment:12s} {path.name:24s} "
        f"ts={ts*1e6:.6f} us | "
        f"B={1/tw/1e6:.6f} MB/s | "
        f"R2={r2:.6f}"
    )

output = base / "network_summary.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(summary[0]),
        lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(summary)

print("Complete datasets:", len(summary))
print("Complete measurements:", sum(r["measurements"] for r in summary))
print("Interrupted dataset excluded from fitting.")
print("Generated:", output.relative_to(root))
