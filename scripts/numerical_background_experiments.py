#!/usr/bin/env python3
"""Reproduce numerical evidence for the 25 mandatory heat-equation background tasks.

Usage (Ubuntu project root):
    python3 scripts/numerical_background_experiments.py

Produces selected plots under results/background_tasks/. Requires NumPy and Matplotlib.
Task 6.7 and Task 7.2 curves contain the student's RECORDED results from their
previous verified C++ experiments; they are not new parallel/cluster measurements.
"""
from pathlib import Path
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "results" / "background_tasks"
# If this script is run directly from Downloads rather than scripts/ in the repo,
# the output folder is still created relative to its parent.
OUT.mkdir(parents=True, exist_ok=True)

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(OUT / filename, dpi=180)
    plt.close()
    print(f"  Saved {OUT / filename}")

print("Task 3.2(c) -- second-derivative accuracy")
exact_second = -math.sin(1.0)
def d2(h):
    return (math.sin(1.0+h) - 2*math.sin(1.0) + math.sin(1.0-h))/(h*h)
last=None
for h in [0.1, 0.05, 0.025, 0.0125]:
    error=abs(d2(h)-exact_second)
    ratio=(last/error) if last is not None else None
    print(f"  h={h:.4g}, error={error:.10g}, ratio={ratio}")
    last=error

print("Task 3.5 -- round-off experiment")
hs=10.0**(-np.arange(1,11,dtype=float))
errors=np.array([abs(d2(float(h))-exact_second) for h in hs])
for h,e in zip(hs, errors):
    print(f"  h={h:.0e}, absolute_error={e:.10g}")
fig,ax=plt.subplots(figsize=(7,4.4))
ax.loglog(hs, errors, "o-", label="Measured error")
ax.loglog(hs, abs(math.sin(1.0))*hs**2/12, "k--", label="Leading truncation term")
ax.set(xlabel="Increment h", ylabel="Absolute error", title="Task 3.5 - Round-off versus truncation")
ax.grid(True,which="both",alpha=0.3)
ax.legend()
save_plot("task3_5_roundoff.png")

print("Task 4.1 -- forward/backward Euler, lambda=50, u(0)=1, T=1")
lam=50.0
for n in [24,25,26]:
    dt=1/n
    forward=(1-lam*dt)**n
    backward=(1+lam*dt)**(-n)
    print(f"  n={n}, dt={dt:.9g}, FE={forward:.9g}, BE={backward:.9g}")
print("Task 4.1(c) -- stable first-order convergence")
prev=None
for n in [3200,6400,12800,25600,51200,102400]:
    error=abs((1-lam/n)**n-math.exp(-lam))
    ratio=prev/error if prev is not None else None
    print(f"  n={n}, dt={1/n:.9g}, error={error:.12g}, ratio={ratio}")
    prev=error
fig,ax=plt.subplots(figsize=(7,4.4))
for n in [20,25,30,50,100]:
    indices=np.arange(n+1)
    magnitudes=np.maximum(np.abs((1-lam/n)**indices),1e-25)
    ax.semilogy(indices/n, magnitudes, label=f"FE dt={1/n:.3g}")
times=np.linspace(0,1,400)
ax.semilogy(times,np.exp(-lam*times),"k--",label="Exact")
ax.set(xlabel="Time t",ylabel="|u(t)| (log scale)",title="Task 4.1 - Forward Euler stability")
ax.grid(True,which="both",alpha=.3)
ax.legend(fontsize=8,ncol=2)
save_plot("task4_1_euler_stability.png")

# These are from the student's previously recorded C++ experiments, NOT fresh runs.
print("Task 6.7 -- plotting previously recorded C++ stability values")
steps=np.arange(0,301,25)
stable=np.array([1,.970317,.941517,.913569,.886454,.86014,.834611,.809836,.7858,.762474,.739844,.717882,.696575])
unstable=np.array([1,.968845,.938799,.909624,.894904,1.00194,2.44383,18.2946,189.886,2041.42,21992.5,236522,2.53913e6])
fig,ax=plt.subplots(figsize=(7,4.4))
ax.semilogy(steps,stable,"o-",label="stable r=0.25")
ax.semilogy(steps,unstable,"o-",label="unstable r=0.2625")
ax.set(xlabel="Step",ylabel="Max |temperature|",title="Task 6.7 - Observed instability")
ax.grid(True,which="both",alpha=.3)
ax.legend()
save_plot("task6_7_growth.png")

print("Task 7.2 -- plotting previously recorded C++ convergence values")
N=np.array([16,32,64,128,256])
h=1/N
l2=np.array([.000831685,.000207091,.0000517212,.0000129271,.00000323157])
fig,ax=plt.subplots(figsize=(7,4.4))
ax.loglog(h,l2,"o-",label="Recorded discrete L2 error")
ax.loglog(h,l2[0]*(h/h[0])**2,"k--",label="Reference h^2")
ax.set(xlabel="Grid spacing h",ylabel="Discrete L2 error",title="Task 7.2 - Recorded convergence")
ax.grid(True,which="both",alpha=.3)
ax.legend()
save_plot("task7_2_convergence.png")
print("Completed. The 6.7 and 7.2 data remain independently recorded C++ results.")
