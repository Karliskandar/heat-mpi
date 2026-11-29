# MPI Communication Characterization

## Contributors

- Member 1 - Karl: numerical methods and serial solver.
- Member 2 - Lea: cluster infrastructure, MPI communication,
  network characterization and 1D strip decomposition.
- Member 3 - Lynn: 2D block decomposition and performance analysis.

This experimental contribution was performed by Member 2 - Lea.

## Objective

Estimate MPI communication parameters for the local virtual
machine and the distributed Lea-Karl connection.

The theoretical communication model is:

    T(m) = ts + m * tw

where:

- m: message size in bytes.
- ts: startup latency in seconds.
- tw: transmission cost in seconds per byte.
- B = 1 / tw: estimated effective bandwidth in bytes per second.

## Benchmark methodology

The MPI ping-pong benchmark uses exactly two MPI processes.

Rank 0 sends a message to rank 1, which sends a message back.

The round-trip time is measured using MPI_Wtime.
The estimated one-way time is half the mean round-trip time.

Message sizes range from 8 bytes to 1 MiB.

The benchmark includes warm-up exchanges before measurement.

## Experimental evidence

Five complete datasets are included:

- Three local VM runs on heat-lea.
- Two distributed runs between heat-lea and heat-karl.

Each complete dataset contains 18 message sizes.

One interrupted distributed dataset contains 10 message sizes.
It is retained for transparency but excluded from model fitting.

The local VM experiments use shared-memory MPI transport.
The distributed experiments use MPI communication over Tailscale.

The recovered datasets were collected on November 28, 2026.

## Dataset provenance

The original recovered files correspond to:

- local/run1.csv through local/run3.csv:
  lea_vm_local_quick_20261128T141905Z

- distributed/lea_karl_runA.csv:
  lea_karl_quick_run1.csv

- distributed/lea_karl_runB.csv:
  lea_karl_quick_20261128T134035Z/pingpong.csv

- diagnostics/lea_karl_interrupted.csv:
  lea_karl_quick_20261128T134612Z/run1.csv

Original measurement values are preserved.

Personal network endpoints and account information are not
included in this evidence directory.

## Parameter estimation

Startup latency is estimated as the median one-way time
for message sizes up to 256 bytes.

Transmission cost is estimated using an unconstrained
linear regression over message sizes of at least 131072 bytes.

    T_large(m) = intercept + tw * m

The regression intercept and the independently estimated
startup latency are reported separately.

Effective bandwidth in decimal MB/s is:

    bandwidth_MB_s = 1 / (tw * 1000000)

Regression quality is evaluated using R-squared.

## Findings

The distributed Lea-Karl experiments demonstrate substantially
higher communication latency and lower effective bandwidth
than the local shared-memory experiments.

Distributed large-message regression R-squared values exceed
0.99 in both complete runs.

Nevertheless, the two distributed bandwidth estimates differ
substantially, indicating variability in the measured connection.

Local shared-memory fits exhibit greater variability and
lower regression quality.

One local regression produces a negative fitted time at
the smallest message size included in the large-message fit.

This is a limitation of the unconstrained linear regression,
not a physically meaningful negative communication time.

The measurements help explain the communication-dominated
execution times observed in the distributed 1D experiments.

## Limitations

- Only two complete inter-machine datasets are available.
- Distributed measurements characterize the Lea-Karl link only.
- No equivalent validated measurements are included for
  the Lea-Lynn or Karl-Lynn links.
- Half the round-trip time estimates one-way latency under
  an approximate symmetry assumption.
- Effective MPI bandwidth is not equivalent to physical
  network link capacity.
- Network conditions may vary between measurements.
- A high R-squared does not establish network stability.
- The independently estimated startup latency and regression
  slope do not constitute a jointly fitted global model.
- Measurements were collected before the VM CPU reduction
  from eight to four virtual processors.
- These are not measurements from the shared-hotspot live demo.

## Evidence files

- local/: three complete local datasets.
- distributed/: two complete inter-machine datasets.
- diagnostics/: interrupted experiment.
- network_summary.csv: estimated parameters and fit diagnostics.
- source_hash.txt: benchmark source SHA-256.
- pingpong_latency.png: measured communication times.
- startup_latency.png: startup latency comparison.
- bandwidth.png: effective bandwidth comparison.
- distributed_regression.png: distributed model fits.

## Reproduction

From the repository root:

    sha256sum -c results/network/lea_pingpong_quick/source_hash.txt
    python3 scripts/summarize_pingpong_quick.py
    python3 scripts/plot_pingpong_quick.py

The analysis regenerates the parameter summary and figures
from measured data without requiring access to the cluster.
