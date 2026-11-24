
import argparse
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERIAL = ROOT / "build" / "heat_serial"
COMPARE = ROOT / "scripts" / "compare_mpi.py"


def execute(command):
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed: {shlex.join(command)}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Automate heat solver correctness comparisons."
    )

    parser.add_argument(
        "--candidate-template",
        required=True,
        help="Command template for the candidate executable",
    )
    parser.add_argument(
        "--decomp",
        choices=["serial", "strips", "blocks"],
        default="strips",
    )
    parser.add_argument(
        "--process-counts",
        nargs="+",
        type=int,
        default=[2, 3],
    )
    parser.add_argument(
        "--N-values",
        nargs="+",
        type=int,
        default=[16, 17],
    )
    parser.add_argument(
        "--cases",
        nargs="+",
        choices=["1", "2", "V"],
        default=["1", "2", "V"],
    )
    parser.add_argument("--r", type=float, default=0.2)
    parser.add_argument("--steps", type=int, default=10)

    args = parser.parse_args()

    if any(p < 1 for p in args.process_counts):
        parser.error("Process counts must be positive")

    if any(n < 2 for n in args.N_values):
        parser.error("N must be at least 2")

    if not (0 < args.r <= 0.25):
        parser.error("r must satisfy 0 < r <= 0.25")

    if args.steps < 1:
        parser.error("steps must be positive")

    for field in ["case", "N", "r", "steps", "out"]:
        if "{" + field + "}" not in args.candidate_template:
            parser.error(f"Template must contain {{{field}}}")

    total = 0
    passed = 0

    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)

        for case in args.cases:
            for N in args.N_values:

                reference = folder / f"serial_{case}_{N}.bin"

                serial_command = [
                    str(SERIAL),
                    "--case", case,
                    "--N", str(N),
                    "--r", str(args.r),
                    "--steps", str(args.steps),
                    "--decomp", "serial",
                    "--out", str(reference),
                ]

                try:
                    execute(serial_command)
                except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                    print(f"FAIL: Serial case={case} N={N}")
                    print(exc)
                    return 1

                for P in args.process_counts:
                    total += 1

                    candidate = (
                        folder / f"candidate_{case}_{N}_{P}.bin"
                    )

                    values = {
                        "case": case,
                        "N": N,
                        "r": args.r,
                        "steps": args.steps,
                        "P": P,
                        "decomp": args.decomp,
                        "out": str(candidate),
                    }

                    try:
                        command = shlex.split(
                            args.candidate_template.format(**values)
                        )

                        execute(command)

                        comparison = execute([
                            sys.executable,
                            str(COMPARE),
                            "--reference", str(reference),
                            "--candidate", str(candidate),
                            "--N", str(N),
                        ])

                        passed += 1
                        print(
                            f"PASS case={case} N={N} "
                            f"P={P} decomp={args.decomp}"
                        )

                    except (
                        RuntimeError,
                        OSError,
                        subprocess.TimeoutExpired,
                        KeyError,
                        ValueError,
                    ) as exc:
                        print(
                            f"FAIL case={case} N={N} "
                            f"P={P} decomp={args.decomp}"
                        )
                        print(exc)

    print(f"\nCorrectness tests: {passed}/{total} passed")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
