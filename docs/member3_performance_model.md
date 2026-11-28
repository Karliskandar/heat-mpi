# Member 3: performance model (strips vs 2D blocks)

Status: provisional. The model is complete; the parameters ts and tw are replaced by the measured cross-VM values once the ping-pong table exists.

## Symbols

N grid intervals ((N-1)^2 interior points), P processes, tc time for one grid-point update, ts message latency, tw time per byte, (py, px) the process grid (py blocks along j, px along i). Doubles are 8 bytes.

## Per-step model (interior rank, all neighbours present)

    T_comp = tc * (N-1)^2 / P
    one halo phase (one MPI_Sendrecv pair) = ts + m * tw      (m = message bytes, full duplex assumed)

Strips (py = P, px = 1): two row phases of 8(N-1) bytes.

    T_comm(strips) = 2 * (ts + 8 (N-1) tw)

Blocks (py x px): two row phases of 8(N-1)/px bytes (if py > 1) and two column phases of 8(N-1)/py bytes (if px > 1).

    T_comm(blocks) = 2 (ts + 8 (N-1)/px tw) + 2 (ts + 8 (N-1)/py tw)
    square layout:   4 ts + 32 (N-1) tw / sqrt(P)

    T_step = T_comp + T_comm            (no overlap of communication and computation)
    S(P) = T1 / T_step with T1 = tc (N-1)^2,   E(P) = S(P) / P
    weak scaling: keep (N-1)^2 / P fixed and let N grow with P.

## Strips versus blocks

Time of the halo phases (each phase costs ts + bytes * tw):

    strips (P x 1):         2 ts + 16 (N-1) tw
    blocks, square layout:  4 ts + 32 (N-1) tw / sqrt(P)

Square blocks move less data than strips only when sqrt(P) > 2, i.e. P > 4. A 2x2 layout moves exactly as much as strips and sends twice as many messages, so it is never faster. For a non-square layout the crossover is where the saved volume pays for the extra latency; for P = 8 (4 x 2 blocks):

    blocks win when N > 1 + ts / (2 tw)

`scripts/model_predict.py` computes the crossover for any P. Below the crossover strips are predicted faster (latency dominates), above it blocks. A high-latency link (Tailscale through a relay) pushes the crossover up.

## Assumptions and limits

- Full-duplex links, no contention, and every halo crossing a VM boundary pays the network cost. In a real run, rank placement (`--map-by node` or `slot`) decides which halos cross VMs; same-VM halos are much cheaper.
- The slowest (interior) rank sets the pace; edge ranks send fewer messages.
- Not modelled: strided packing of block columns, memory-bandwidth contention, and the compute-time effect of the block shape (measured at N=8192, P=4 on one VM: 2x2 blocks were about 8% slower than strips, almost all of it in compute time).

## Parameters and where they come from

- tc: serial baseline on heat-lynn (ARM VM), about 0.36 to 0.45 ns per grid point per step (`results/performance/lynn_baseline_heat-lynn.csv`). Other VMs need their own tc.
- ts, tw (same machine, shared memory): Leah's fit `results/network/member2_wsl_*_fit*.txt` on branch mpi-strips: ts about 0.23 us, tw about 7.5e-11 s/byte. Not representative of Tailscale.
- ts, tw (Tailscale): to be measured with the ping-pong program across the VM pairs. `tailscale ping` showed round trips of roughly 105 to 190 ms through relays, so a one-way latency of the order of 50 ms is expected.

## How to use

    python3 scripts/model_predict.py --ts 0.05 --tw 1e-7 --tc 4.5e-10 --Ps 4 8 --Ns 512 2048 8192
