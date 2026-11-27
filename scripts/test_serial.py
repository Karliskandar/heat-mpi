
from pathlib import Path
import subprocess
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXECUTABLE = ROOT / "build" / "heat_serial"


def run_solver(case, N, r, steps, output):
    command = [
        str(EXECUTABLE),
        "--case", str(case),
        "--N", str(N),
        "--r", str(r),
        "--steps", str(steps),
        "--decomp", "serial",
        "--out", str(output),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    assert len(result.stdout.splitlines()) == 1
    assert "decomp=serial" in result.stdout
    assert "P=1" in result.stdout

    assert output.stat().st_size == (N + 1) ** 2 * 8

    matrix = np.fromfile(output, dtype="<f8")
    return matrix.reshape((N + 1, N + 1))


with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)

    for case in ["1", "2", "V"]:
        N = 8
        output = folder / f"case_{case}.bin"

        u = run_solver(case, N, 0.2, 10, output)

        # Check expected boundary conditions
        if case == "1":
            assert np.all(u[0, :] == 1)
            assert np.all(u[-1, :] == 1)
            assert np.all(u[:, 0] == 1)
            assert np.all(u[:, -1] == 1)

        elif case == "2":
            assert np.all(u[0, :] == 1)
            assert np.all(u[-1, :] == 1)
            assert np.all(u[1:-1, 0] == 0)
            assert np.all(u[1:-1, -1] == 0)

        else:
            assert np.all(u[0, :] == 0)
            assert np.all(u[-1, :] == 0)
            assert np.all(u[:, 0] == 0)
            assert np.all(u[:, -1] == 0)

        # Symmetry checks
        assert np.allclose(u, u[::-1, :], atol=1e-12)
        assert np.allclose(u, u[:, ::-1], atol=1e-12)

        # Maximum principle for these stable test cases
        assert np.min(u) >= -1e-12
        assert np.max(u) <= 1.0 + 1e-12

        print(f"PASS: Case {case} boundaries, symmetry, range, binary output")

    # Compare with previously verified reference
    output = folder / "reference_check.bin"
    run_solver("V", 4, 0.2, 1, output)

    reference = ROOT / "results" / "serial" / "test_V_N4.bin"
    assert output.read_bytes() == reference.read_bytes()

    print("PASS: Exact binary reference comparison")

    # Reject an unstable time step
    result = subprocess.run(
        [str(EXECUTABLE), "--r", "0.2625"],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "r must satisfy" in result.stderr

    print("PASS: Unstable input rejected")

print("\nAll serial regression tests passed.")
