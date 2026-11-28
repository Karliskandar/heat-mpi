#!/usr/bin/env python3
"""Run a heat solver repeatedly, keep the raw output, write median timings to a CSV.

Examples:
  python3 scripts/run_bench.py --serial --exe build/heat_serial --label serial \
      --Ns 256 512 --steps 200 --out results/performance/x.csv --raw results/performance/x_raw.txt
  python3 scripts/run_bench.py --exe build/heat_blocks --label blocks \
      --Ns 256 512 --Ps 1 2 4 --steps 200 --out results/performance/x.csv --raw results/performance/x_raw.txt
Rows are appended if the CSV already exists. Add --mpi-args "--hostfile ~/hosts ..." for multi-VM runs.
"""
import argparse
import csv
import os
import shlex
import statistics
import subprocess
import sys
from datetime import datetime

p = argparse.ArgumentParser()
p.add_argument("--exe", required=True)
p.add_argument("--label", required=True, help="name written in the CSV, e.g. serial / blocks / strips")
p.add_argument("--Ns", type=int, nargs="+", required=True)
p.add_argument("--Ps", type=int, nargs="+", default=[1])
p.add_argument("--steps", type=int, default=200)
p.add_argument("--r", type=float, default=0.2)
p.add_argument("--case", default="1")
p.add_argument("--repeats", type=int, default=3)
p.add_argument("--serial", action="store_true", help="run the executable directly, without mpirun")
p.add_argument("--mpi-args", default="", help="extra mpirun arguments, as one quoted string")
p.add_argument("--out", required=True)
p.add_argument("--raw", required=True)
a = p.parse_args()


def parse_summary(text):
    for line in text.splitlines():
        if line.startswith("decomp="):
            return dict(tok.split("=", 1) for tok in line.split())
    raise ValueError("no summary line in output:\n" + text)


fields = ["label", "P", "N", "steps", "repeats", "t_total", "t_comp", "t_comm",
          "comm_share", "time_per_step", "py", "px", "when"]
new_file = not os.path.exists(a.out)
with open(a.out, "a", newline="") as fcsv, open(a.raw, "a") as fraw:
    writer = csv.DictWriter(fcsv, fieldnames=fields)
    if new_file:
        writer.writeheader()
    for N in a.Ns:
        for P in ([1] if a.serial else a.Ps):
            totals, comps, comms, last = [], [], [], {}
            for k in range(a.repeats):
                cmd = [a.exe, "--case", a.case, "--N", str(N), "--r", str(a.r), "--steps", str(a.steps)]
                if not a.serial:
                    cmd = ["mpirun"] + shlex.split(a.mpi_args) + ["-np", str(P)] + cmd
                res = subprocess.run(cmd, capture_output=True, text=True)
                fraw.write(f"### {' '.join(cmd)}  (repeat {k + 1}, {datetime.now().isoformat(timespec='seconds')})\n")
                fraw.write(res.stdout + res.stderr + "\n")
                fraw.flush()
                if res.returncode != 0:
                    sys.exit(f"run failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr}")
                d = parse_summary(res.stdout)
                comp, comm = float(d["t_comp"]), float(d["t_comm"])
                totals.append(float(d.get("t_total", comp + comm)))
                comps.append(comp)
                comms.append(comm)
                last = d
            t_total, t_comp, t_comm = (statistics.median(x) for x in (totals, comps, comms))
            row = {"label": a.label, "P": P, "N": N, "steps": a.steps, "repeats": a.repeats,
                   "t_total": t_total, "t_comp": t_comp, "t_comm": t_comm,
                   "comm_share": t_comm / t_total if t_total > 0 else 0.0,
                   "time_per_step": t_total / a.steps,
                   "py": last.get("py", ""), "px": last.get("px", ""),
                   "when": datetime.now().isoformat(timespec="seconds")}
            writer.writerow(row)
            fcsv.flush()
            print(f"{a.label} N={N} P={P}: total={t_total:.6g}s comp={t_comp:.6g}s "
                  f"comm={t_comm:.6g}s share={row['comm_share']:.2f}")