# Heat MPI — Experimental Results

This directory contains the experimental evidence for
our Parallel Programming heat diffusion project.

## Directory Structure

### background_tasks/
Mathematical background experiments, including
roundoff, stability, convergence and derivative tests.

### serial/
Serial heat solver verification, regression tests,
CLI tests, numerical convergence, stability,
reference binaries and timing measurements.

### cluster/
Three-VM MPI launch verification, network tests,
SSH/Tailscale validation and ping-pong benchmarks.

### strips/
MPI 1D strip decomposition correctness tests,
halo-exchange verification and distributed runs.

### blocks/
MPI 2D block decomposition correctness tests
and distributed runs.

### performance/
Strong scaling, weak scaling, speedup, efficiency,
computation time and communication time.

## Team Guidelines

1. Save evidence in the appropriate directory.
2. Use descriptive filenames containing N, P, and
   the experiment type when applicable.
3. Do not overwrite another teammate's evidence.
4. Record the command, configuration, result,
   PASS/FAIL status and Git commit where possible.
5. Each teammate should develop on a separate branch.
6. Merge verified changes into main through a PR.
7. Do not commit large temporary binaries, build
   directories, SSH keys or private configuration.
8. Synchronize code versions across the VMs before
   running distributed MPI experiments.

## Existing Evidence

Previously collected evidence was reorganized
without intentionally removing historical results.

Validation of the reorganization includes:
- Serial regression tests
- Convergence plotting
- Stability plotting
- C++ stability generator

Historical experiment details are documented in
docs/experiment_log.md.
