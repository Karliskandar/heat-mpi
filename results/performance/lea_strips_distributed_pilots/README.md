# Member 2 - Distributed 1D Performance Pilots

## Contributor

Lea Matta - Member 2

Karl participated by hosting the second MPI rank.

Experiment date: 2026-11-28

## Configuration

- Decomposition: 1D strips
- Machines: heat-lea and heat-karl
- MPI processes: 2
- Placement: one process per machine
- Case: 2
- r: 0.2
- Open MPI transport: TCP over Tailscale
- Process binding: none

## Experiments

- N=128, 10 steps: one pilot and three repetitions
- N=512, 50 steps: one pilot
- N=1024, 50 steps: one pilot

Total: six successful distributed timing runs.

## Execution command

    mpirun -np 2 \
      --host heat-lea,heat-karl \
      --map-by node \
      --bind-to none \
      --mca oob_tcp_if_include tailscale0 \
      --mca btl_tcp_if_include tailscale0 \
      --mca pml ob1 \
      --mca btl self,tcp \
      /home/mpi/heat-strips-validation/build/heat_strips \
      --case 2 --N N --r 0.2 --steps STEPS \
      --decomp strips

The command above uses hostname equivalents.
The original experiments used Tailscale IP addresses.

## Limitations

Network conditions varied during the experiments.
A direct Tailscale connection was observed after
some runs, but continuous direct connectivity
was not verified throughout every experiment.

These are preliminary distributed performance
measurements, not final controlled scaling results.

Successful timing runs are not a substitute for
numerical correctness tests against the serial solver.

Final repeated two-machine and three-machine
performance experiments remain pending.
