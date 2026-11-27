# Member 2: cluster and strips (Parts 0 and 2)

Status: implementation validated locally under WSL2; distributed validation pending. WSL is for development only; the submitted cluster must use three dedicated Ubuntu Server 24.04 VMs, as required by §4.2.

## Local development in WSL (Ubuntu 24.04)

```bash
sudo apt update
sudo apt install -y build-essential cmake git openmpi-bin libopenmpi-dev python3-numpy python3-matplotlib
mpirun --version
cmake -S . -B build
cmake --build build -j4
python3 scripts/test_serial.py
python3 scripts/test_strip_grid.py
mpirun -np 2 ./build/hello_mpi
python3 scripts/run_mpi_tests.py --candidate-template 'mpirun -np {P} ./build/heat_strips --case {case} --N {N} --r {r} --steps {steps} --decomp {decomp} --out {out}' --process-counts 1 2 3 4 --N-values 5 8 16 17 --cases 1 2 V
```

Run as normal Linux user (not root); ensure >=4 available MPI slots for local tests. The last command is the genuine MPI bitwise test; the `test_strip_grid.py` test emulates exchanges without MPI and is not equivalent. For invalid r or P > N-1, expect nonzero exit. The solver accepts `--steps` (as the reference does) and rejects invalid options; no `--T` support.

## Strip design

Interior rows are 1..N-1. Rank p gets q+(p<rem) rows, where q=(N-1)/P, rem=(N-1)%P, starting at 1+p*q+min(p,rem). Rank 0 is the bottom. P>N-1 is explicitly rejected to avoid empty strips; all prescribed benchmark sizes support the available ranks. Each local grid stores `rows+2` rows, width N+1. Initialize both buffers including boundaries, then exchange ghosts before every stencil step. Send top upward while receiving bottom from below, then send bottom downward while receiving top from above. Use MPI_PROC_NULL at physical boundaries, which leaves the ghost unchanged. Both sends are contiguous rows, no packing. Swap buffers after updating owned interior only. MPI_Gatherv assembles owned rows at the root only when output is requested. Boundary rows are reconstructed at rank 0. Case V norms use MPI reductions; summation order can differ slightly from serial. The field should match bit-for-bit on the same architecture. `t_total`, `t_comp`, and `t_comm` are independent maxima across ranks, so the latter two need not sum to the first. Timings exclude initialization, output, and error-norm calculation; debug runs are not benchmarks.

```bash
mpirun -np 2 ./build/heat_strips --case 2 --N 8 --r 0.2 --steps 1 --debug-halos
mpirun -np 3 ./build/heat_strips --case 2 --N 8 --r 0.2 --steps 1 --debug-halos
```

Expected N=8 partition sizes: P=2 -> [4,3]; P=3 -> [3,2,2]. Debug output prints all local rows including ghosts to stderr after the first exchange, before first update. Blocking send-first can deadlock when MPI no longer buffers a large message; Sendrecv posts matching sends and receives without that circular waiting pattern.

## Three-VM cluster

Use Ubuntu Server 24.04, same username `mpi`, actual VM hostnames, and compatible Open MPI versions. Install OpenSSH Server and Tailscale inside each dedicated VM; join Karl's existing tailnet. Verify each pair with `ping -c 3 <hostname>` and `tailscale ping <hostname>`; record direct/DERP and Wi-Fi/wired. Each node needs its own SSH key, copies its public key to the other nodes, accepts their verified host keys manually and tests `ssh -o BatchMode=yes mpi@<hostname> hostname`. Do not share private keys. Clone the same source commit to `/home/mpi/heat-mpi` and build on each machine at the same path. If mixing ARM64 and x86-64, compile separately and record architecture. Use `-ffp-contract=off` on both. Keep tailnet access team-only. Do not disable firewall or expose SSH publicly.

Copy `hosts.example` to `hosts` and edit names and slots with actual values, not guesses. Use all three nodes for the hostname/hello checks, choose P matching available slots. Example with 3 ranks:

```bash
mpirun --hostfile hosts -np 3 --map-by node --mca oob_tcp_if_include tailscale0 --mca btl_tcp_if_include tailscale0 --mca btl tcp,self hostname
mpirun --hostfile hosts -np 3 --map-by node --mca oob_tcp_if_include tailscale0 --mca btl_tcp_if_include tailscale0 --mca btl tcp,self ./build/hello_mpi
```

Run real strip comparisons across at least two VMs per checkpoint C2. For mixed architecture, compare on a single architecture bitwise first, then record max absolute difference from `scripts/compare_mpi.py` (it exits nonzero on any differing bytes). Keep raw output and do not claim equality if bytes differ.

## Network measurements (Part 0 §4.7)

Run `bash scripts/run_network_pair.sh LOCAL member2_local` from your VM. Run local baseline on every VM if feasible. After SSH is configured, run `bash scripts/run_network_pair.sh heat-member2,<actual-karl-hostname> member2_karl` (replace the placeholder) and the two other cross-VM pair combinations. Check placement output and record actual transport (direct/DERP) for every pair before measurements. Each invocation performs 3 sweeps of powers of two from 8 bytes to 16 MiB, reports half RTT, and saves raw CSV and fitted parameters. Fit latency from small messages and inverse bandwidth from slope at large messages; report medians and spread across sweeps. Keep any failed runs and investigate. Do not use mobile data for heavy network tests unless intentionally measuring that connection.

## Evidence and known follow-ups

- Original serial regression passed in the assistant environment. MPI-free strip test passed 102 cases against actual serial binary outputs; real Open MPI headers/runtime unavailable here, so Subsequent WSL2 validation passed 48/48 real MPI correctness tests and three local ping-pong sweeps. Distributed verification remains pending.
- Existing serial summary lacks `t_total`, which the professor's example and scaling workflow use; coordinate with Karl before changing his file. Existing serial `--steps` is allowed by §3. The existing CMake is extended only; no changes to Karl's serial solver or Lynn's blocks.
- Local MPI correctness and network baseline results are available. Distributed measurements and complete AI transcripts remain outstanding. The professor requires full prompts and responses, not this document or a summary in their place.
