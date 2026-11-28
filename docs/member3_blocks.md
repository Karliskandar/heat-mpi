# Member 3: 2D block decomposition

Files: `src/block_grid.hpp` (partition, initial values, stencil update), `src/heat_blocks.cpp` (MPI program), CMake target `heat_blocks`.

## Usage

    mpirun -np P ./build/heat_blocks --decomp blocks --case 1|2|V --N n --steps s --r r [--out file.bin] [--py a --px b]

`--py` and `--px` force the process grid (blocks along j and along i); both are needed and `py*px` must equal P. Without them `MPI_Dims_create` chooses. Every block needs at least one interior point, so `py, px <= N-1`. Summary line (rank 0): `decomp=blocks P= case= N= r= steps= t_final= t_total= t_comp= t_comm= [err_inf= err_l2=] py= px=`. Timings are the maximum over ranks (`MPI_Reduce` with `MPI_MAX`); the output gather is not timed.

## Design

- Process grid: `MPI_Dims_create` + `MPI_Cart_create` (non-periodic, `reorder=0`, so Cartesian rank = world rank). `dims[0]` blocks along j (rows), `dims[1]` along i (columns).
- Split: the N-1 interior points per direction are divided as in the strips code; the first (N-1) mod parts blocks get one extra point.
- Local array: (nx+2) x (ny+2) with a one-cell ghost frame. Ghost cells on a physical boundary keep the boundary value in both buffers; interior ghosts are refreshed every step.
- Neighbours: `MPI_Cart_shift`; plate edges give `MPI_PROC_NULL`, so the same code runs on every rank.
- Halos: two `MPI_Sendrecv` for rows (contiguous) and two for columns (`MPI_Type_vector(ny, 1, nx+2)`, no manual packing).
- Update: same arithmetic order as the serial reference (`(1-4r)*c + r*(left+right+bottom+top)`), compiled with `-ffp-contract=off`.
- Output: each rank packs its block, `MPI_Gatherv` to rank 0, which fills the four boundaries from the initial condition and writes the same raw file layout as the serial solver (no shared file system, so no MPI-IO). Error norms include the physical boundary once, like the serial code.

## Why corner ghost values are not needed

The 5-point stencil reads only (i±1, j) and (i, j±1). The diagonal neighbours (i±1, j±1) are never read, so the four corner ghost cells are never used and need no exchange. A 9-point stencil also reads the diagonals; it would need the corner values, which can be obtained without extra messages by doing the column exchange after the row exchange on arrays that include the ghost rows.

## Verification

`results/blocks/lynn_blocks_vs_serial.txt`: byte-for-byte `cmp` against the serial solver, cases 1, 2, V, N in {8,16,17,33}, P in {1,2,3,4,6}, 60 of 60 identical (single ARM VM; mixed ARM/x86 comparison still to do).
