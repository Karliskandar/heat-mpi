# Parallel 2D Heat Diffusion with MPI — Final report
**Working draft — 28 November 2026.** Team review required; not the final PDF. Target: at most 10 pages plus appendices. Source: course project specification §§3–10 and numerical background Tasks 5.2, 6.3, 6.7, 7.2, 8.2. Replace pending entries only with verified evidence. No optional CUDA implementation planned.

## A. Cluster and communication
Three Ubuntu VMs on a private Tailscale network, using Open MPI, SSH public-key authentication and TCP on tailscale0. The participating machines are heat-lea (x86-64, 8 vCPUs, 6 GB RAM, Intel Core Ultra 9 275HX host), heat-karl (x86-64, 2 vCPUs), and heat-lynn (ARM64, 4 vCPUs). Confirm remaining hardware, hypervisor, OS versions and RAM with each owner. Total configured capacity: 14 ranks without oversubscription; a rank is a process, not a physical machine or core. Each architecture builds its own executable from the same sources with C++17, optimization and -ffp-contract=off.
The 14-rank launch and the 3-rank Allreduce (sum=6) are recorded in [cluster evidence](../results/cluster/) and [Member 2 evidence](../results/member2/allreduce_3nodes.txt). A subsequent six-rank launch (two per VM, sum=21) and solver pilot were observed in terminal output; archive integration pending.

For a message of m bytes, t_msg = t_s + m t_w, where t_s is seconds and t_w is seconds/byte; B = 1/t_w bytes/s. Ping-pong measures half the mean round-trip time, an estimate of one-way time. The required sweep spans 8 B–16 MB on the same VM and between each pair. Distinguish shared memory, direct Tailscale and DERP relay conditions. The local WSL datasets are in [network results](../results/network/). Preliminary Lea–Karl shortened 8 B–1 MiB run yielded t_s=15976.3 microseconds, t_w=5.20691e-6 s/B and B=0.192052 MB/s (decimal); source/evidence upload and network classification pending. Do not treat a shortened sweep or aborted run as the full required benchmark. Preliminary Lea-VM shared-memory fits vary considerably across three runs; keep raw results and document fit range, repetitions, median and spread.
| Pair/environment | t_s | t_w | Bandwidth | Status |
|---|---|---|---|---|
| WSL local | Pending extraction | Pending | Pending | Three saved sweeps |
| Lea VM local | Pending audited table | Pending | Pending | Three shortened sweeps observed |
| Karl VM local | Pending | Pending | Pending | Confirm owner evidence |
| Lynn VM local | Pending | Pending | Pending | Confirm owner evidence |
| Lea–Karl | 15.9763 ms | 5.20691e-6 s/B | 0.192052 MB/s | Preliminary shortened run only |
| Lea–Lynn | Pending | Pending | Pending | Confirm owner evidence |
| Karl–Lynn | Pending | Pending | Pending | Confirm owner evidence |

Record the demo hotspot as a separate network condition, with short verification measurements if available; do not pool it with geographically distributed runs.

## B. Numerical method and verification
On the unit square, alpha=1 and h=1/N. There are (N+1)^2 grid nodes and (N-1)^2 interior nodes. The explicit Euler/central-difference update is
`u_new(i,j) = (1-4r)u(i,j) + r*(u(i-1,j)+u(i+1,j)+u(i,j-1)+u(i,j+1))`,
where r=alpha*dt/h^2 and dt=r*h^2/alpha. Both buffers hold fixed Dirichlet boundaries; swap after every step rather than modifying the old time level in place. Von Neumann amplification G=1-4r[sin²(theta/2)+sin²(phi/2)], so stability requires 0<r<=1/4. Case 1 has four hot edges; Case 2 hot horizontal edges including corners and cold vertical edges excluding corners. Both begin cold inside. Case V has zero boundaries and sin(pi*x)sin(pi*y) initial interior, with exact solution sin(pi*x)sin(pi*y)exp(-2*pi²*t).
At T=0.05, r=0.2, the recorded convergence is:
| N | Steps | Infinity error | L2 error | Observed order |
|---:|---:|---:|---:|---:|
|16|64|0.00166337|0.000831685|—|
|32|256|0.000414182|0.000207091|2.00577|
|64|1024|0.000103442|0.0000517212|2.00144|
|128|4096|0.0000258542|0.0000129271|2.00036|
|256|16384|0.00000646314|0.00000323157|2.00009|

[Raw convergence table](../results/serial/convergence_V_table.csv) and [log-log figure](../results/serial/convergence_V_loglog.png). The observed order is approximately two. With fixed r, halving h quarters dt; error falls by about four. The separate stability experiment at N=64 and 300 steps gives maximum absolute temperature 0.696575 at r=0.25 and 2.53913e6 at r=0.2625, from [raw log](../results/serial/stability_run_log.txt) and [figure](../results/serial/stability_comparison.png). Normal solver rejects unstable r. The stability comparison uses equal steps, not equal physical time.

Independent review on 28 November: serial source blob 558f7c3d79cba72ac69834700e8ed402f0feb550 matched the supplied archive; compiled with g++ -std=c++17 -O2 -ffp-contract=off. Archived regression suite passed (reference path adapted to reorganized results). Independent NumPy stencil comparisons passed 27/27 for cases 1/2/V, N=4/8/17, steps=1/2/10, r=0.2, atol=2e-15, rtol=0. All five convergence cases reproduced the recorded error norms. This checks serial numerics, not the current full MPI build or every background task. The serial summary prints t_comp and t_comm=0 but not t_total; use t_comp as loop baseline explicitly or harmonize the field with Karl.

## C. MPI decompositions and correctness
Strips: let L=N-1, q=floor(L/P), b=L mod P. Rank k owns n_k=q+[k<b] rows starting at j_k=1+kq+min(k,b). Rank 0 is at the bottom. Local buffers are (n_k+2) by (N+1). Example N=8, P=3: ranks 0/1/2 own global rows 1–3, 4–5, 6–7. Physical ghost boundaries j=0 and j=8 stay fixed; internal ghosts are refreshed before each update. Source: [heat_strips.cpp](../src/heat_strips.cpp), [strip_grid.hpp](../src/strip_grid.hpp).
```text
top boundary j=8
rank 2 : owns 6,7       ghosts 5,8
rank 1 : owns 4,5       ghosts 3,6
rank 0 : owns 1,2,3     ghosts 0,4
bottom boundary j=0
```
Two MPI_Sendrecv calls exchange full contiguous rows of N+1 doubles, with MPI_PROC_NULL at physical edges. A blocking send-first chain can stall when buffering is insufficient; in a chain, a blocked send can delay posting the matching receive. Sendrecv allows matching sends/receives to progress without this dependency. MPI_Gatherv collects only owned rows on rank 0 using variable counts/displacements, and physical boundary rows are restored for binary output. MPI_Reduce with MPI_MAX reports the slowest accumulated times for total, compute and communication separately; these maxima need not be additive.
Blocks: a nonperiodic Cartesian P_x by P_y grid partitions rows and columns, with four ghost edges. MPI_Type_vector describes noncontiguous columns; rows are contiguous. The five-point stencil uses axial neighbours only; diagonal ghost corners are unnecessary. A nine-point stencil would require diagonal information. Add final block implementation details, actual rank maps and verified block results after integration.
| Correctness check | Evidence | Result |
|---|---|---|
| Serial regression | results/serial/reorganization_regression_tests.txt | Passed |
| Strips WSL, cases 1/2/V, N=5/8/16/17, P=1/2/3/4 | results/member2/mpi_correctness_wsl.txt | 48/48 |
| Independent Karl local check | results/strips/karl_local_full_correctness.txt | 48/48 reported |
| Mixed three-VM strips, cases 1/2/V, N=8/17, P=3 | results/member2/mpi_correctness_3nodes.txt | 6/6 bitwise checks passed |
| Halo debugging | results/member2/halo_debug_3nodes.txt | Recorded |
| Blocks, local/distributed | Pending audit of Member 3 evidence | Pending |

## D. Performance and model
Use fixed steps per configuration, three repetitions minimum, median and spread; report execution placement and network conditions. Timings exclude initialization/output. The following observations are preliminary until the corresponding raw evidence is integrated and audited.
- Local strips, N=512, P=4: median speedup 3.13, efficiency 78.17%; P=8 is slower than P=4. N=1024, P=8: median speedup 3.62, efficiency 45.29%. Baseline is P=1 MPI, not dedicated serial.
- Distributed strips, P=2 and P=3, N=512 and 1024, 50 steps: three runs per configuration completed. Communication dominated. P=3 median totals approximately 4.793 s (512) and 4.358 s (1024). P=2 medians approximately 4.248 s and 4.683 s. The runs are separate sessions and network conditions can vary.
- Distributed weak scaling, P=1/2/3, N=257/363/444, 50 steps, three repeats: approximately constant interior workload per rank; median totals approximately 0.003922/3.505/3.665 s. Fixed steps, not fixed physical simulated time.
- P=6 (two ranks per VM), N=512, 10 steps: pilot total 1.12898 s, max communication 1.12763 s. This is not a three-repeat scaling point.
- N=2048 placement experiment, P=4/8, node/slot, 50 steps: script completion observed for 12 runs. Raw logs pending integration. For P=4, fill-first puts all ranks on Lea VM; observed node runs >7 s versus fill-first 0.101–0.183 s. Actual mapping and network snapshots must accompany the table.

Let c be seconds per interior node update. Approximate per-step computation c*L²/P for homogeneous ranks. For an interior strip, two sends and two receives of N+1 doubles occur per step; model two sequential full-duplex exchange phases as 2(t_s+8(N+1)t_w). For interior square blocks, four sends and four receives of about L/sqrt(P) doubles; approximate four phases as 4(t_s+8L/sqrt(P)t_w). Edge ranks have fewer real neighbours. The formula is a simplified critical-path estimate, not a count of all network messages. If using time per double rather than per byte, multiply fitted t_w by eight. For rectangular P_x by P_y grids use actual local row/column dimensions and map-specific intra/inter-VM costs. Use maximum over ranks for heterogeneous computation; blocking exchange includes waiting for slower ranks. For P=1, omit real halo transport.
Strips reduce startup phases; blocks reduce boundary length at large P. The communication/computation ratio for strips scales approximately as 2P(t_s+8(N+1)t_w)/(cL²), decreasing with N at fixed P. When t_s is high, strips may win despite larger messages; when bandwidth dominates, blocks can win for sufficiently large process grids. Predict and check P=4/8 at N=512/2048/8192 with actual fitted pairwise parameters, measured computation rates and matching placement. Plot predictions with measurements. For a hypothetical 1-microsecond latency, recompute holding other assumptions fixed. Quantitative crossover remains pending, not inferred from incomplete results.

Remaining report inputs: per-VM serial rates (N=512/1024/2048/4096/8192), full required strong-scaling sizes and rank counts, placement comparison, local weak scaling, all pairwise network fits, block results, model predictions, communication shares and final figures. For speedup define S=T1/TP; efficiency S/P. State baseline consistently. Since t_comp and t_comm are independent rank maxima, their sum may exceed t_total. Use t_comm/t_total as maximum accumulated exchange time relative to slowest loop, not a decomposition into additive portions.
Observed variability and kernel soft lockups interrupted some network benchmarks; preserve failed attempts separately, avoid claiming an established root cause. Remote network latency and relay overhead can outweigh CPU speedups. Prefer local ranks or a stable direct link for small grids; larger grids may amortize communication, but crossover requires measurements.

## E. Optional GPU
Not attempted; focus on mandatory CPU/MPI experiments.

## F. Contributions
Karl (Member 1): numerical background, serial reference, convergence/stability, verification tooling, independent local strip validation and integration coordination. Lea (Member 2): cluster/network coordination, 1D strips, halo exchange, reconstruction, correctness, communication benchmarking and 1D local/distributed performance measurements. Lynn (Member 3): 2D decomposition, corresponding correctness and performance experiments, visualization and comparative modelling coordination. Each member hosts their VM and supports shared tests. The final report and all claims must be reviewed by all three.

## Submission and demo gates (editorial checklist; remove from final report)
- Integrate raw evidence and reproducible scripts; verify same commit and per-architecture executables.
- Confirm current README documents all executables, hostfile and options.
- Complete background solutions PDF audit against every mandatory Task.
- Full LLM transcripts, prompts and responses verbatim, with metadata and file changes, must be appended to llm_log by participants; this draft does not constitute the interaction log.
- Rehearse Cases 1 and 2 live across all three VMs, show generated heat maps, change N/P, and verify numerical output. Confirm hotspot requirements.
- Export reviewed report to PDF (maximum 10 pages plus appendices); no PowerPoint required by written specification.
