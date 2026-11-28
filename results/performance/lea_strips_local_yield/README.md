# Member 2 — Local 1D MPI Strong Scaling

## Contributor

Lea Matta — Member 2

Experiment date: 2026-11-28

## Environment

- Hostname: heat-lea
- Host CPU: Intel Core Ultra 9 275HX
- Architecture: x86-64
- Virtualization: Oracle VirtualBox
- Guest OS: Ubuntu Server 24.04.5 LTS
- Allocated vCPUs: 8
- Allocated RAM: 6 GB
- Open MPI: 4.1.6
- GCC: 13.3.0
- CMake: 3.28.3
- Compiler flag: -ffp-contract=off
- Build type: Release
- Execution: single VM, local MPI processes

## Experimental configuration

- Decomposition: 1D strips
- Case: 2
- N: 512, 1024
- P: 1, 2, 4, 8
- r: 0.2
- Steps: 50
- Repetitions: 3 per configuration
- Total measurements: 24

## Execution command

    mpirun -np P \
      --bind-to none \
      --mca mpi_yield_when_idle 1 \
      ./build/heat_strips \
      --case 2 --N N --r 0.2 --steps 50 \
      --decomp strips

## Scheduling observation

An earlier P=8 experiment stalled under the
default MPI scheduling configuration.

Enabling mpi_yield_when_idle allowed the
diagnostic experiment and all 24 subsequent
measurements to complete.

All measurements in this dataset use the same
MPI yielding configuration.

The exact root cause of the earlier stall
has not been conclusively established.

## Performance metrics

T(P) = median execution time of three runs.

Speedup:

    S(P) = T(1) / T(P)

Parallel efficiency:

    E(P) = S(P) / P

The baseline is the single-process MPI solver,
not the dedicated serial implementation.

## Preliminary findings

N=512:
- Best tested process count: P=4
- Speedup: approximately 3.13
- Efficiency: approximately 78.17%

N=1024:
- Best tested process count: P=8
- Speedup: approximately 3.62
- Efficiency: approximately 45.29%

For the smaller problem, increasing the process
count from four to eight increases execution time.

For the larger problem, eight processes provide
the fastest measured execution time.

## Limitations

- These are single-VM measurements.
- These are not inter-machine scaling results.
- Three repetitions provide preliminary estimates.
- Computation and communication timings may be
  independent maxima across MPI ranks.
- The exact source snapshot must be verified
  against the repository before final comparison.
- Final strip/block comparisons require matched
  experimental configurations.

## Evidence

- 24 original timing logs
- raw_measurements.csv
- strong_scaling_summary.csv

The measurements were executed by Member 2
and are available to Member 3 for the final
comparative performance analysis.
