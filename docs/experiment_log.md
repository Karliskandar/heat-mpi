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

**Saved output:** `results/task3_2_second_derivative.txt`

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

**Saved output:** `results/serial_case1_N4_r0.2_steps2.txt`

**Status:** Passed.