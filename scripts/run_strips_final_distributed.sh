#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/heat-strips-validation"

LEA=heat-lea
KARL=heat-karl
LYNN=heat-lynn

stamp=$(date -u +%Y%m%dT%H%M%SZ)

target="$PWD/results/performance/lea_final_distributed_$stamp"

mkdir -p "$target"

echo "Evidence directory: $target"

printf 'N,P,run,status\n' > "$target/status.csv"

sha256sum src/heat_strips.cpp src/strip_grid.hpp \
    > "$target/source_hash.txt"

# Verify availability without launching benchmarks.
for host in "$KARL" "$LYNN"; do
    ssh -o BatchMode=yes -o ConnectTimeout=5 \
        "mpi@$host" 'hostname; nproc' \
        >> "$target/cluster.txt"
done

# Stop if another benchmark is running.
check_idle() {
    if ps -eo comm= | grep -Eq \
        '^(heat_strips|heat_blocks|mpirun|orterun|mpi_pingpong)'; then
        echo "Benchmark already active."
        return 1
    fi
}

check_idle

for host in "$KARL" "$LYNN"; do
    ssh -o BatchMode=yes -o ConnectTimeout=5 \
        "mpi@$host" \
        'if ps -eo comm= | grep -Eq "^(heat_strips|heat_blocks|mpirun|orterun|mpi_pingpong)"; then exit 1; fi'
done

for N in 2048 8192; do
    for P in 3 2; do

        if [ "$P" -eq 3 ]; then
            hosts="$LEA:1,$KARL:1,$LYNN:1"
        else
            hosts="$LEA:1,$KARL:1"
        fi

        for run in 1 2 3; do

            name="strips_N${N}_p${P}_run${run}"

            echo "=== $name ==="

            printf '%s,%s,%s,STARTED\n' \
                "$N" "$P" "$run" \
                >> "$target/status.csv"

            sync

            if timeout --kill-after=5s 120s \
                mpirun -np "$P" \
                --host "$hosts" \
                --map-by node \
                --nooversubscribe \
                --bind-to none \
                --display-map \
                --mca mpi_yield_when_idle 1 \
                --mca oob_tcp_if_include tailscale0 \
                --mca btl_tcp_if_include tailscale0 \
                --mca pml ob1 \
                --mca btl self,vader,tcp \
                ./build/heat_strips \
                --case 2 \
                --N "$N" \
                --r 0.2 \
                --steps 50 \
                --decomp strips \
                > "$target/$name.txt" \
                2> "$target/${name}_stderr.txt"
            then

                if grep -q '^decomp=strips ' \
                    "$target/$name.txt"; then

                    printf '%s,%s,%s,COMPLETE\n' \
                        "$N" "$P" "$run" \
                        >> "$target/status.csv"

                    sync

                    cat "$target/$name.txt"

                    echo "CHECKPOINT SAVED: $name"
                else
                    printf '%s,%s,%s,INVALID\n' \
                        "$N" "$P" "$run" \
                        >> "$target/status.csv"

                    sync
                    exit 1
                fi

            else
                rc=$?

                printf '%s,%s,%s,FAILED_%s\n' \
                    "$N" "$P" "$run" "$rc" \
                    >> "$target/status.csv"

                sync

                echo "FAILED: $name"
                echo "Previous measurements preserved."
                exit "$rc"
            fi

        done
    done
done

echo "=== FINAL DISTRIBUTED EXPERIMENTS COMPLETED ==="

grep -c ',COMPLETE$' "$target/status.csv"

echo "Evidence directory: $target"

sync
