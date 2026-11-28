# Cluster evidence from heat-lynn (Lynn)

Date: 2026-11-27 · Git commit: 78694de · Host: UTM VM on Apple M5 (aarch64), 4 vCPU

| Check | Status | Evidence |
|---|---|---|
| Passwordless SSH from heat-lynn to heat-karl and heat-lea | PASS | lynn_ssh_passwordless_test.txt |
| `mpirun hostname`, 14 ranks (4 lynn + 2 karl + 8 lea) | PASS | lynn_mpirun_hostname_14ranks.txt |
| MPI hello world, 14 ranks across 3 VMs | PASS | lynn_mpirun_hello_14ranks.txt, lynn_mpi_hello.cpp |
| Tailscale path heat-lynn to heat-karl | DERP (Paris), 105-190 ms round trip, direct not established | lynn_ping_lynn_karl.txt |
| Tailscale path heat-lynn to heat-lea | DERP (Paris), 105-143 ms round trip, direct not established | lynn_ping_lynn_lea.txt |

Notes:
- `tailscale ping` exits with status 1 when no direct connection is established. The pongs show the peer is reachable through the relay.
- Not tested from my side: SSH from heat-karl or heat-lea back to heat-lynn, and heat-karl to heat-lea.
- Architecture mix: heat-lynn is aarch64; heat-karl and heat-lea are x86_64. Binaries are compiled on each VM with -O2 -ffp-contract=off.
- Hostfile used: lynn_hostfile.txt. Machine specs: lynn_heat-lynn_specs.txt. Network check: lynn_netcheck.txt.
