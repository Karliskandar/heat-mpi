# Karl — Independent 2D MPI Correctness Validation

Date: 2026-11-28
Host: heat-karl
Architecture: x86-64
Environment: Ubuntu Server, OpenMPI
Source commit: 12d2c06

## Purpose

Independently validate Lynn's merged 2D block solver
against Karl's serial reference on a different machine
and CPU architecture.

## Smoke test

Case: 2
N: 16
P: 4
r: 0.2
Steps: 10

Result: 1/1 PASS
Evidence: karl_local_smoke_test.txt

## Targeted correctness tests

Cases: 1, V
N: 8, 17
P: 2, 4, 6
r: 0.2
Steps: 10

Result: 12/12 PASS
Evidence: karl_local_targeted_correctness.txt

## Methodology

- Reference executable: build/heat_serial
- Candidate executable: build/heat_blocks
- Decomposition: blocks
- MPI execution: local processes on heat-karl
- MPI option: --oversubscribe
- Comparison: exact binary output equality

## Conclusion

All 13 independent local tests passed.

This confirms the integrated 2D implementation
reproduces the serial solver for the tested
configurations on heat-karl.

Multi-machine 2D numerical correctness and
performance remain separate experiments.
