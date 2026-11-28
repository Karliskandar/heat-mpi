#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <vector>

namespace heat_strips {
struct Strip { int first, rows; };
inline Strip partition(int N, int P, int rank) {
    const int q = (N-1)/P, rem = (N-1)%P;
    return {1 + rank*q + std::min(rank, rem), q + (rank < rem)};
}
inline double initial(int c, int N, int i, int j) {
    if (c == 1) return (i == 0 || i == N || j == 0 || j == N) ? 1.0 : 0.0;
    if (c == 2) return (j == 0 || j == N) ? 1.0 : 0.0;
    if (i == 0 || i == N || j == 0 || j == N) return 0.0;
    const double pi = std::acos(-1.0);
    const double x = static_cast<double>(i)/N, y = static_cast<double>(j)/N;
    return std::sin(pi*x)*std::sin(pi*y);
}
inline std::size_t idx(int w, int i, int j) { return static_cast<std::size_t>(j)*w+i; }
inline void update(const std::vector<double>& u, std::vector<double>& next, int N, int rows, double r) {
    const int w=N+1;
    for(int j=1;j<=rows;++j) for(int i=1;i<N;++i) {
        const double center=u[idx(w,i,j)], left=u[idx(w,i-1,j)], right=u[idx(w,i+1,j)], bottom=u[idx(w,i,j-1)], top=u[idx(w,i,j+1)];
        // Keep precisely the reference solver's arithmetic order.
        next[idx(w,i,j)]=(1.0-4.0*r)*center+r*(left+right+bottom+top);
    }
}
}
