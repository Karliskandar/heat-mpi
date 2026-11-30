# Serial Baseline - Member 2 (Lea)

## Environment

Ubuntu VM: heat-lea.

## Methodology

- Serial heat equation solver.
- Case 2.
- N = 512, 1024, 2048.
- P = 1.
- r = 0.2.
- 50 iterations.
- Three repetitions per configuration.
- Median computation time as estimator.

## Findings

All nine measurements completed successfully.

| N | Median computation time (s) |
|---|---:|
| 512 | 0.023107801 |
| 1024 | 0.093715961 |
| 2048 | 0.388836473 |

Doubling N approximately quadruples computation time,
consistent with quadratic spatial complexity for a fixed
number of iterations.

## Evidence

- Raw solver outputs.
- Standard error logs.
- Experiment status.
- Environment information.
- Source and executable hashes.
- Original execution script.
- Reproducible statistical summary.

## Reproduction of analysis

Run from this directory:

    python3 summarize_serial.py

The archived execution script was originally run from
the heat-strips-validation environment.

## Limitations

N=4096 and N=8192 were deliberately omitted from this
serial batch following recurrent VM kernel lockups
during earlier experiments.

No missing measurements were fabricated.

The serial baseline measures computation time.
Comparisons against MPI total runtime must distinguish
computation-only timing from total execution timing.

These Case 2 measurements are not identical workloads
to Lynn's Case 1 serial baseline experiments.
