#!/usr/bin/env bash
set -euo pipefail

# Configure the shared experiment directory on all VMs.
cd "${HEAT_MPI_WORKDIR:-$HOME/heat-strips-validation}"

# Preserve host order and allocated slots for reproducibility.
: "${HEAT_MPI_HOSTS:?Set HEAT_MPI_HOSTS to the cluster host list}"

N="${1:-2048}"
STEPS="${2:-50}"

stamp=$(date -u +%Y%m%dT%H%M%SZ)
target="results/performance/lea_placement_N${N}_$stamp"

mkdir -p "$target"

sha256sum src/heat_strips.cpp src/strip_grid.hpp \
  > "$target/source_hash.txt"

for p in 4 8; do
    for placement in node slot; do
        for run in 1 2 3; do

            name="N${N}_p${p}_${placement}_run${run}"

            echo "STRIPS $name"

            tailscale status \
              > "$target/${name}_network_before.txt"

            timeout --kill-after=10s 120s mpirun -np "$p" \
              --host "$HEAT_MPI_HOSTS" \
              --map-by "$placement" \
              --display-map \
              --bind-to none \
              --mca mpi_yield_when_idle 1 \
              --mca oob_tcp_if_include tailscale0 \
              --mca btl_tcp_if_include tailscale0 \
              --mca pml ob1 \
              --mca btl self,vader,tcp \
              ./build/heat_strips \
              --case 2 --N "$N" --r 0.2 \
              --steps "$STEPS" --decomp strips \
              2>&1 | tee "$target/${name}.txt"

            grep -q '^decomp=strips ' \
              "$target/${name}.txt"

            tailscale status \
              > "$target/${name}_network_after.txt"

            sleep 2

        done
    done
done

echo "PLACEMENT EXPERIMENTS COMPLETED"
echo "Evidence directory: $target"
