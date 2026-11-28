"""Fit the one-way MPI message model to a measured CSV; no synthetic results."""
import argparse
import csv
import numpy as np

p = argparse.ArgumentParser()
p.add_argument('csv_file')
p.add_argument('--small-max', type=int, default=256)
p.add_argument('--large-min', type=int, default=1024*1024)
a = p.parse_args()
with open(a.csv_file, newline='') as f:
    rows = list(csv.DictReader(f))
x = np.array([float(row['bytes']) for row in rows])
y = np.array([float(row['oneway_seconds']) for row in rows])
if not len(x) or not np.all(np.isfinite(y)) or np.any(y <= 0):
    p.error('Missing or invalid measured timings')
small = x <= a.small_max
large = x >= a.large_min
if not small.any() or np.unique(x[large]).size < 2:
    p.error('Need small-message samples and at least two distinct large sizes')
ts = float(np.median(y[small]))
# Fit slope over large messages with an intercept; report that intercept separately.
tw, intercept = np.polyfit(x[large], y[large], 1)
if tw <= 0:
    p.error('Non-positive fitted slope; rerun or inspect noisy measurements')
print(f'ts_us={ts*1e6:.6g} tw_s_per_byte={tw:.6g} bandwidth_MB_s={1/tw/1e6:.6g} large_fit_intercept_us={intercept*1e6:.6g}')
