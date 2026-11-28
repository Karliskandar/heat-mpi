# Member 2 — Local validation and network baseline

**Date:** 2026-11-27
**Base revision:** `df5d693`
**Scope:** Parts 0 and 2 — cluster communication tools and 1D strip decomposition.

## Environment

Windows host with Intel Core Ultra 9 275HX (24 physical cores / 24 logical processors, approximately 32 GB host RAM). Local tests ran in Ubuntu 24.04.5 LTS under WSL2, with Open MPI 4.1.6, GCC 13.3.0, CMake 3.28.3 and Python 3.12.3. This is a single-host development environment, not the final three-VM cluster.

## Implementation and design decisions

- Distribute the `N-1` interior rows using quotient/remainder partitioning. Store two ghost rows per rank and preserve the physical boundaries.
- Exchange contiguous halo rows using `MPI_Sendrecv`; use `MPI_PROC_NULL` at physical boundaries. Reconstruct the field at the root using `MPI_Gatherv` when output is requested.
- Preserve the serial solver's arithmetic order and output format for exact field comparison. Collect maximum timings across ranks for computation, communication and total time.
- Measure pairwise communication using repeated MPI ping-pong sweeps. Use half round-trip time as the one-way estimate; estimate small-message latency and large-message inverse bandwidth separately.

## Validation evidence

| Check | Observed result | Evidence |
|---|---|---|
| CMake build | All five targets built | Student terminal output |
| MPI Hello World | Four local ranks executed | Student terminal output |
| Serial regression | 5/5 checks passed | `results/member2/serial_regression_wsl.txt` |
| MPI strip correctness | 48/48 exact binary comparisons passed | `results/member2/mpi_correctness_wsl.txt` |
| Halo indexing | N=8, P=3; ownership 3/2/2 rows | `results/member2/halo_debug_wsl.txt` |
| Prior MPI-free emulation | 102 cases passed (not actual MPI) | `results/member2/local_validation.txt` |

The real MPI test matrix covers Cases 1, 2 and V; N=5, 8, 16 and 17; P=1, 2, 3 and 4. An initial attempt to capture the test log was interrupted by Ctrl+C; the test suite was rerun with unbuffered Python output and passed in full. No failed solver assertion was shown in the interrupted run.

## Local communication measurements

| Sweep | Small-message latency (µs) | Large-message fitted bandwidth (MB/s) | Large-message fit intercept (µs) |
|---|---:|---:|---:|
| 1 | 0.221960 | 12841.3 | -91.6537 |
| 2 | 0.229984 | 13410.2 | -83.1376 |
| 3 | 0.229457 | 13595.7 | -82.6263 |
| Median | 0.229457 | 13410.2 | -83.1376 |

Raw CSV, placement and fit files are under `results/network/` with prefix `member2_wsl_20261127T115640Z`. The two ranks ran on the same host; the fitted bandwidth is not an internet or Tailscale measurement. Negative large-message fit intercepts limit interpretation of a single affine model; retain all raw samples and report the small-message latency and large-message slope separately.

## Remaining validation

Dedicated Ubuntu Server VMs, Tailscale and passwordless SSH, three-node rank placement, inter-VM measurements, distributed correctness, and integration with the 2D solver remain outstanding. The serial timing interface should be coordinated with Member 1 before scaling analysis. Full AI transcripts must be preserved separately in accordance with `AGENTS.md`; this technical report is not a substitute for them.

The implementation was AI-assisted; the student executed the local compilation, MPI correctness checks and network measurements. Results in this report are transcribed from the student's terminal screenshots; retain the original machine-generated evidence as the primary record.
