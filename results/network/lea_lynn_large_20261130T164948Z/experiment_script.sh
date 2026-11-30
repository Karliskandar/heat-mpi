#!/usr/bin/env bash
set -euo pipefail

cd "${HEAT_MPI_WORKDIR:-$HOME/heat-strips-validation}"

label="${1:?Provide experiment label}"
a="${2:?Provide first VM address}"
b="${3:?Provide second VM address}"

[[ "$label" =~ ^[A-Za-z0-9_-]+$ ]]

stamp=$(date -u +%Y%m%dT%H%M%SZ)

target="$PWD/results/network/${label}_large_$stamp"
work="/home/mpi/heat-pingpong-large-$stamp-$label"

mkdir -p "$target" "$work"

cp src/mpi_pingpong_large.cpp "$work/"
cp src/mpi_pingpong_large.cpp "$target/"
cp "$0" "$target/experiment_script.sh"

sha256sum "$target/mpi_pingpong_large.cpp" \
    > "$target/source_hash.txt"

local_ip=$(tailscale ip -4)

mpicxx -O3 -ffp-contract=off \
    "$work/mpi_pingpong_large.cpp" \
    -o "$work/mpi_pingpong_large"

for host in $(printf '%s\n' "$a" "$b" | sort -u); do

    if [[ "$host" != "$local_ip" ]]; then

        ssh -o BatchMode=yes -o ConnectTimeout=10 \
            "mpi@$host" "mkdir -p '$work'"

        scp "$work/mpi_pingpong_large.cpp" \
            "mpi@$host:$work/"

        ssh "mpi@$host" \
            "mpicxx -O3 -ffp-contract=off \
             '$work/mpi_pingpong_large.cpp' \
             -o '$work/mpi_pingpong_large'"

        ssh "mpi@$host" \
            "sha256sum '$work/mpi_pingpong_large.cpp'" \
            >> "$target/remote_hashes.txt"

    fi

done

if [[ "$a" == "$b" ]]; then
    hosts="$a:2"
    transport="self,vader"
    mapping="slot"
else
    hosts="$a:1,$b:1"
    transport="self,tcp"
    mapping="node"
fi

launcher=(
    mpirun -np 2
    --host "$hosts"
    --map-by "$mapping"
    --nooversubscribe
    --bind-to none
    --mca mpi_yield_when_idle 1
    --mca oob_tcp_if_include tailscale0
    --mca btl_tcp_if_include tailscale0
    --mca pml ob1
    --mca btl "$transport"
)

tailscale status > "$target/network_before.txt"

timeout 30s "${launcher[@]}" \
    --display-map hostname \
    > "$target/placement.txt" 2>&1

cat "$target/placement.txt"

printf '%q ' "${launcher[@]}" \
    "$work/mpi_pingpong_large" \
    > "$target/command.txt"

printf '\n' >> "$target/command.txt"

timeout --kill-after=15s 1800s \
    "${launcher[@]}" \
    "$work/mpi_pingpong_large" \
    2> "$target/stderr.txt" \
    | tee "$target/run1.csv"

tailscale status > "$target/network_after.txt"

test "$(wc -l < "$target/run1.csv")" -eq 5

echo "LARGE-MESSAGE BENCHMARK COMPLETED"
echo "Evidence directory: $target"
