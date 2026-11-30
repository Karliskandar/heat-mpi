# Heat MPI — Shared Testing Tracker

Last audit: 2026-11-30
Reference main commit: 3c291a0

## Ownership and evidence policy

This tracker distinguishes implementation ownership, experiment execution and final analysis. The team retains its original division of work:

- **Member 1 — Karl:** Part 1, mathematical background, serial reference, numerical verification, convergence and stability; independent cross-validation and integration coordination.
- **Member 2 — Lea:** Parts 0 and 2, cluster/network coordination, MPI communication tools, 1D strips, local and distributed strip correctness, communication benchmarks and associated 1D measurements.
- **Member 3 — Lynn:** Part 3, 2D blocks and correctness; Part 4 comparative performance methodology, strong/weak scaling, performance model, visualization and interpretation, using measurements from all members.
- **Part 4 is collaborative:** Lea owns the 1D datasets she produces, Lynn owns the 2D and comparative datasets she produces, and Karl owns his serial reference measurements. Lynn coordinates the final comparison. Each member remains credited for the experiments they actually execute, including independent checks and cross-decomposition measurements.

This is an operational division of work, not a change to the professor's requirements. All required configurations must still be covered.

## Status definitions

- DONE: evidence available on main and inspected.
- REVIEW: evidence on a feature branch or requiring verification.
- REPORTED: completed or attempted by a member; raw evidence not yet integrated.
- PARTIAL: some configurations completed; remaining configurations still required.
- TODO: evidence not yet confirmed.

## Part 0 — Cluster and Network (Member 2 lead)

| Test / deliverable | Primary owner | Actual contributor(s) | Status / evidence |
|---|---|---|---|
| Three-VM infrastructure, SSH, Tailscale, Open MPI | Lea (coordination); each member configures own VM | Lea, Karl, Lynn | DONE — cluster launcher and Member 2 Allreduce evidence; individual setup evidence may still need review |
| Three-VM MPI launcher and 14-process launch | Lea / Team | Team | DONE — `results/cluster/mpi_three_vm_launch.txt`, `mpi_14_process_launch.txt` |
| Three-VM MPI Allreduce; mixed x86-64/ARM64 | Lea | Lea, with Karl and Lynn hosting ranks | DONE — `results/member2/allreduce_3nodes.txt` (PR #1) |
| Three-VM MPI Hello World / setup evidence | Lea / Team | Lynn (additional evidence) | DONE — PR #3 merged; results/cluster/lynn_cluster_summary.md and 14-rank MPI Hello World evidence |
| Local WSL ping-pong baseline and fitting tools | Lea | Lea | DONE — three sweeps and fits in `results/network/member2_wsl_*`; PR #1 |
| Local ping-pong inside each Ubuntu VM | Each VM owner; Lea coordinates | Each VM owner | TODO — inventory existing measurements first |
| Lea–Karl inter-VM ping-pong | Lea coordinates; Karl assists | Lea (optimized sweep); Karl (VM participant) | PARTIAL — Lea completed one optimized 8 B–1 MiB sweep; raw CSV and fitted parameters pending upload; Karl has not yet completed a separate confirmed benchmark |
| Lea–Lynn inter-VM ping-pong | Lea / Lynn | Pending | TODO |
| Karl–Lynn inter-VM ping-pong | Lea coordinates; Karl / Lynn execute | Lynn | PARTIAL — Lynn–Karl sweep 8 B–256 KiB (stopped at 256 KiB: larger messages take about 35 s each at about 0.47 MB/s); fit ts = 8.42 ms, tw = 2.147e-6 s/B, 0.466 MB/s; `results/network/lynn_karl_20261129T164909Z_*`; PR #13 |
| Final pairwise latency, inverse bandwidth and bandwidth estimates | Lea | Team supplies measurements | TODO — preserve raw CSV, fit range, repetitions, placement and network condition; distinguish WSL, VM-local and inter-VM results |

## Part 1 — Serial and Numerical (Member 1)

| Test / deliverable | Primary owner | Actual contributor | Status / evidence |
|---|---|---|---|
| Serial solver and regression tests | Karl | Karl | DONE — `results/serial/` |
| Stability experiment | Karl | Karl | DONE — `results/serial/` |
| Convergence study | Karl | Karl | DONE — `results/serial/` |
| Background numerical tasks | Karl | Karl | DONE — `results/background_tasks/` |
| Serial reference for performance comparison | Karl | Karl; each VM owner may measure locally | PARTIAL — existing serial timings and Lynn's local baseline; confirm matched configurations and timing scope |

## Part 2 — 1D Strips (Member 2)

| Test / deliverable | Primary owner | Actual contributor | Status / evidence |
|---|---|---|---|
| 1D strip implementation, uneven partition, halo exchange, reconstruction and timing instrumentation | Lea | Lea | DONE — PR #1, merge `9df98bc`; `src/heat_strips.cpp`, `src/strip_grid.hpp` |
| Original local WSL correctness, Cases 1/2/V | Lea | Lea | DONE — 48/48, `results/member2/mpi_correctness_wsl.txt`; branch retest also 48/48 |
| Local halo debugging and serial regression | Lea | Lea | DONE — `results/member2/halo_debug*.txt`, `serial_regression_wsl.txt` |
| Independent Ubuntu local correctness | Lea (solver); Karl (review) | Karl | DONE — independent 48/48 plus 2/2 smoke; `results/strips/karl_local_validation.md`, PR #4; not a second implementation or a distributed test |
| Three-VM distributed correctness | Lea | Lea, with Karl and Lynn hosting ranks | DONE — 6/6, Cases 1/2/V, N=8,17, P=3; `results/member2/mpi_correctness_3nodes.txt` |
| Three-VM halo debugging | Lea | Lea, with Karl and Lynn hosting ranks | DONE — `results/member2/halo_debug_3nodes.txt` |
| Other required distributed P=2,4 cases and mixed-architecture comparison criteria | Lea; Karl assists with serial reference | Team | REVIEW — check actual correctness outputs and project specification before rerunning |
| Distributed N=128,512,1024 solver execution | Lea | Lea, with Karl hosting ranks | REPORTED — performance pilots listed below; successful execution alone is not a numerical reference comparison |

## Part 3 — 2D Blocks (Member 3)

| Test / deliverable | Primary owner | Actual contributor | Status / evidence |
|---|---|---|---|
| 2D block implementation, Cartesian topology, derived column datatypes and halo exchange | Lynn | Lynn | DONE — PR #8 merged; src/heat_blocks.cpp, src/block_grid.hpp and docs/member3_blocks.md |
| Local 60-case correctness | Lynn | Lynn | DONE — 60/60 byte-for-byte comparisons; results/blocks/lynn_blocks_vs_serial.txt |
| Halo debugging and visual evidence | Lynn | Lynn | DONE — results/blocks/ halo diagnostics, decomposition figure and heatmap |
| Independent correctness review | Lynn (solver); Karl (review) | Karl | DONE — 13/13 local tests passed on heat-karl (x86-64); results/blocks/karl_local_validation.md |
| Multi-VM numerical correctness | Lynn; Karl assists with reference, Lea with cluster | Lynn (blocks on 3 VMs) | DONE — blocks 12/12 bitwise identical to serial on heat-lynn + heat-karl + heat-lea, Cases 1/2/V, N=8,17, P=3,6; `results/blocks/lynn_blocks_3vm_correctness_rerun.txt`, `lynn_blocks_3vm_correctness.png`; PR #13 and the 3-VM PR |

## Part 4 — Performance (collaborative; Lynn coordinates final analysis)

| Experiment / deliverable | Primary owner / contributor | Status / evidence |
|---|---|---|
| Lea's local 1D N=128 pilots | Lea | REPORTED — six measurements, P=1,2, 10 steps |
| Lea's preliminary 1D scaling and P=8 scheduling investigation | Lea | REPORTED — nine completed N=512 default-setting measurements, interrupted P=8 run and successful yielding diagnostic; keep separate |
| Lea's controlled local 1D strong scaling | Lea | REPORTED — 24 measurements, N=512,1024, P=1,2,4,8, 50 steps, three repetitions, MPI yielding enabled; raw CSV and summary backed up, pending upload |
| Lea's local 1D scaling analysis | Lea | REPORTED — median times, speedup and efficiency; P=1 MPI baseline; best tested P=4 for N=512 (3.13x), P=8 for N=1024 (3.62x) |
| Lea's two-machine 1D N=128 experiments | Lea (Karl hosts rank) | REPORTED — one pilot plus three repetitions, 10 steps |
| Lea's two-machine 1D N=512 and N=1024 pilots | Lea (Karl hosts rank) | REPORTED — one run per N, 50 steps |
| Lynn's local serial/compute baseline | Lynn | DONE — results/performance/lynn_baseline_heat-lynn.csv and raw results |
| Lynn's local comparative strong scaling (strips AND blocks) | Lynn | DONE — results/performance/lynn_strong_local_heat-lynn.csv, raw results and plot |
| Lynn's local comparative weak scaling (strips AND blocks) | Lynn | DONE — results/performance/lynn_weak_local_heat-lynn.csv, raw results and plot; anomaly documented |
| Lynn's process-grid shape study and anomaly diagnostics | Lynn | DONE — results/performance/lynn_shape_study_N8192_P4.txt and lynn_anomaly_N1774_P3_diag.csv |
| Final controlled multi-VM 1D performance | Lea; Team assists | PARTIAL — pilots above; agree missing configurations with Lynn |
| Final controlled multi-VM 2D performance | Lynn; Team assists | DONE — 2 VMs: strips vs blocks, placement and dose-response studies (`results/performance/lynn_2vm_*`, PR #13); 3 VMs: strips vs blocks at P=6,8, N=512/2048/8192, bracketed blocks/strips/blocks with pings before/mid/after (`lynn_3vm_pair_*`, `lynn_net_*_3vm_pair_runs.txt`); 3-VM strong scaling P=1,2,3,4,6 (`lynn_3vm_scaling_*`). Network switched direct to DERP relay during the session; compare only within one state. Failed first attempt in `results/performance/failed_attempts/` |
| Final communication model parameters | Lea (measurement); Lynn (model integration) | PARTIAL — Lynn–Karl fit used by the model (ts = 8.42 ms, tw = 2.147e-6 s/B, tc = 0.596 ns/point); Lea's pairwise fits (Lea–Karl, Lea–Lynn, Karl–Lynn, VM-local) pending upload in PR #12 |
| Comparative 1D/2D model, speedup, efficiency, strong/weak scaling and graphs | Lynn (analysis lead); Lea and Karl supply datasets | PARTIAL — model predictions vs 2-VM and 3-VM measurements done (`lynn_prediction_*.{csv,txt}`, `scripts/plot_3vm.py`, `lynn_3vm_pred_vs_meas.png`, `lynn_3vm_scaling.png`), plus ts = 1 µs and 1 GB/s predictions; final calibration with Lea's pairwise fits pending |

Lea's local measurements and Lynn's comparative ARM-VM measurements are distinct datasets, not interchangeable duplicates: host, process counts, iteration counts and MPI settings differ. Preserve both and credit their respective contributors. Do not rerun either dataset merely because a different person coordinates the final analysis. Use matched workloads, timing definitions, compiler flags, placement and MPI settings for controlled comparisons; identify the serial versus P=1 MPI baseline. Keep preliminary network and scheduling results separate from final controlled results.

## Remaining actions

| Owner | Next action |
|---|---|
| Lea | Publish existing 1D raw logs, CSVs, summaries, quick ping-pong source and fit with configuration and source provenance; label diagnostics and incomplete runs. Coordinate final missing network and 1D distributed measurements. |
| Karl | Coordinate with Lea to obtain her existing Karl-Lea ping-pong CSV and benchmark configuration; provide matched serial reference timings where needed; independently validate the integrated 2D solver and verify the evidence inventory. |
| Lynn | Write the report sections (decomposition design and tests, performance, model, Part 3/4 answers, contributions); export LLM logs; rehearse the 3-VM demo. |
| Team | Synchronize source versions and executable paths; agree on required missing configurations against the project PDF; run final controlled tests on the same private network or hotspot when available. |

Use the directory conventions in `results/README.md`: new cluster/network evidence under `results/cluster/`, strip correctness under `results/strips/`, block correctness under `results/blocks/`, and performance datasets under `results/performance/`. Existing historical paths remain valid until a coordinated migration updates their references.

## Final Submission

| Deliverable | Owner | Status |
|---|---|---|
| Complete LLM logs as required by the professor and repository rules | Each member | TODO |
| Final report (each member contributes their sections; comparative analysis coordinated by Lynn) | Team | TODO |
| Three-VM demonstration | Team | TODO |

## Testing Rules

1. Check existing evidence before repeating a test; independent validation is useful when it checks a distinct environment or requirement.
2. Record one primary owner and actual contributor(s) per experiment. Review does not transfer implementation ownership.
3. Record hostnames, N, P, case, steps, source commit or exact source snapshot, compiler flags, MPI placement/settings, network type, run command and repetitions.
4. Preserve raw outputs, mark PASS/FAIL clearly and keep incomplete or diagnostic runs separate.
5. Do not treat local results as distributed evidence, or timing-only runs as numerical correctness tests.
6. Merge verified evidence through Pull Requests. Do not overwrite another member's results.
7. Update this tracker with evidence paths, commits and status when a requirement is verified.
8. Check the official project PDF before declaring a project checkpoint fully satisfied.
