# Heat MPI — Shared Testing Tracker

Last audit: 2026-11-28
Reference main commit: 74ced99

## Status definitions

- DONE: evidence inspected and available on main
- REVIEW: evidence exists on another branch or needs verification
- TODO: required evidence not yet confirmed
- REPORTED: teammate reports success; evidence location pending

## Part 0 — Cluster and Network

| Test | Owner | Status |
|---|---|---|
| Three-VM MPI launcher | Team | DONE |
| Three-VM MPI Hello World | Lynn | REVIEW |
| Local WSL ping-pong baseline | Lea | DONE |
| Local ping-pong on each VM | Each owner | TODO |
| Karl-Lea inter-VM ping-pong | Karl/Lea | REPORTED — one 8 B to 1 MiB optimized sweep completed by Lea; CSV and fit pending upload |
| Karl-Lynn inter-VM ping-pong | Team | TODO |
| Lea-Lynn inter-VM ping-pong | Team | TODO |

## Part 1 — Serial and Numerical

| Test | Owner | Status |
|---|---|---|
| Serial regression tests | Karl | DONE |
| Stability experiment | Karl | DONE |
| Convergence study | Karl | DONE |
| Background numerical tasks | Karl | DONE |

## Part 2 — 1D Strips

| Test | Owner | Status |
|---|---|---|
| Local WSL 48/48 | Lea | DONE |
| Independent Ubuntu 48/48 | Karl | DONE |
| Three-VM distributed 6/6 | Lea | DONE |
| Other distributed P=2,4 cases | Karl/Lea | REVIEW — check existing two-machine results before rerunning |
| Distributed N=128 test | Lea | REPORTED — two-machine validation; command and correctness evidence pending |

## Part 3 — 2D Blocks

| Test | Owner | Status |
|---|---|---|
| Implementation | Lynn | REVIEW |
| Local 60-case correctness | Lynn | REVIEW |
| Independent correctness | Karl | TODO |
| Multi-VM numerical correctness | Karl/Lynn | TODO |

## Part 4 — Performance

| Test | Owner | Status |
|---|---|---|
| Local heat-lynn baseline | Lynn | REVIEW |
| Local strong scaling | Lynn | REVIEW |
| Local weak scaling | Lynn | REVIEW |
| Final multi-VM scaling | Lynn/Team | PARTIAL — Lea has two-machine pilots; final controlled two-/three-VM measurements pending |
| Final communication model | Lynn/Lea | PARTIAL — preliminary network parameters shared; final controlled measurements pending |

## Lea — Additional Performance Evidence (2026-11-28)

These experiments were reported by Lea as completed but are not yet
integrated into main. Do not repeat them before reviewing the raw data.

| Experiment | Status | Details |
|---|---|---|
| Local N=128 pilots | REPORTED | Six measurements, P=1 and 2 |
| Local MPI scheduling diagnostics | REPORTED | Preliminary scaling and process-scheduling analysis |
| Controlled local strong scaling | REPORTED | 24 measurements: N=512,1024; P=1,2,4,8; three repetitions each |
| Local strong-scaling analysis | REPORTED | Raw CSV, medians, speedup and efficiency saved locally |
| N=512 scaling result | REPORTED | Best local P=4; speedup 3.13 |
| N=1024 scaling result | REPORTED | Best local P=8; speedup 3.62 |
| Two-machine N=128 | REPORTED | Four performance measurements |
| Two-machine N=512 and N=1024 | REPORTED | Preliminary performance pilots |
| Karl-Lea network sweep | REPORTED | One optimized sweep, 8 B to 1 MiB; preliminary ts, tw and bandwidth |

### Next actions for Lea

1. Push the existing raw CSVs, timing summaries and benchmark configurations.
2. Share the strong-scaling dataset with Lynn for final analysis.
3. Upload the existing Karl-Lea ping-pong CSV and fitted parameters.
4. Document hostname/rank placement, source revision, repetitions and network condition.
5. Complete only missing controlled network and distributed measurements.

### Coordination note

Lynn already has local 2D correctness and performance evidence on
the mpi-blocks feature branch. Review that branch before repeating
any of her experiments.

## Final Submission

| Deliverable | Owner | Status |
|---|---|---|
| Complete LLM logs | Each member | TODO |
| Final report | Team | TODO |
| Three-VM demonstration | Team | TODO |

## Testing Rules

1. Check existing evidence before repeating a test.
2. Use one primary owner per experiment.
3. Record hostnames, N, P, case, steps, source commit,
   MPI placement, network type and run command.
4. Preserve raw outputs and mark PASS/FAIL clearly.
5. Do not treat local results as distributed evidence.
6. Merge verified evidence through Pull Requests.
7. Update this tracker when a requirement is verified.
