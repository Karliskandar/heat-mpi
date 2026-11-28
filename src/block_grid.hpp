#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <vector>

// Helpers for the 2D block decomposition (Member 3).
// Global grid is (N+1)x(N+1); interior points are global indices 1..N-1 in i and j.
// Each rank stores its block with a 1-cell ghost frame, so the local array is (nx+2)x(ny+2).
namespace heat_blocks {

// One rank's share along one direction: global indices first .. first+count-1.
struct Range { int first, count; };

// Split the N-1 interior points into `parts` pieces (same fair rule as the strips code).
inline Range partition(int N, int parts, int index) {
    const int q = (N - 1) / parts, rem = (N - 1) % parts;
    return {1 + index * q + std::min(index, rem), q + (index < rem)};
}

// Initial / boundary value at global point (i, j), identical to the serial solver.
inline double initial(int c, int N, int i, int j) {
    if (c == 1) return (i == 0 || i == N || j == 0 || j == N) ? 1.0 : 0.0;
    if (c == 2) return (j == 0 || j == N) ? 1.0 : 0.0;
    if (i == 0 || i == N || j == 0 || j == N) return 0.0;
    const double pi = std::acos(-1.0);
    const double x = static_cast<double>(i) / N, y = static_cast<double>(j) / N;
    return std::sin(pi * x) * std::sin(pi * y);
}

// Local row-major index; lw is the local row width (nx + 2).
inline std::size_t idx(int lw, int li, int lj) {
    return static_cast<std::size_t>(lj) * lw + li;
}

// One explicit step on the owned cells (li = 1..nx, lj = 1..ny).
inline void update(const std::vector<double>& u, std::vector<double>& next,
                   int lw, int nx, int ny, double r) {
    for (int lj = 1; lj <= ny; ++lj)
        for (int li = 1; li <= nx; ++li) {
            const double center = u[idx(lw, li, lj)], left = u[idx(lw, li - 1, lj)],
                         right = u[idx(lw, li + 1, lj)], bottom = u[idx(lw, li, lj - 1)],
                         top = u[idx(lw, li, lj + 1)];
            // Same arithmetic order as the serial reference.
            next[idx(lw, li, lj)] = (1.0 - 4.0 * r) * center + r * (left + right + bottom + top);
        }
}

}  // namespace heat_blocks