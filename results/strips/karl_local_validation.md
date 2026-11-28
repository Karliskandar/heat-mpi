# Karl — 1D MPI Strip Correctness Validation

Date: 2026-11-28
Machine: heat-karl
Source Git commit: 9df98bc
Environment: Ubuntu Server 24.04, OpenMPI
Execution: Local MPI processes on one VM

## Smoke Test

Cases: 2
N: 8
P: 1, 2
r: 0.2
Steps: 1

Result: 2/2 PASS
Evidence: karl_local_smoke_test.txt

## Full Correctness Test

Cases: 1, 2, V
N: 5, 8, 16, 17
P: 1, 2, 3, 4
r: 0.2
Steps: 10

MPI option: --oversubscribe
Reference: build/heat_serial
Candidate: build/heat_strips
Comparison: Bit-for-bit binary equality

Result: 48/48 PASS
Exit code: 0
Evidence: karl_local_full_correctness.txt

## Conclusion

The MPI 1D strip solver reproduced the serial
solver's binary output for all 48 configurations.

All tests were performed locally on heat-karl.
Distributed correctness across multiple VMs
must be validated separately.

These are correctness tests, not performance
benchmarks.
