# Final Distributed Experiments - Member 2 (Lea)

## Contributors

- Member 1 - Karl: mathematical formulation, serial solver and numerical validation.
- Member 2 - Lea: cluster infrastructure, MPI communication, network characterization and 1D strip decomposition.
- Member 3 - Lynn: 2D block decomposition and comparative performance analysis.

## Experimental session

Date: 30 November 2026.

This evidence supplements the earlier Member 2 experiments.

## Correctness

Twelve additional distributed correctness tests passed.

Configurations:
- Cases: 1, 2 and V.
- Grid parameters: N=8 and N=17.
- MPI process counts: P=2 and P=4.

The distributed strip results were bit-for-bit identical
to the serial reference for these configurations.

## Distributed performance

- Solver: 1D MPI strips.
- Case: 2.
- Grid parameters: N=2048 and N=8192.
- Process counts: P=2 and P=3.
- Iterations: 50.
- Stability parameter: r=0.2.
- Three repetitions per configuration.
- Twelve completed measurements.

| N | P | Median runtime (s) |
|---|---|---|
| 2048 | 2 | 7.297 |
| 2048 | 3 | 7.261 |
| 8192 | 2 | 32.548 |
| 8192 | 3 | 32.107 |

Increasing the process count reduced computation time.
However, inter-machine communication dominated execution
and limited the observed overall performance improvement.

Runtime differences must be interpreted alongside
the variability between repetitions.

## Network characterization

All three inter-machine links were measured using MPI
ping-pong, from 8 bytes to 1 MiB.

| Pair | Startup latency (ms) | Bandwidth (MB/s) | R-squared |
|---|---|---|---|
| Lea-Karl | 21.366 | 0.468 | 0.9581 |
| Lea-Lynn | 41.686 | 0.391 | 0.9722 |
| Karl-Lynn | 20.328 | 0.522 | 0.9998 |

A total of 54 message-size measurements were validated.

Startup latency is estimated from small messages.
Transmission cost is estimated from large-message regression.
The fitted regression intercept is reported separately.

## Figures

- final_distributed_runtime.png: median runtime and observed range.
- final_computation_communication.png: computation and communication comparison.
- final_network_pingpong.png: measured communication time versus message size.
- final_network_latency.png: startup latency comparison.
- final_network_bandwidth.png: effective bandwidth comparison.
- final_network_regression.png: large-message regression diagnostics.

## Reproduction

From this directory:

    python3 summarize_final_experiments.py
    python3 plot_final_experiments.py

All four regenerated CSV files were verified to be
byte-for-byte identical to the previously generated summaries.

## Limitations

- Heterogeneous virtual machines and variable network conditions.
- Recurrent guest kernel soft lockups interrupted some experiments.
- Lea-Lynn large-message measurements survived through 8 MiB.
- The incomplete large-message sweep is retained separately.
- No missing measurements were fabricated.
- Communication and computation timings are not necessarily additive.
- Full performance coverage must be assessed separately.
- Comparisons with 2D blocks require compatible experimental conditions.
- Network identifiers were sanitized in the repository copies.
- Original experimental archives remain preserved separately.
- Scripts containing hostname aliases require appropriate host resolution.
