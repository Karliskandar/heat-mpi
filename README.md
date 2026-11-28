
# Parallel 2D Heat Diffusion with MPI

A C++17 project for simulating two-dimensional heat diffusion using an explicit finite-difference method.

The project compares a sequential reference solver with parallel MPI implementations using 1D strip and 2D block decompositions.

**Current status:** The serial solver, numerical verification, stability demonstration, and automated serial tests are implemented. Distributed MPI decompositions and multi-machine performance experiments are being developed by the team.

## 1. Numerical Model

We solve the two-dimensional heat equation:

    du/dt = alpha * (d²u/dx² + d²u/dy²)

on the unit square [0,1] x [0,1], with alpha = 1.

The grid contains N intervals in each direction, giving (N+1) x (N+1) nodes.

Grid spacing:

    h = 1/N

The explicit five-point finite-difference scheme is:

    u_new[i,j] = (1-4*r)*u[i,j]
                 + r*(u[i-1,j] + u[i+1,j]
                      + u[i,j-1] + u[i,j+1])

where:

    r = alpha * dt / h²

The stability condition is:

    0 < r <= 0.25

## 2. Simulation Cases

### Case 1 — Four Hot Boundaries

- All four edges are fixed at temperature 1.
- Interior nodes are initially 0.

### Case 2 — Hot Top and Bottom

- Top and bottom edges are fixed at 1, including corners.
- Left and right edges are fixed at 0, excluding corners.
- Interior nodes are initially 0.

### Case V — Analytical Verification

- All four edges are fixed at 0.
- Initial interior temperature:

    u(x,y,0) = sin(pi*x)*sin(pi*y)

- Exact solution:

    u(x,y,t) = sin(pi*x)*sin(pi*y)*exp(-2*pi²*t)

Case V is used to measure numerical errors and verify convergence.

## 3. Requirements

Development environment:

- Ubuntu Linux
- C++17-compatible compiler (g++)
- CMake
- Python 3
- NumPy
- Matplotlib

For distributed MPI experiments:

- OpenMPI
- SSH connectivity between participating machines
- Tailscale connectivity for the remote cluster

The MPI cluster configuration and distributed executables are still being integrated.

## 4. Building the Project

Clone the repository (GitHub access is required):

    git clone https://github.com/Karliskandar/heat-mpi.git
    cd heat-mpi

Configure and build:

```bash
cmake -S . -B build
cmake --build build -j2
```

Currently configured CMake executables:

- `build/heat_serial`
- `build/heat_stability_demo`

The build uses C++17 with `-O2` and `-ffp-contract=off`.

## 5. Running the Serial Solver

General usage:

```bash
./build/heat_serial --case CASE --N N --r R --steps STEPS --decomp serial
```

Optional binary output:

```bash
--out results/output.bin
```

### Case 1 Example

```bash
./build/heat_serial --case 1 --N 64 --r 0.2 --steps 100 \
  --out results/case1.bin
```

### Case 2 Example

```bash
./build/heat_serial --case 2 --N 64 --r 0.2 --steps 100 \
  --out results/case2.bin
```

### Case V Example

```bash
./build/heat_serial --case V --N 64 --r 0.2 --steps 1024 \
  --out results/caseV.bin
```

For this Case V example:

- N = 64
- r = 0.2
- steps = 1024
- final simulated time = 0.05

The current serial interface supports `--steps`. A `--T` option is not yet implemented.

The serial executable accepts `--decomp serial`; MPI decompositions will use their own implementations once integrated.

## 6. Machine-Readable Summary

Successful serial executions print one summary line with fields such as:

    decomp=serial
    P=1
    case=V
    N=4
    r=0.2
    steps=1
    t_final=0.0125
    t_comp=...
    t_comm=0
    err_inf=0.0156583055982
    err_l2=0.0078291527991

All fields appear on the same line.

The measured computation time `t_comp` can vary between executions.

Case V includes the infinity and discrete L2 errors.

## 7. Binary Output Format

Final temperature matrices are written as:

- Raw little-endian double-precision values
- 8 bytes per value
- Row-major ordering
- All nodes included, including boundaries
- No header

Global indexing convention:

    idx(i,j) = j*(N+1) + i

Expected binary file size:

    8*(N+1)*(N+1) bytes

MPI implementations must reproduce the same global layout.

See `docs/integration_contract.md` for the full integration requirements.

## 8. Automated Serial Tests

Build the program, then execute:

```bash
python3 scripts/test_serial.py
```

The test suite currently checks:

- Boundary conditions for Cases 1, 2 and V
- Symmetry and temperature ranges
- Binary file sizes
- Single-line summaries
- Exact comparison with a saved reference output
- Rejection of unstable input parameters

The current regression suite has passed all checks.

## 9. Numerical Convergence Study

Case V was tested with:

- N = 16, 32, 64, 128, 256
- r = 0.2
- Final simulated time T = 0.05

The observed L2 convergence order approaches 2, consistent with second-order spatial accuracy when the time step scales with h².

The saved convergence data and figure are located in `results/`.

The existing `scripts/plot_convergence.py` reads the previously saved convergence output files. It has not yet been updated to parse fresh single-line solver summaries.

## 10. Stability Experiment — Task 6.7

The stability demonstration compares:

- Stable: r = 0.25
- Unstable: r = 0.2625

Both simulations use N = 64 and run for 300 steps, starting from the analytical verification profile with a small checkerboard perturbation.

Build and run:

```bash
./build/heat_stability_demo
python3 scripts/plot_stability.py
```

Results are stored in `results/`.

Generated figures:

- `stability_stable_heatmap.png`
- `stability_unstable_heatmap.png`
- `stability_comparison.png`

At step 300, the stable simulation remains bounded with maximum absolute temperature approximately 0.697.

The unstable simulation reaches approximately 2.54 million in maximum absolute temperature, demonstrating rapidly growing numerical oscillations.

The production serial solver continues rejecting r > 0.25.

## 11. MPI Implementation Plan

### 1D Strip Decomposition

Each rank owns a contiguous range of interior rows.

Neighbouring ranks exchange ghost rows using MPI communication.

### 2D Block Decomposition

Ranks are arranged in a two-dimensional Cartesian topology.

Each rank exchanges boundary rows and columns with neighbouring ranks.

### Correctness

Parallel output will be compared against the serial reference for multiple cases, grid sizes, and process counts.

### Performance

After correctness is validated, the team will measure communication and computation times, strong and weak scaling, speedup, and parallel efficiency.

These distributed features are not yet claimed as completed.

## 12. Repository Structure

```text
heat-mpi/
├── CMakeLists.txt
├── README.md
├── src/
│   ├── heat_serial.cpp
│   ├── heat_stability_demo.cpp
│   └── hello_mpi.cpp
├── scripts/
│   ├── check_second_derivative.py
│   ├── plot_convergence.py
│   ├── plot_stability.py
│   └── test_serial.py
├── docs/
│   ├── experiment_log.md
│   └── integration_contract.md
├── results/
└── build/
```

The `build/` directory contains generated compilation files and executables.

The `results/` directory contains saved numerical results, validation outputs, and figures.

## 13. Development and Experiments

Numerical experiments and verified milestones are documented in:

    docs/experiment_log.md

The team integration conventions are documented in:

    docs/integration_contract.md

The project is under active development as part of the Parallel Programming coursework.

## 2D block decomposition (Member 3)

`heat_blocks` splits the grid in both directions over an MPI Cartesian process grid. Build with CMake (target `heat_blocks`) and run, for example:
`mpirun -np 4 ./build/heat_blocks --decomp blocks --case 1 --N 64 --r 0.2 --steps 100 --out blocks.bin [--py 2 --px 2]`.
Design, tests and the corner-ghost answer: [docs/member3_blocks.md](docs/member3_blocks.md).
## Member 2 — MPI strips and network tools

The proposed Member 2 implementation adds `heat_strips`, `hello_mpi` and `mpi_pingpong` CMake targets when MPI is available. Install `openmpi-bin` and `libopenmpi-dev` before configuring the project. See [Member 2 setup and verification](docs/member2_setup.md) for local/cluster commands, CLI, halo debugging, correctness checks and network benchmarks. Local MPI verification passed 48/48 correctness tests under WSL2. Distributed cluster validation remains pending.
