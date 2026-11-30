#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/heat-strips-validation"

test "$(hostname)" = "heat-lea"
test -x build/heat_serial

target="$PWD/results/performance/lea_serial_baseline_$(date -u +%Y%m%dT%H%M%SZ)"

mkdir -p "$target"

{
    hostname
    nproc
    free -h
    uname -a
} > "$target/environment.txt"

sha256sum src/heat_serial.cpp build/heat_serial \
    > "$target/source_hash.txt"

cp scripts/run_lea_serial_baseline.sh "$target/"

echo "N,run,status" > "$target/status.csv"

for N in 512 1024 2048
do
    for run in 1 2 3
    do
        name="serial_N${N}_run${run}"

        echo "=== N=$N RUN=$run ==="

        echo "$N,$run,STARTED" >> "$target/status.csv"
        sync

        if timeout --kill-after=5s 30s \
            ./build/heat_serial \
            --case 2 \
            --N "$N" \
            --r 0.2 \
            --steps 50 \
            > "$target/$name.txt" \
            2> "$target/${name}_stderr.txt" &&
            grep -q '^decomp=serial ' "$target/$name.txt"
        then
            cat "$target/$name.txt"

            echo "$N,$run,COMPLETE" >> "$target/status.csv"
            sync

            echo "CHECKPOINT SAVED: $name"
        else
            echo "$N,$run,FAILED" >> "$target/status.csv"
            sync

            echo "STOPPED: Previous results preserved"
            echo "Evidence directory: $target"
            exit 1
        fi
    done
done

echo "=== SERIAL BASELINE COMPLETED ==="

cat "$target/status.csv"

echo "Evidence directory: $target"
