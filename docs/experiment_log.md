# Heat MPI — Experiment Log

## Experiment 001 — Second-Derivative Verification

**Date:** 2026-11-20  
**Reference:** Numerical background, Task 3.2  
**Script:** `scripts/check_second_derivative.py`

**Objective:** Verify that the central finite-difference approximation of the second derivative is second-order accurate.

**Test function:** f(x) = sin(x), evaluated at x = 1.

**Method:** Compare the numerical second derivative with the exact value −sin(1), progressively halving the grid spacing.

**Results:** The absolute error decreases by approximately a factor of four whenever h is halved.

**Conclusion:** The experiment confirms the expected second-order convergence.

**Saved output:** `results/background_tasks/task3_2_second_derivative.txt`

---

## Experiment 002 — Serial Heat Solver, Case 1

**Date:** 2026-11-20  
**Reference:** Project specification, Part 1  
**Source code:** `src/heat_serial.cpp`

**Objective:** Verify the correctness of the five-point stencil over two time steps.

**Configuration:**

- Grid: N = 4 intervals (5 × 5 nodes)
- Thermal diffusivity: α = 1
- Stability parameter: r = 0.2
- Time step: Δt = 0.0125
- Number of steps: 2
- Initial interior temperature: 0
- Boundary temperatures: 1 on all four edges

**Compilation:**

`g++ -std=c++17 -O2 -ffp-contract=off src/heat_serial.cpp -o build/heat_serial`

**Results:**

| Step | Simulated time | Top-middle | Center |
|---|---|---|---|
| 1 | 0.0125 | 0.2 | 0 |
| 2 | 0.025 | 0.4 | 0.16 |

**Conclusion:** The numerical results agree with our manual calculations, and the hot boundary conditions remain fixed.

**Saved output:** `results/serial/serial_case1_N4_r0.2_steps2.txt`

**Status:** Passed.


---

## Experiment 003 — Serial Heat Solver, Case 2

**Date:** 2026-11-20  
**Reference:** Project specification, Part 1 — Case 2  
**Source code:** `src/heat_serial.cpp`

**Objective:** Verify the five-point heat diffusion scheme for a plate with hot top and bottom boundaries and cold left and right boundaries.

**Configuration:**

- Grid: N = 4 (5 × 5 nodes)
- Thermal diffusivity: α = 1
- Stability parameter: r = 0.2
- Time step: Δt = 0.0125
- Number of steps: 2
- Top and bottom boundaries: 1 (including corners)
- Left and right boundaries: 0 (excluding corners)
- Initial interior temperature: 0

**Compilation:**

`g++ -std=c++17 -O2 -ffp-contract=off src/heat_serial.cpp -o build/heat_serial`

**Results:**

| Step | Simulated time | Top-middle | Center |
|---|---|---|---|
| 1 | 0.0125 | 0.2 | 0 |
| 2 | 0.025 | 0.32 | 0.08 |

**Conclusion:** The simulation matches the expected numerical results. Hot and cold boundary conditions remain fixed, and heat propagates from the top and bottom toward the interior.

**Saved output:** `results/serial/serial_case2_N4_r0.2_steps2.txt`

**Status:** Passed.


---

## Experiment 004 — Configurable Grid Size and Case Selection

**Date:** 2026-11-20

**Objective:** Verify that the serial solver correctly accepts command-line arguments for the heating configuration and grid size.

**Implementation:** Added parsing and validation of `--case` and `--N`.

**Configuration:** α = 1, r = 0.2, 2 time steps.

**Results:**

| Case | N | Grid | Δt | Center after 2 steps |
|---|---|---|---|---|
| 1 | 4 | 5 × 5 | 0.0125 | 0.16 |
| 2 | 8 | 9 × 9 | 0.003125 | 0 |
| 1 | 16 | 17 × 17 | 0.00078125 | 0 |

**Observations:**

- The program accepts different values of N without recompilation.
- Boundary temperatures remain fixed.
- Larger grids have smaller time steps for the same r.
- Complete grids are displayed only when N ≤ 8.
- The simulation produces the expected results for all three configurations.

**Saved outputs:**
- `results/serial/cli_case1_N4.txt`
- `results/serial/cli_case2_N8.txt`
- `results/serial/cli_case1_N16.txt`

**Conclusion:** Command-line case selection and configurable grid size are working correctly.

**Status:** Passed.





---

## Experiment 005 — Configurable Stability Parameter and Time Steps

**Date:** 2026-11-20

**Objective:** Verify the command-line options `--r` and `--steps`, including stability validation.

**Configuration:** Case 2, N = 4, α = 1, two time steps.

| r | Δt | Final time | Center temperature | Result |
|---|---|---|---|---|
| 0.2 | 0.0125 | 0.025 | 0.08 | Passed |
| 0.1 | 0.00625 | 0.0125 | 0.02 | Passed |
| 0.4 | — | — | — | Correctly rejected |

**Observations:**

- Changing r changes the simulated time step.
- Both stable simulations match the expected numerical results.
- The program rejects r values above the stability limit of 0.25.
- The number of time steps can now be specified from the command line.

**Conclusion:** The serial solver correctly accepts and validates the new command-line parameters.

**Saved outputs:**
- `results/serial/cli_r0.2_steps2.txt`
- `results/serial/cli_r0.1_steps2.txt`
- `results/serial/cli_invalid_r0.4.txt`

**Status:** Passed.




---

## Experiment 006 — Initial Verification Case V

**Date:** 2026-11-23  
**Reference:** Project specification, Section 3; numerical background, Sections 1.8 and 7.2.

**Objective:** Verify the initial implementation of Case V using an exact analytical solution.

**Configuration:**

- Case: V
- Grid size: N = 4
- Stability parameter: r = 0.2
- Time steps: 1
- Final simulated time: 0.0125
- Boundary temperatures: 0 on all four edges
- Initial condition: u(x,y,0) = sin(πx)sin(πy)

**Results at the center:**

| Measurement | Value |
|---|---:|
| Numerical temperature | 0.765685 |
| Exact temperature | 0.781344 |
| Absolute difference | 0.015658 |

**Observations:** All boundary nodes remained at zero. The numerical temperatures were symmetric about both center lines, and the center temperature decreased as expected.

**Conclusion:** The initial Case V simulation passes basic numerical and boundary checks. The remaining verification work is to calculate full-grid error norms and demonstrate convergence as N increases.

**Saved output:** `results/serial/verification_V_N4_steps1.txt`

**Status:** Initial test passed; convergence study pending.



---

## Experiment 007 — Verification Error Norms

**Date:** 2026-11-23  
**Reference:** Numerical background, Chapter 7, Section 7.2.

**Objective:** Implement and validate the maximum error and discrete L2 error measurements for Verification Case V.

**Configuration:**

- Case: V
- Grid size: N = 4
- Stability parameter: r = 0.2
- Number of steps: 1
- Final simulated time: 0.0125

**Exact solution:**

u(x,y,t) = sin(πx) sin(πy) exp(−2π²t)

**Results:**

| Error metric | Computed value |
|---|---:|
| Maximum error (infinity norm) | 0.0156583 |
| Discrete L2 error | 0.00782915 |

**Observations:**

- The numerical error is calculated at every grid node.
- The maximum error agrees with the manually verified center-node error.
- The discrete L2 error is consistent with the expected weighted sum of squared errors.
- Boundary temperatures remain fixed at zero.

**Conclusion:** Error-norm calculations agree with the expected values. The implementation is ready for the grid-convergence study.

**Saved output:** `results/serial/verification_V_N4_errors.txt`

**Status:** Passed.



## Experiment 008 — Case V Convergence Study

**Date:** 2026-11-23

**Reference:** Numerical Methods for the Heat Equation, Task 7.2.

**Objective:** Verify second-order convergence of the serial 2D heat solver.

**Configuration:**
- Case: V
- Stability parameter: r = 0.2
- Final simulated time: T = 0.05
- Grid sizes: N = 16, 32, 64, 128, 256

**Results:**

| N | h | Steps | Infinity error | L2 error | Observed order |
|---|---|---|---|---|---|
| 16 | 0.0625 | 64 | 0.00166337 | 0.000831685 | — |
| 32 | 0.03125 | 256 | 0.000414182 | 0.000207091 | 2.0058 |
| 64 | 0.015625 | 1024 | 0.000103442 | 0.0000517212 | 2.0014 |
| 128 | 0.0078125 | 4096 | 0.0000258542 | 0.0000129271 | 2.0004 |
| 256 | 0.00390625 | 16384 | 0.00000646314 | 0.00000323157 | 2.0001 |

**Observations:**
- All simulations reached the same final physical time.
- Doubling N reduced the numerical errors by approximately a factor of four.
- The observed convergence order approaches 2 as the grid is refined.
- The convergence results are consistent with the theoretical second-order accuracy of the numerical method.

**Conclusion:** The serial heat solver passes the required Case V convergence study.

**Generated artifacts:**
- `results/serial/convergence_V_N16.txt` through `results/serial/convergence_V_N256.txt`
- `results/serial/convergence_V_table.csv`
- `results/serial/convergence_V_loglog.png`
- `scripts/plot_convergence.py`

**Status:** Passed.





## Experiment 009 — Binary Matrix Output

**Date:** 2026-11-23

**Objective:** Implement and validate binary output of the final temperature matrix.

**Configuration:**
- Case: V
- Grid size: N = 4
- Stability parameter: r = 0.2
- Steps: 1
- Final time: 0.0125

**Output format:**
- Raw binary
- IEEE-754 double precision
- Little-endian
- Row-major layout
- All boundary nodes included
- No header

**Results:**

| Measurement | Result |
|---|---|
| Expected file size | 200 bytes |
| Actual file size | 200 bytes |
| Number of values | 25 |
| Center temperature | 0.765685424949238 |
| Bottom-left boundary | 0.0 |
| Top-right boundary | 0.0 |

**Observations:**

The binary file was generated successfully and decoded using Python's `struct` module. The size and inspected values match the expected serial solution.

**Conclusion:** The serial solver supports the required binary output format. Full-field bitwise comparisons with MPI implementations remain pending.

**Output file:** `results/serial/test_V_N4.bin`

**Status:** Passed.




## Experiment 010 — Serial Computation Timing

**Date:** 2026-11-23

**Objective:** Measure the serial solver's computation time while excluding initialization, terminal output, error calculations and binary file writing.

**Implementation:**

- Used `std::chrono::steady_clock`.
- Started timing immediately before the time-stepping loop.
- Stopped timing immediately after the loop.
- Moved diagnostic printing outside the timed section.
- Preserved the existing five-point stencil.

**Initial test results:**

| Test | Configuration | Measured computation time |
|---|---|---|
| Small grid | Case V, N=4, r=0.2, steps=1 | 3.67e-07 seconds |
| Larger grid | Case V, N=128, r=0.2, steps=4096 | 0.133002 seconds |

**Correctness checks:**

- The N=4 binary output was compared against the previous reference file using `cmp`.
- Comparison exit code: 0 (bit-for-bit identical).
- N=128 maximum error: 2.58542e-05.
- N=128 L2 error: 1.29271e-05.
- Numerical results remained unchanged.

**Observations:**

Very small workloads produce timing measurements that are sensitive to overhead and system fluctuations. Larger workloads provide more useful timing measurements.

**Conclusion:** Computation timing has been implemented successfully without altering the numerical results. Repeated performance benchmarking remains to be performed.

**Saved outputs:**
- `results/serial/timing_V_N4.txt`
- `results/serial/timing_V_N128.txt`
- `results/serial/timing_binary_cmp.txt`
- `results/serial/test_V_N4_timed.bin`

**Status:** Passed.




## Experiment 011 — Machine-Readable Summary and CLI Validation

**Date:** 2026-11-23

**Objective:** Implement the final serial command-line interface and a single machine-readable summary line.

**Changes:**
- Added `--decomp serial`.
- Rejected unsupported decompositions.
- Removed intermediate grid and diagnostic printing.
- Implemented a single `key=value` summary line.
- Included execution timing and verification errors in the summary.

**Tests:**

| Test | Result |
|---|---|
| C++ compilation | Passed |
| Single-line output | Passed (1 line) |
| Case V error calculations | Passed |
| Binary output comparison | Passed (exit code 0) |
| Default serial decomposition | Passed |
| Unsupported `--decomp strips` | Correctly rejected |

**Verification results for Case V, N=4, r=0.2, steps=1:**

- Maximum error: 0.0156583055982
- Discrete L2 error: 0.0078291527991
- Binary output matched the previously verified reference.

**Observations:** The program now produces consistent, machine-readable output suitable for automatic benchmarking. Numerical calculations remained unchanged.

**Conclusion:** The serial solver's command-line interface and summary output are functioning correctly.

**Saved outputs:**
- `results/serial/summary_V_N4.txt`
- `results/serial/summary_case2_N8.txt`
- `results/serial/test_V_N4_summary.bin`

**Status:** Passed.

## Experiment 012 — CMake Build Verification

**Date:** 2026-11-24

**Objective:** Configure and validate a reproducible CMake build for the serial heat solver.

**Build configuration:**
- C++17
- Optimization flag: `-O2`
- Floating-point flag: `-ffp-contract=off`
- Executable: `build/heat_serial`

**Build commands:**

```bash
cmake -S . -B build
cmake --build build -j2
```

**Verification configuration:**
- Case V
- N = 4
- r = 0.2
- Steps = 1

**Results:**
- Compilation successful.
- Infinity error: 0.0156583055982
- Discrete L2 error: 0.0078291527991
- Binary comparison with original reference: exit code 0.

**Conclusion:** The CMake-built serial solver produces the same verified binary results as the manually compiled version for the tested configuration.

**Generated files:**
- `results/serial/cmake_V_N4.txt`
- `results/serial/test_V_N4_cmake.bin`

**Status:** Passed.



## Experiment 013 — Task 6.7: Numerical Instability

**Date:** 2026-11-24

**Objective:** Demonstrate the instability of the explicit 2D heat scheme when the stability limit is exceeded by 5%.

**Configuration:**

- Grid: N = 64
- Number of time steps: 300
- Stable parameter: r = 0.25
- Unstable parameter: r = 0.2625
- Initial condition: sin(πx)sin(πy), with a checkerboard perturbation of amplitude 10⁻⁶
- Boundary conditions: zero on all four edges

**Results:**

| Measurement | Stable | Unstable |
|---|---:|---:|
| Maximum absolute temperature, step 0 | 1 | 1 |
| Maximum absolute temperature, step 150 | 0.834611 | 2.44383 |
| Maximum absolute temperature, step 200 | 0.785800 | 189.886 |
| Maximum absolute temperature, step 300 | 0.696575 | 2,539,130 |

**Observations:**

The stable solution remained bounded and smooth throughout the experiment.

In the unstable simulation, the checkerboard perturbation grew rapidly. The final temperature field exhibited alternating positive and negative values, with magnitudes exceeding 2.5 million.

The instability became clearly visible around steps 100–125 and developed most strongly in the interior of the plate.

**Theoretical explanation:**

For the highest-frequency modes, the amplification factor is approximately G = 1 − 8r. At r = 0.2625, G ≈ −1.1. Its magnitude exceeds one, causing oscillatory errors to grow rather than decay.

The experiment compares equal step counts, not equal physical times.

**Safety verification:**

The normal `heat_serial` executable rejected r = 0.2625 with exit code 1.

**Conclusion:**

The experimental results confirm the stability restriction r ≤ 0.25. The intentionally unstable simulation demonstrates growing checkerboard oscillations consistent with the theoretical amplification factor.

**Generated figures:**

- `results/serial/stability_stable_heatmap.png`
- `results/serial/stability_unstable_heatmap.png`
- `results/serial/stability_comparison.png`

**Status:** Passed.



## Experiment 014 — Automated Serial Regression Testing

**Date:** 2026-11-24

**Objective:** Create automated tests to detect numerical or interface regressions before MPI integration.

**Implementation:**

Created `scripts/test_serial.py` using Python, NumPy and subprocess.

The script automatically executes the C++ serial solver and validates its outputs.

**Tests performed:**

| Test | Result |
|---|---|
| Case 1 boundary conditions, symmetry and range | Passed |
| Case 2 boundary conditions, symmetry and range | Passed |
| Case V boundary conditions, symmetry and range | Passed |
| Binary reference comparison | Passed |
| Unstable parameter rejection | Passed |

All three simulation cases also passed binary file-size and single-line summary checks.

**Observations:**

The test suite verified the expected boundary conditions and symmetric temperature distributions. The binary output for Case V, N=4, r=0.2 and one step was bit-for-bit identical to the previously saved reference.

**Conclusion:**

The serial solver passes the implemented regression tests and provides a validated baseline for future MPI correctness comparisons.

**Files:**
- `scripts/test_serial.py`
- `results/serial/serial_regression_tests.txt`

**Status:** Passed.




## Experiment 015 — Serial vs MPI Binary Correctness Checker

**Date:** 2026-11-24

**Objective:** Develop and validate a binary comparison tool for future MPI correctness testing.

**Implementation:**

Created `scripts/compare_mpi.py` to compare a candidate binary temperature matrix against the serial reference.

The checker validates file existence, expected binary size, finite values and bit-for-bit equality. When files differ, it reports the first mismatching grid position and maximum absolute difference.

**Test configuration:**

- Case: 2
- N = 8
- r = 0.2
- Reference: 10 time steps
- Grid: 9 × 9 nodes

**Test 1 — Identical simulations:**

Two independent serial runs with identical settings produced bit-for-bit identical binary files.

Result: PASS, exit code 0.

**Test 2 — Deliberately different simulations:**

Compared the 10-step reference against an 11-step simulation.

Results:
- 81 values compared.
- 49 differing values.
- First mismatch: (i=1, j=1).
- Reference value: 0.43175884799999997.
- Candidate value: 0.43734714367999999.
- Maximum absolute difference: 0.021472645119999995.
- Exit code: 1.

The checker correctly rejected the different result.

**Conclusion:**

The binary comparison tool successfully identifies matching and mismatching simulation outputs. It is ready for initial use in validating future MPI strip and block implementations against the serial reference.

**Status:** Passed.






## Experiment 016 — Automated Correctness Test Runner

**Date:** 2026-11-24

**Objective:** Automate the execution and binary comparison of the serial reference solver and future MPI implementations.

**Implementation:**

Created `scripts/run_mpi_tests.py`.

The script supports configurable simulation cases, grid sizes, process counts, time steps and candidate executable commands.

It automatically runs the reference solver, executes the candidate and calls `scripts/compare_mpi.py` to check bit-for-bit equality.

**Test configuration:**

- Cases: 1, 2, V
- Grid sizes: N = 8, 9
- Stability parameter: r = 0.2
- Time steps: 10
- Process count: P = 1
- Candidate: serial solver
- Total comparisons: 6

**Results:**

All six test configurations passed.

**Conclusion:**

The automated runner correctly executed multiple configurations and verified identical binary outputs.

This was a serial-versus-serial smoke test. Actual MPI correctness testing remains pending until the strip and block implementations are integrated.

**Status:** Passed — automation smoke test.
## 2026-11-27 — Distributed MPI cluster validation

Launcher: heat-karl
Network: Tailscale
MPI implementation: OpenMPI

### Cluster configuration

- heat-karl: 2 slots
- heat-lynn: 4 slots
- heat-lea: 8 slots

### Test A — One process per VM

Command: mpirun with hostfile, -np 3,
--map-by ppr:1:node and Tailscale TCP settings.

Result:
- heat-karl: 1 process
- heat-lynn: 1 process
- heat-lea: 1 process

Status: PASS
Evidence: results/cluster/mpi_three_vm_launch.txt

### Test B — Full cluster allocation

Command: mpirun with hostfile, -np 14,
and Tailscale TCP settings.

Result:
- heat-karl: 2 processes
- heat-lynn: 4 processes
- heat-lea: 8 processes

Status: PASS
Evidence: results/cluster/mpi_14_process_launch.txt

### Conclusion

Distributed MPI process launching was verified from
heat-karl across all three Ubuntu virtual machines.

This validates remote process placement, but does not
yet establish MPI message correctness, ping-pong
performance, or heat-solver numerical correctness.
