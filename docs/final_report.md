# Parallel 2D Heat Diffusion with MPI over Tailscale

Team report | 30 November 2026 | Review candidate for PR #11

## A. Cluster and communication

Three Ubuntu Server 24.04 LTS guests form an MPI cluster over an encrypted Tailscale overlay. SSH keys allow remote launches; all binaries are built locally from identical sources with C++17, optimization and `-ffp-contract=off`. Open MPI control and TCP data channels use `tailscale0`. The historic 14-rank launch (8+2+4) and three-rank Allreduce (sum=6) validate the cluster setup. Current capacity is 10 slots (4+2+4), not 14. Slots are allocation units; nodes are VMs; MPI ranks are processes. Do not oversubscribe the current VMs.

| VM | Architecture / host | vCPU | RAM |
|---|---|---:|---:|
| heat-lea | x86-64 / Core Ultra 9 275HX, VirtualBox | 4 (formerly 8) | 6 GB |
| heat-karl | x86-64 | 2 | 4 GB |
| heat-lynn | ARM64 / Apple M5, UTM | 4 | 6 GB |

Karl's host CPU model and physical Wi-Fi/wired connection details for each session remain to be confirmed. Direct and DERP relay paths occurred at different times; network paths must be read from the corresponding run logs. Early relay evidence is in `results/cluster/lynn_cluster_summary.md`. Do not equate Tailscale ping RTT with MPI startup latency.

Ping-pong uses rank 0 send, rank 1 receive and reply, and half the mean round-trip time. For message size m bytes, T(m)=ts+m tw; bandwidth B=1/tw. The small-message median estimates ts; the slope of a separate large-message regression estimates tw. Its intercept need not equal ts. The common final sweep uses 18 sizes (8 B to 1 MiB) per pair, with six small and four large samples used for the estimates. MB/s is decimal.

| Pair | ts (ms) | tw (s/B) | B (MB/s) | R² |
|---|---:|---:|---:|---:|
| Lea–Karl | 21.366 | 2.13638e-6 | 0.468 | 0.9581 |
| Lea–Lynn | 41.686 | 2.55732e-6 | 0.391 | 0.9722 |
| Karl–Lynn | 20.328 | 1.91517e-6 | 0.522 | 0.9998 |

Three earlier local heat-lea runs estimated ts=2.350, 0.567 and 0.744 microseconds, B=3272, 11163 and 1861 MB/s, with R²=0.587, 0.306 and 0.866 respectively. These are noisy effective shared-memory rates, not network capacity. WSL runs are separate. Lynn's earlier Karl–Lynn fit (8.425 ms, 0.466 MB/s) is a different session and is retained for the original model. The complete 16 MiB sweep and same-VM measurements on the other two guests are not established by the inspected evidence. Lea–Lynn extra sizes through 8 MiB survived a kernel stall; keep separate, do not invent the missing point.

Evidence: `results/network/lea_pingpong_quick/`, `results/performance/lea_final_summary/final_network_summary.csv`, `results/cluster/`.

## B. Numerical scheme and verification

On the unit square, alpha=1, h=1/N, r=alpha*dt/h². The grid has (N+1)² nodes, of which (N−1)² are interior. The explicit Euler and centered spatial differences give:

u_new(i,j) = (1−4r)u(i,j) + r[u(i−1,j)+u(i+1,j)+u(i,j−1)+u(i,j+1)].

Two time-level arrays keep the old stencil intact; swap pointers after each step. Dirichlet edges remain fixed. Case 1: four hot edges, initially cold interior; tends to uniform 1. Case 2: hot top/bottom including corners, cold left/right excluding corners; tends to a nonuniform steady state. Case V: zero edges, sin(pi*x)sin(pi*y) initial field; exact solution sin(pi*x)sin(pi*y) exp(−2 pi² t). Von Neumann G=1−4r[sin²(theta/2)+sin²(phi/2)], hence 0<r<=1/4; production solvers reject unstable r. Truncation error is O(dt+h²); with fixed r, dt scales as h², so convergence is second order for this smooth test.

| N | Steps | Infinity error | L2 error | Order |
|---:|---:|---:|---:|---:|
|16|64|0.00166337|0.000831685|—|
|32|256|0.000414182|0.000207091|2.00577|
|64|1024|0.000103442|0.0000517212|2.00144|
|128|4096|0.0000258542|0.0000129271|2.00036|
|256|16384|0.00000646314|0.00000323157|2.00009|

Case V uses T=0.05, r=0.2. Halving h reduces the error by approximately four. The separate N=64, 300-step stability demonstration reaches max |u|=0.696575 at r=0.25 versus 2.53913e6 at r=0.2625. This compares equal steps, not equal physical time. Evidence: `results/serial/convergence_V_table.csv`, `convergence_V_loglog.png`, `stability_comparison.png`. Serial reference outputs are little-endian doubles in row-major order with all boundaries included, no header. Separate background solutions PDF is required for all nonoptional tasks (not replaced by this report).

## C. MPI design and correctness

Strips split L=N−1 interior rows: q=floor(L/P), b=L mod P; rank k owns q+(k<b) rows starting at 1+kq+min(k,b). Example N=8, P=3: rank 0 owns 1–3 (ghosts 0,4), rank 1 owns 4–5 (ghosts 3,6), rank 2 owns 6–7 (ghosts 5,8). Local buffers have nlocal+2 rows of N+1 doubles. Two matching MPI_Sendrecv calls exchange full rows before each update; physical boundaries use MPI_PROC_NULL. MPI_Gatherv reconstructs owned rows on rank 0, restores physical boundaries, and writes the binary. MPI_Reduce with MPI_MAX obtains the slowest accumulated time for each category.

Blocks split both dimensions over a nonperiodic Py by Px Cartesian topology. MPI_Dims_create selects shape, MPI_Cart_create builds topology, MPI_Cart_shift returns axial neighbours. Quotient/remainder partitioning handles uneven sizes in both directions. Rows are contiguous; MPI_Type_vector describes a column using a stride equal to the local row length. Four ghost faces are exchanged; rank 0 reconstructs the global field. A five-point stencil does not read diagonal corners, so no corner exchange is needed; a nine-point stencil would need them.

Deadlock question (§6.2): a blocking MPI_Send may wait for matching receive when eager buffers are exhausted. With send-first ordering, a chain of ranks can wait for a receive that is not yet posted; a nonperiodic endpoint may allow the chain to drain, so deadlock is not inevitable. A circular dependency would deadlock. Correctly matched MPI_Sendrecv posts both directions of the exchange without relying on eager buffering; matching partners, tags and counts still matter.

| Evidence | Result |
|---|---|
| Lea local WSL strips, N=5/8/16/17, P=1/2/3/4, cases 1/2/V | 48/48 |
| Lea mixed cluster strips N=8/17, P=3, cases 1/2/V | 6/6 bitwise |
| Lea additional distributed strips N=8/17, P=2/4, cases 1/2/V | 12/12 bitwise |
| Karl independent strips validation | 48/48 + 2 smoke |
| Lynn local blocks | 60/60 bitwise (tracker) |
| Lynn 3-VM blocks rerun N=8/17, P=3/6, cases 1/2/V | 12/12 bitwise |
| Karl independent blocks validation | 13/13 local |

For the bitwise checks, maximum numerical difference is zero; the tests do not prove correctness for every possible parameter. Halo debug logs and small binary matrices are preserved. See `results/member2/`, `results/strips/lea_distributed_correctness_20261130T160916Z/`, `results/blocks/`, `scripts/run_mpi_tests.py`, `src/heat_strips.cpp`, `src/heat_blocks.cpp`.

## D. Performance measurements

Use three repetitions and median, note spread, fixed steps within each configuration, r=0.2 for Lea's runs, actual process placement and network session. Timings exclude initialization/output. MPI total, compute and communication are independent rank maxima; their sum need not equal total. Communication share is max accumulated communication / max total, not an additive time breakdown. S=T1/TP and E=S/P; identify serial versus MPI P=1 baseline. Do not mix workloads with different step counts or network states. Fixed steps at different N also imply different physical simulation times.

### Single-VM baseline and local strong scaling

| N | Lea serial median (s), 50 steps | ns/interior node/step |
|---:|---:|---:|
|512|0.023108|1.770|
|1024|0.093716|1.791|
|2048|0.388836|1.856|

Lea's 9/9 serial runs (Case 2) show approximately quadratic cost at fixed steps. Larger serial configurations 4096 and 8192 were deliberately omitted after recurrent VM stalls. Lynn has five serial sizes (Case 1, different step counts). Karl's complete matched per-VM baseline is not verified. Earlier 8-vCPU Lea local strips, MPI P=1 baseline: N=512 best P=4, S=3.127, E=78.17%; N=1024 best P=8, S=3.623, E=45.29%. P=8 for N=512 degrades to S=2.291. Lynn local tests at P=1–4 show speedups near 3 at P=4 for both decompositions; at N=8192 strips take 0.310 s vs blocks 0.347 s (30 steps). Locality and MPI overhead matter.

### Lea distributed strips, 50 steps, one rank per VM

| N | P | Median total (s) | Min–max (s) | Compute (s) | Comm. (s) |
|---:|---:|---:|---:|---:|---:|
|2048|2|7.297|6.906–7.478|0.435|7.153|
|2048|3|7.261|7.223–11.460|0.292|7.155|
|8192|2|32.548|25.841–46.290|6.785|30.629|
|8192|3|32.107|27.975–33.606|4.412|31.328|

Twelve completed runs; computation decreases as ranks increase, but communication dominates, and median total differences are smaller than run variability. The ratios of median communication to median total are about 94–99%, not per-run share averages. Earlier N=512 medians P=1/2/3 were 0.00748/4.248/4.793 s; N=1024: 0.03570/4.683/4.358 s. These are earlier configurations, not controlled comparisons with later runs.

### Placement and weak scaling

| N | P=4 node / slot (s) | P=8 node / slot (s) |
|---:|---:|---:|
|512|4.301 / 0.00732|4.311 / 0.00527|
|2048|7.076 / 0.131|9.578 / 0.0938|
|8192|40.808 / 2.045|37.462 / 1.493|

Historical 8-vCPU placement study: `--map-by node` spreads ranks round-robin; `--map-by slot` fills each node before the next. A strip boundary between two ranks on different VMs costs remote traffic, while same-VM neighbours can use shared memory. Slot mapping concentrated ranks locally in that allocation. This does not establish that slot is always optimal. Do not reuse the old eight-slot allocation on the current four-vCPU guest.

Lea weak scaling: (P,N,time)=(1,257,0.003922 s), (2,363,3.505 s), (3,444,3.665 s). Interior workload per rank is roughly fixed, N−1 proportional to sqrt(P). Efficiency T1/TP drops to about 0.112% and 0.107%. Lynn local weak study is much closer to ideal at P=2 and at the alternate P=3,N=1770; P=3,N=1774 was anomalous and retained as such, P=4 time increases to ~0.99 s vs ~0.69 s at P=1. Weak scaling tests work per rank, not fixed total workload.

### Lynn's matched comparative study

At N=8192, P=4, two-VM historical node/slot comparison: strips 24.6/0.50 s, blocks 13.6/0.56 s. A separate same-session placement experiment reduced strips 27.7 to 17.8 s when crossing boundaries were reduced; blocks were 16.3–17.3 s. This supports traffic-volume and placement explanations, not a universal crossover.

Three-VM bracketed blocks/strips/blocks measurements (50 steps, each median of three):

| N | P | Blocks before (s) | Strips (s) | Blocks after (s) |
|---:|---:|---:|---:|---:|
|512|6|9.787|16.408|15.715|
|512|8|8.808|10.130|18.269|
|2048|6|11.804|30.073|19.553|
|2048|8|13.163|31.618|33.428|
|8192|6|34.098|111.899|58.039|
|8192|8|53.922|125.407|55.018|

Network state changed; bracket values are not interchangeable. At N=8192 blocks are faster in both brackets, but exact speedup is session-dependent. Separate 3-VM strong scaling for P=1,2,3,4,6 shows distributed slower than local for tested N=512/2048/8192. At N=8192 blocks P=1 1.631 s, P=6 47.520 s (S=0.0343). No measured distributed-vs-local crossover. Sources: `results/performance/lynn_3vm_pair_{blocks,strips,blocks2}.csv`, `lynn_3vm_scaling_{blocks,strips}.csv`, `lynn_strong_local_heat-lynn.csv`, `lynn_weak_local_heat-lynn.csv`, `lea_placement_summary/placement_summary.csv`, `lea_strips_scaling_summary/`, `lea_final_summary/`.

## E. Model and mandatory questions

Let c be seconds per interior update. For an ideal homogeneous system, per-step Tcomp≈cL²/P. An interior strip exchanges two rows of N+1 doubles: Tcomm≈2[ts+8(N+1)tw]. For a rectangular block, approximate Tcomm≈2[ts+8 nx tw]+2[ts+8 ny tw], with local widths nx, heights ny; actual edge ranks have fewer neighbours. For square blocks nx≈ny≈L/sqrt(P). P=1 has no real halo traffic. This is a critical-path approximation; use actual per-rank neighbours and local/remote link parameters for placement-aware prediction. Do not double count send and receive if modeled as simultaneous full-duplex phases. Per-step T≈Tcomp+Tcomm; K steps multiply by K. The original model uses Lynn's earlier fit ts=8.4247 ms, tw=2.14708e-6 s/B, c=0.596 ns/point. New pairwise fits above are separate sessions and should not silently replace that calibration.

### Part 3: prediction and check

| N | P | Model strips / blocks (ms/step) | Predicted faster | Measured comparison |
|---:|---:|---:|---|---|
|512|4|34.44 / 51.29|Strips|Small-grid noisy; not robust|
|2048|4|87.79 / 104.6|Strips|Two-VM blocks often faster; model misses placement|
|8192|4|308.2 / 325.1|Strips|24.6 vs 13.6 s in historical two-VM study|
|512|8|34.42 / 46.88|Strips|Three-VM brackets disagree|
|2048|8|87.48 / 86.75|Blocks narrowly|Three-VM brackets disagree|
|8192|8|303.2 / 249.7|Blocks|125.4 vs 53.9–55.0 s, brackets|

The prediction is based on the measured-session model, not a claim that the P=4 and P=8 measurements share the same network. Corner ghosts question answered in Section C. Source: `results/performance/lynn_prediction_measured_3vm.txt`, `lynn_3vm_pred_vs_meas.png`.

### Part 4: four required answers

1. When does distribution pay off? No measured crossover for N<=8192 in the tested distributed scaling series. The original model also predicts speedup <1 for these sizes. It predicts blocks vs strips crossover near N=1982 at P=8 and N=2951 at P=6; these are decomposition crossovers, not local-vs-distributed crossovers. No reliable measured local-vs-distributed crossover should be extrapolated from missing data.

2. Why do model and measurement disagree? Relay/direct path changes, shared uplink contention, differing node compute rates, cache/memory effects and rank placement violate homogeneous independent-link assumptions. For example at P=8,N=8192 the model predicts 50*0.3032=15.16 s strips and 50*0.2497=12.49 s blocks; measured bracketed times are much larger. This is model-vs-measurement comparison, not evidence of a fixed error under identical network conditions. P=4 blocks beat the model's strip preference in the cited two-VM study because fewer remote bytes and shared links matter.

3. Real cluster ts≈1 microsecond? Holding slow measured tw fixed, at N=8192,P=8 blocks predicted S≈0.19, still below 1. With both ts=1 microsecond and 1 GB/s bandwidth, predicted S≈7.84, E≈98%, and communication share≈2%; this second scenario changes two parameters. Predictions, not measurements. At N=512,P=8 blocks S≈5.26 in the fast-link scenario. See `lynn_prediction_ts1us.txt` and `lynn_prediction_ts1us_bw1GBs.txt`.

4. Advice for Tailscale: use one VM for small/moderate jobs, prefer locality-aware rank placement, avoid oversubscription, check direct vs DERP before and after every run, measure all links and use blocks when large remote halos dominate. Increase N only within memory and stability constraints; use checkpointed raw outputs. If performance matters, use a stable wired/direct high-bandwidth network. Distributed execution here demonstrates correctness and communication costs, not guaranteed acceleration.

## F. Contributions, limitations and submission

Karl: mathematical tasks, serial reference, verification/stability/convergence and independent validation. Lea: cluster coordination, network benchmarking, 1D strips, halo exchange/reconstruction, correctness, strong/weak scaling, placement, raw evidence, analysis and selected serial baselines. Lynn: Cartesian blocks, verification, local and distributed comparative study, model predictions and visualization. Each member maintains a VM. GPU optional extension not attempted.

Coverage is partial where required large-message sweeps, all-slot strong scaling, matched serial baselines on every VM, and complete network metadata are absent. Recurrent guest soft lockups were observed; their root cause is not established. Raw successful and failed runs are retained, and regenerated Lea final summaries were verified byte-for-byte. No omitted measurements are fabricated. Final figures, exact source paths and raw logs are in the merged PRs #1, #8, #12–14. The background solutions PDF must be independently checked against all nonoptional tasks. Full verbatim LLM transcripts and metadata (including unused interactions) must be supplied separately; the current Member 2 index is not a complete transcript. The final team must review and approve the report, compare Lynn's independent version, confirm physical network details, and rehearse the 10-minute three-VM Cases 1 and 2 demo with heatmaps and changing N/P. This is a review candidate, not a claim of fully satisfied submission requirements.
