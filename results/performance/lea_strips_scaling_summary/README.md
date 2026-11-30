# Member 2 - Distributed 1D MPI Scaling

## Experimental methodology

- Solver: 1D strip decomposition of the 2D heat equation.
- Case: 2.
- Stability parameter: r = 0.2.
- Iterations: 50.
- Three repetitions per configuration.
- Statistical estimator: median.
- Distributed transport: MPI TCP over Tailscale.
- Distributed placement: one MPI process per machine.

## Strong scaling

Grid sizes: N = 512 and N = 1024.

Process counts: P = 1, 2 and 3.

The baseline is the single-process MPI strip solver
executed locally on heat-lea.

Speedup:

    S(P) = T(1) / T(P)

Parallel efficiency:

    E(P) = 100 * S(P) / P

## Weak scaling

Configurations:

- P=1, N=257
- P=2, N=363
- P=3, N=444

The grid size increases approximately with sqrt(P),
maintaining approximately constant work per process.

Weak scaling efficiency:

    Eweak(P) = 100 * T(1,N1) / T(P,NP)

The number of iterations is fixed, rather than the
physical simulation end time.

## Findings

Distributed execution is considerably slower than
the single-process local baseline for the tested
workloads and network conditions.

The measured communication times dominate the
distributed execution times.

For N=1024, increasing from two to three machines
slightly reduces median execution time, although
the resulting speedup remains below one.

Local strong scaling experiments demonstrate that
the strip implementation can achieve useful speedup
without inter-machine communication.

The placement experiments further demonstrate the
importance of MPI process placement.

## Limitations

- The cluster contains heterogeneous virtual machines.
- Network conditions may vary between repetitions.
- Local and distributed transport mechanisms differ.
- Only three repetitions were used per configuration.
- The measurements were not collected during the
  professor's requested shared-hotspot demonstration.
- Computation and communication timings may represent
  independent maxima across MPI ranks and should not
  automatically be treated as additive components.
- The final communication model requires independently
  validated inter-machine latency and bandwidth data.

## Evidence

- raw_measurements.csv: 27 measurements.
- distributed_strong_scaling.csv: 6 configurations.
- distributed_weak_scaling.csv: 3 configurations.
- Six generated performance figures.

## Reproduction

From the repository root:

    python3 scripts/summarize_strips_scaling.py
    python3 scripts/plot_strips_scaling.py

The measurements and analysis were performed by
Member 2 and are provided for the final comparative
analysis of 1D strips and 2D blocks.
