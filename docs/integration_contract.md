# Heat MPI — Integration Contract

## 1. Purpose

This document defines the numerical conventions and output interface shared by the serial, 1D strip and 2D block implementations.

The serial solver is the reference implementation.

## 2. Numerical model

The simulation solves the 2D heat equation on the unit square with α = 1.

Grid spacing:

\[
h = 1/N
\]

Dimensionless stability parameter:

\[
r = \alpha \Delta t / h^2
\]

Allowed stable range:

\[
0 < r \leq 0.25
\]

All implementations must use the same explicit five-point stencil and preserve the arithmetic ordering used in the serial implementation.

## 3. Simulation cases

**Case 1:** Interior initially zero, all four boundaries fixed at 1.

**Case 2:** Interior initially zero, top and bottom boundaries fixed at 1, including corners. Left and right boundaries are fixed at 0, excluding corners.

**Case V:** Interior initial condition sin(πx)sin(πy), all boundaries fixed at 0.

Exact verification solution:

\[
u(x,y,t) = \sin(\pi x)\sin(\pi y)e^{-2\pi^2t}
\]

## 4. Common command-line options

| Option | Meaning |
|---|---|
| `--case` | `1`, `2`, or `V` |
| `--N` | Number of intervals in each direction |
| `--r` | Stability parameter |
| `--steps` | Number of time steps |
| `--decomp` | `serial`, `strips`, or `blocks` |
| `--out` | Optional final binary output filename |

The current serial executable accepts only `--decomp serial`.

## 5. Binary output format

The final temperature field must be saved as:

- Raw little-endian IEEE-754 double-precision values.
- Eight bytes per temperature.
- Row-major order.
- All (N+1) × (N+1) nodes included, including boundaries.
- No file header.

Global indexing convention:

\[
\text{idx}(i,j)=j(N+1)+i
\]

Expected file size:

\[
8(N+1)^2\text{ bytes}
\]

The parallel versions must write the same global layout even if their local storage differs.

## 6. Summary output

Successful runs should print a single machine-readable line containing the decomposition, process count, grid size, step count, final simulated time and computation/communication timing.

Case V must additionally report the infinity and discrete L2 errors.

Only rank 0 should print the global summary in parallel executions.

## 7. Correctness requirements

For identical simulation parameters, MPI output must be compared against the serial reference.

Tests must include:

- Cases 1, 2 and V.
- Multiple grid sizes.
- Multiple MPI process counts.
- Uneven decompositions.
- Correct boundary values.
- Bit-for-bit binary comparisons on the same architecture.

Use `cmp` to compare the final binary files.

For mixed architectures, follow the professor's separate correctness requirements.

## 8. MPI communication

**Strips:** Exchange only the bordering rows with neighbouring ranks using `MPI_Sendrecv`.

**Blocks:** Exchange bordering rows and columns. Use MPI derived datatypes for columns.

The complete matrix must not be exchanged every time step.

Assemble the final global matrix only when needed for output.

## 9. Build requirements

Use C++17 with optimization enabled and floating-point contraction disabled:

`-O2 -ffp-contract=off`

All MPI nodes must build compatible executables from the same source version.

## 10. Current reference implementation

Repository: https://github.com/Karliskandar/heat-mpi

Reference source: `src/heat_serial.cpp`

Build configuration: `CMakeLists.txt`

Serial regression tests: `scripts/test_serial.py`

The strip and block implementations will be verified against this reference before performance measurements.