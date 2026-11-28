#!/usr/bin/env python3
"""Performance model for the 2D heat solver: strips vs 2D blocks (see docs/member3_performance_model.md).
Usage: python3 scripts/model_predict.py --ts SECONDS --tw SECONDS_PER_BYTE --tc SECONDS_PER_POINT
           [--Ps 4 8] [--Ns 512 2048 8192] [--csv out.csv] [--label text]"""
import argparse
import csv
import math

p = argparse.ArgumentParser()
p.add_argument("--ts", type=float, required=True, help="message latency in seconds")
p.add_argument("--tw", type=float, required=True, help="time per byte in seconds")
p.add_argument("--tc", type=float, required=True, help="time per grid-point update in seconds")
p.add_argument("--Ps", type=int, nargs="+", default=[4, 8])
p.add_argument("--Ns", type=int, nargs="+", default=[512, 2048, 8192])
p.add_argument("--csv", default=None)
p.add_argument("--label", default="model")
a = p.parse_args()


def layout(P):
    """Near-square process grid (py, px) with py >= px, like MPI_Dims_create."""
    px = max(d for d in range(1, math.isqrt(P) + 1) if P % d == 0)
    return P // px, px


def comm(py, px, N):
    nx = (N - 1) / px  # values in a row message
    ny = (N - 1) / py  # values in a column message
    t = 0.0
    if py > 1:
        t += 2 * (a.ts + 8 * nx * a.tw)
    if px > 1:
        t += 2 * (a.ts + 8 * ny * a.tw)
    return t


def step(kind, P, N):
    py, px = (P, 1) if kind == "strips" else layout(P)
    t_comp = a.tc * (N - 1) ** 2 / P
    t_comm = comm(py, px, N)
    return py, px, t_comp, t_comm


def crossover(P):
    N = 8.0
    while N < 5e7:
        s, b = step("strips", P, int(N)), step("blocks", P, int(N))
        if b[2] + b[3] < s[2] + s[3]:
            return int(N)
        N *= 1.01
    return None


rows = []
print(f"{a.label}: ts={a.ts:g} s, tw={a.tw:g} s/byte, tc={a.tc:g} s/point")
print(f"{'kind':7} {'P':>3} {'N':>6} {'py':>3} {'px':>3} {'t_comp':>10} {'t_comm':>10} {'t_step':>10} {'speedup':>8} {'eff':>6} {'comm%':>6}")
for N in a.Ns:
    for P in a.Ps:
        t1 = a.tc * (N - 1) ** 2
        for kind in ("strips", "blocks"):
            py, px, t_comp, t_comm = step(kind, P, N)
            t = t_comp + t_comm
            s = t1 / t
            row = {"label": a.label, "kind": kind, "P": P, "N": N, "py": py, "px": px,
                   "t_comp": t_comp, "t_comm": t_comm, "t_step": t, "speedup": s,
                   "efficiency": s / P, "comm_share": t_comm / t}
            rows.append(row)
            print(f"{kind:7} {P:>3} {N:>6} {py:>3} {px:>3} {t_comp:>10.3e} {t_comm:>10.3e} {t:>10.3e} {s:>8.2f} {s / P:>6.2f} {100 * t_comm / t:>6.1f}")
print()
for P in a.Ps:
    n_star = crossover(P)
    print(f"P={P}: blocks are predicted faster than strips for N >= {n_star}" if n_star
          else f"P={P}: strips predicted faster for every N tried")
if a.csv:
    with open(a.csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", a.csv)
    