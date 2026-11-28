"""Run the MPI-free strip numerical regression; this does not validate MPI itself."""
import subprocess
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    tmp = Path(d)
    exe = tmp / 'test_grid'
    subprocess.run(['c++', '-std=c++17', '-O2', '-ffp-contract=off', str(ROOT/'scripts/test_strip_grid.cpp'), '-o', str(exe)], check=True)
    count = 0
    for case_id, case in enumerate(['1','2','V'], 1):
        for n in [2, 5, 8, 16, 17]:
            for steps in [1, 10]:
                out = tmp/'ref.bin'
                subprocess.run([str(ROOT/'build/heat_serial'), '--case',case,'--N',str(n),'--r','0.2','--steps',str(steps),'--out',str(out)], check=True, stdout=subprocess.DEVNULL)
                for p in range(1,min(n-1,4)+1):
                    subprocess.run([str(exe),str(case_id),str(n),str(p),str(steps),str(out)],check=True)
                    count += 1
    print(f'PASS: {count} MPI-free strip emulation cases bit-for-bit identical to serial (not MPI execution).')
