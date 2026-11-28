// Tiny-grid halo debug check: prints each rank's array with ghost layers and verifies them.
// Build: mpicxx -O2 -std=c++17 -Isrc tests/debug_halo.cpp -o /tmp/debug_halo
// Run:   mpirun -np 4 /tmp/debug_halo 8
#include <mpi.h>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "block_grid.hpp"

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank, P;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &P);
    int N = argc > 1 ? std::atoi(argv[1]) : 8;

    int dims[2] = {0, 0}, periods[2] = {0, 0}, coords[2];
    MPI_Dims_create(P, 2, dims);  // dims[0] = py (along j), dims[1] = px (along i)
    MPI_Comm cart;
    MPI_Cart_create(MPI_COMM_WORLD, 2, dims, periods, 0, &cart);
    MPI_Cart_coords(cart, rank, 2, coords);
    int down, up, left, right;
    MPI_Cart_shift(cart, 0, 1, &down, &up);
    MPI_Cart_shift(cart, 1, 1, &left, &right);

    heat_blocks::Range ri = heat_blocks::partition(N, dims[1], coords[1]);
    heat_blocks::Range rj = heat_blocks::partition(N, dims[0], coords[0]);
    int nx = ri.count, ny = rj.count, lw = nx + 2, lh = ny + 2;

    std::vector<double> a(lw * lh, -1.0);
    for (int lj = 1; lj <= ny; ++lj)
        for (int li = 1; li <= nx; ++li)
            a[heat_blocks::idx(lw, li, lj)] = 10.0 * (rj.first + lj - 1) + (ri.first + li - 1);

    MPI_Datatype col;
    MPI_Type_vector(ny, 1, lw, MPI_DOUBLE, &col);
    MPI_Type_commit(&col);
    MPI_Sendrecv(&a[heat_blocks::idx(lw, 1, ny)], nx, MPI_DOUBLE, up, 10,
                 &a[heat_blocks::idx(lw, 1, 0)], nx, MPI_DOUBLE, down, 10, cart, MPI_STATUS_IGNORE);
    MPI_Sendrecv(&a[heat_blocks::idx(lw, 1, 1)], nx, MPI_DOUBLE, down, 11,
                 &a[heat_blocks::idx(lw, 1, ny + 1)], nx, MPI_DOUBLE, up, 11, cart, MPI_STATUS_IGNORE);
    MPI_Sendrecv(&a[heat_blocks::idx(lw, nx, 1)], 1, col, right, 12,
                 &a[heat_blocks::idx(lw, 0, 1)], 1, col, left, 12, cart, MPI_STATUS_IGNORE);
    MPI_Sendrecv(&a[heat_blocks::idx(lw, 1, 1)], 1, col, left, 13,
                 &a[heat_blocks::idx(lw, nx + 1, 1)], 1, col, right, 13, cart, MPI_STATUS_IGNORE);

    // verify every ghost cell on the 4 sides (corners stay -1, they are unused)
    int bad = 0;
    auto expect = [&](int li, int lj, bool has_neighbour) {
        double want = has_neighbour ? 10.0 * (rj.first + lj - 1) + (ri.first + li - 1) : -1.0;
        if (a[heat_blocks::idx(lw, li, lj)] != want) ++bad;
    };
    for (int lj = 1; lj <= ny; ++lj) { expect(0, lj, left != MPI_PROC_NULL); expect(nx + 1, lj, right != MPI_PROC_NULL); }
    for (int li = 1; li <= nx; ++li) { expect(li, 0, down != MPI_PROC_NULL); expect(li, ny + 1, up != MPI_PROC_NULL); }

    std::string s = "rank " + std::to_string(rank) + "  (py=" + std::to_string(coords[0]) + ", px=" + std::to_string(coords[1]) +
                    ")  owns i=" + std::to_string(ri.first) + ".." + std::to_string(ri.first + nx - 1) +
                    ", j=" + std::to_string(rj.first) + ".." + std::to_string(rj.first + ny - 1) +
                    "  neighbours L/R/D/U = " + std::to_string(left) + "/" + std::to_string(right) + "/" +
                    std::to_string(down) + "/" + std::to_string(up) + "\n";
    for (int lj = lh - 1; lj >= 0; --lj) {  // top row first
        for (int li = 0; li < lw; ++li) {
            char buf[16];
            std::snprintf(buf, sizeof buf, "%5.0f", a[heat_blocks::idx(lw, li, lj)]);
            s += buf;
        }
        s += "\n";
    }
    s += bad ? "  -> FAIL: " + std::to_string(bad) + " wrong ghost cells\n" : "  -> ghosts OK\n";

    if (rank == 0) {
        std::printf("N=%d, P=%d, process grid py x px = %d x %d  (-1 = no neighbour or unused corner)\n\n", N, P, dims[0], dims[1]);
        std::printf("%s\n", s.c_str());
        for (int r = 1; r < P; ++r) {
            int len;
            MPI_Recv(&len, 1, MPI_INT, r, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            std::vector<char> b(len + 1, 0);
            MPI_Recv(b.data(), len, MPI_CHAR, r, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            std::printf("%s\n", b.data());
        }
    } else {
        int len = (int)s.size();
        MPI_Send(&len, 1, MPI_INT, 0, 0, MPI_COMM_WORLD);
        MPI_Send(s.data(), len, MPI_CHAR, 0, 1, MPI_COMM_WORLD);
    }
    int total_bad;
    MPI_Allreduce(&bad, &total_bad, 1, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
    if (rank == 0) std::printf("OVERALL: %s\n", total_bad ? "FAIL" : "PASS");

    MPI_Type_free(&col);
    MPI_Finalize();
    return total_bad ? 1 : 0;
}