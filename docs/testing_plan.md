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
| Karl-Lea inter-VM ping-pong | Karl/Lea | TODO |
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
| Other distributed P=2,4 cases | Karl/Lea | REVIEW |
| Distributed N=128 test | Lea | REPORTED |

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
| Final multi-VM scaling | Lynn/Team | TODO |
| Final communication model | Lynn/Lea | TODO |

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
