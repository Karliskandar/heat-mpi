
# Parallel 2D Heat Diffusion with MPI

A C++17 project for simulating two-dimensional heat diffusion using an explicit finite-difference method.

The project compares a sequential reference solver with parallel MPI implementations using 1D strip and 2D block decompositions.

**Current status:** Serial, 1D MPI strips and 2D MPI blocks are implemented and validated for the tested configurations. Experimental evidence is integrated in PRs #12–14; the full team report is merged in PR #11. Required coverage limitations and final submission checks remain documented.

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

The cluster and distributed executables have been validated on three heterogeneous Ubuntu VMs. Current allocations: heat-lea 4 vCPUs, heat-karl 2, heat-lynn 4; historical runs used different allocations.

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
- With MPI installed: `build/heat_strips`, `build/heat_blocks`, `build/hello_mpi`, `build/mpi_pingpong`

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

The serial executable accepts `--decomp serial`; MPI decompositions use their own executables.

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

## 11. MPI Implementation Status

Both decompositions are implemented and validated against the serial solver (bit-for-bit output):

- **1D strips** (`heat_strips`): each rank owns a contiguous range of rows; ghost rows are exchanged with `MPI_Sendrecv`.
- **2D blocks** (`heat_blocks`): ranks form a 2D Cartesian grid (`MPI_Dims_create` / `MPI_Cart_create`); ghost rows and columns are exchanged with `MPI_Sendrecv` (columns via `MPI_Type_vector`).
- **Correctness:** `scripts/run_mpi_tests.py` compares MPI output with the serial output for several cases, grid sizes and process counts. Blocks on 3 VMs: 12/12 identical (`results/blocks/lynn_blocks_3vm_correctness_rerun.txt`). Strips: see `results/member2/`.
- **Performance:** strong/weak scaling, strips vs blocks, placement and the performance model are in `results/performance/`, `results/network/` and the report.

## 12. Repository Structure

```text
heat-mpi/
├── CMakeLists.txt
├── README.md
├── src/
│   ├── heat_serial.cpp
│   ├── heat_stability_demo.cpp
│   ├── hello_mpi.cpp
│   ├── heat_strips.cpp
│   ├── strip_grid.hpp
│   ├── heat_blocks.cpp
│   ├── block_grid.hpp
│   ├── mpi_pingpong.cpp
│   └── mpi_pingpong_quick.cpp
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

The project was developed as part of the Parallel Programming coursework. The merged report is a review candidate for final submission.

## 2D block decomposition (Member 3)

`heat_blocks` splits the grid in both directions over an MPI Cartesian process grid. Build with CMake (target `heat_blocks`) and run, for example:
`mpirun -np 4 ./build/heat_blocks --decomp blocks --case 1 --N 64 --r 0.2 --steps 100 --out blocks.bin [--py 2 --px 2]`.
Design, tests and the corner-ghost answer: [docs/member3_blocks.md](docs/member3_blocks.md).
## Member 2 — MPI strips and network tools

The merged Member 2 implementation adds `heat_strips`, `hello_mpi` and `mpi_pingpong` CMake targets when MPI is available. Install `openmpi-bin` and `libopenmpi-dev` before configuring the project. See [Member 2 setup and verification](docs/member2_setup.md) for local/cluster commands, CLI, halo debugging, correctness checks and network benchmarks. Local MPI verification passed 48/48 correctness tests under WSL2, and the strips code was also validated on the three-VM cluster (see `results/member2/`).


## Running on the cluster (Open MPI over Tailscale)

Every VM builds its own executable from the same sources:

    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j2

Example hostfile (`results/cluster/lynn_hostfile_lynn_karl_lea.txt`; `slots` = number of ranks allowed on that VM, equal to its vCPU count):

    heat-lynn slots=4
    heat-karl slots=2
    heat-lea slots=4

Run on one VM:

    mpirun -np 4 ./build/heat_blocks --case 2 --N 512 --r 0.2 --steps 50 --out out.bin

Run across the VMs (launch from `heat-lynn`; the repository must be at the same path on every VM):

    mpirun --hostfile results/cluster/lynn_hostfile_lynn_karl_lea.txt --map-by node \
      --mca oob_tcp_if_include tailscale0 --mca btl_tcp_if_include tailscale0 \
      --mca pml ob1 --mca btl self,vader,tcp --mca mpi_yield_when_idle 1 \
      -np 6 /home/mpi/heat-mpi/build/heat_blocks --case 2 --N 2048 --r 0.2 --steps 50 --out out.bin

`--map-by node` places ranks round-robin over the VMs (use it to force network traffic); `--map-by slot` fills the first VM before the next one.

## Command-line options

`heat_serial`, `heat_strips` and `heat_blocks` share these options:

| Option | Meaning |
|---|---|
| `--case 1\|2\|V` | Case 1 (four hot edges), Case 2 (hot top/bottom), Case V (analytic verification) |
| `--N n` | grid intervals per side |
| `--steps k` | number of time steps |
| `--r r` | `alpha*dt/h^2`, must satisfy `0 < r <= 0.25` |
| `--out file` | binary output file (written by rank 0) |
| `--decomp serial\|strips\|blocks` | must match the executable |

Extra options: `heat_strips --debug-halos` (print the ghost rows exchanged); `heat_blocks --py PY --px PX` (process-grid shape, default chosen automatically; `PY*PX` must equal `-np`). `mpi_pingpong` takes no options and must run with exactly 2 ranks.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/run_mpi_tests.py` | serial vs strips/blocks output comparison (correctness) |
| `scripts/run_bench.py` | timing sweeps (median of repeats) over N and P, writes csv and raw output |
| `scripts/run_network_pair.sh` | ping-pong between two hosts or on one VM, with latency/bandwidth fit |
| `scripts/fit_network.py` | fits `t = ts + m*tw` to ping-pong results |
| `scripts/model_predict.py` | performance-model predictions for strips and blocks |
| `scripts/plot_*.py` | figures (convergence, stability, decomposition, scaling, comparisons, heat map) |

Example correctness run:

    python3 scripts/run_mpi_tests.py --decomp blocks --process-counts 3 6 --N-values 8 17 \
      --candidate-template 'mpirun -np {P} ./build/heat_blocks --case {case} --N {N} --r {r} --steps {steps} --decomp {decomp} --out {out}'

## Results layout

`results/serial`, `results/strips`, `results/blocks`: correctness and numerical results.
`results/performance`: timings, model predictions and plots. `results/network`: ping-pong data and fits.
`results/cluster`: hostfiles, placement and launch evidence. `llm_log/`: AI interaction log.

## Final evidence and reproduction

- [Full team report](docs/final_report.md)
- [Shared testing tracker](docs/testing_plan.md)
- [Member 2 final distributed results and reproduction instructions](results/performance/lea_final_summary/README.md)
- [Member 2 serial baseline](results/performance/lea_serial_baseline_20261130T213518Z/README.md)
- [Member 2 quick ping-pong analysis](results/network/lea_pingpong_quick/README.md)
- [AI activity log](llm_log/LOG.md)

Final Member 2 batches: 12/12 additional distributed bitwise correctness checks; 12/12 distributed performance runs; 54/54 pairwise message-size measurements across all three links (8 B–1 MiB); 9/9 selected serial baseline runs. Lynn's 2D and comparative results are integrated in PRs #13–14. Historical and final datasets must remain distinguishable.

**Limitations:** The required full 16 MiB sweep, all-slot scaling coverage and full serial baselines on every VM are not established. Large-message and large-grid attempts encountered recurrent guest kernel stalls; the cause is not established. Preserve failed attempts and do not infer missing measurements. Local and remote timings, serial computation and MPI total timings, and direct/relay network sessions are not interchangeable. Full verbatim AI transcripts and final team sign-off remain separate submission checks.
