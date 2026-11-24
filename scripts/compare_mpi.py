
from pathlib import Path
import argparse
import sys

import numpy as np


def main():
    parser = argparse.ArgumentParser(
        description="Compare serial and MPI heat output files."
    )

    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--N", required=True, type=int)

    args = parser.parse_args()

    if args.N < 2:
        parser.error("N must be at least 2")

    if args.reference.resolve() == args.candidate.resolve():
        parser.error("Reference and candidate must be different files")

    expected_bytes = 8 * (args.N + 1) ** 2

    for path in [args.reference, args.candidate]:
        if not path.is_file():
            parser.error(f"File does not exist: {path}")

        actual_bytes = path.stat().st_size

        if actual_bytes != expected_bytes:
            parser.error(
                f"Invalid size for {path}: "
                f"expected {expected_bytes}, got {actual_bytes}"
            )

    # Compare raw binary content, not rounded decimal values.
    same = (
        args.reference.read_bytes()
        == args.candidate.read_bytes()
    )

    reference = np.fromfile(args.reference, dtype="<f8")
    candidate = np.fromfile(args.candidate, dtype="<f8")

    if not np.all(np.isfinite(reference)):
        print("FAIL: Reference contains non-finite values")
        return 1

    if not np.all(np.isfinite(candidate)):
        print("FAIL: Candidate contains non-finite values")
        return 1

    print(f"Grid: {(args.N + 1)} x {(args.N + 1)}")
    print(f"Values compared: {reference.size}")

    if same:
        print("PASS: Binary files are bit-for-bit identical")
        return 0

    differences = np.flatnonzero(
        reference.view(np.uint64)
        != candidate.view(np.uint64)
    )

    first = int(differences[0])
    j, i = divmod(first, args.N + 1)

    max_difference = np.max(np.abs(reference - candidate))

    print("FAIL: Binary files differ")
    print(f"Differing values: {differences.size}")
    print(f"First mismatch at (i={i}, j={j})")
    print(f"Serial value: {reference[first]:.17g}")
    print(f"Candidate value: {candidate[first]:.17g}")
    print(f"Maximum absolute difference: {max_difference:.17g}")

    return 1


if __name__ == "__main__":
    sys.exit(main())
