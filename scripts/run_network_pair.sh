#!/usr/bin/env bash
# Usage: bash scripts/run_network_pair.sh LOCAL local-label
#     or bash scripts/run_network_pair.sh hostA,hostB pair-label
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:?provide LOCAL or hostA,hostB}; label=${2:?provide unique label}
[[ "$label" =~ ^[A-Za-z0-9_-]+$ ]] || { echo 'invalid label' >&2; exit 2; }
mkdir -p results/network
base="results/network/${label}_$(date -u +%Y%m%dT%H%M%SZ)"
if [[ "$mode" == LOCAL ]]; then
    launcher=(mpirun -np 2 --map-by slot)
else
    [[ "$mode" == *,* ]] || { echo 'provide two hosts separated by comma' >&2; exit 2; }
    launcher=(mpirun --host "$mode" --map-by node -np 2 --mca oob_tcp_if_include tailscale0 --mca btl_tcp_if_include tailscale0 --mca btl tcp,self)
fi
"${launcher[@]}" ./build/hello_mpi | tee "${base}_placement.txt"
for run in 1 2 3; do
    "${launcher[@]}" ./build/mpi_pingpong | tee "${base}_run${run}.csv"
done
python3 scripts/fit_network.py "${base}_run1.csv" | tee "${base}_fit1.txt"
python3 scripts/fit_network.py "${base}_run2.csv" | tee "${base}_fit2.txt"
python3 scripts/fit_network.py "${base}_run3.csv" | tee "${base}_fit3.txt"
