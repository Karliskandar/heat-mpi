#include <mpi.h>
#include "block_grid.hpp"
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

// 2D block decomposition of the explicit 2D heat solver (Member 3).
// Usage: mpirun -np P ./heat_blocks --case 1|2|V --N n --steps s --r r [--out file.bin] [--py a --px b]

using namespace heat_blocks;

struct Options { int c = 1, N = 4, steps = 2, py = 0, px = 0; double r = 0.2; std::string out; };

int integer(const std::string& s, int min) {
    std::size_t n = 0; int x = std::stoi(s, &n);
    if (n != s.size() || x < min) throw std::runtime_error("invalid integer: " + s);
    return x;
}

Options parse(int argc, char** argv) {
    Options o;
    for (int k = 1; k < argc; ++k) {
        std::string a = argv[k];
        if (k + 1 == argc) throw std::runtime_error("missing value for " + a);
        std::string s = argv[++k];
        if (a == "--case") { if (s == "1") o.c = 1; else if (s == "2") o.c = 2; else if (s == "V") o.c = 3; else throw std::runtime_error("case must be 1, 2 or V"); }
        else if (a == "--N") o.N = integer(s, 2);
        else if (a == "--steps") o.steps = integer(s, 1);
        else if (a == "--r") { std::size_t n = 0; o.r = std::stod(s, &n); if (n != s.size() || !std::isfinite(o.r) || o.r <= 0 || o.r > 0.25) throw std::runtime_error("r must satisfy 0 < r <= 0.25"); }
        else if (a == "--out") { if (s.empty()) throw std::runtime_error("empty output path"); o.out = s; }
        else if (a == "--decomp") { if (s != "blocks") throw std::runtime_error("heat_blocks supports only --decomp blocks"); }
        else if (a == "--py") o.py = integer(s, 1);
        else if (a == "--px") o.px = integer(s, 1);
        else throw std::runtime_error("unknown option: " + a);
    }
    if ((o.px > 0) != (o.py > 0)) throw std::runtime_error("give both --px and --py, or neither");
    return o;
}

int solve(int argc, char** argv, int rank, int P) {
    const Options o = parse(argc, argv);
    const int N = o.N, w = N + 1;
    if (N == std::numeric_limits<int>::max()) throw std::runtime_error("N too large");
    if (!o.out.empty() && static_cast<long long>(w) * w > std::numeric_limits<int>::max())
        throw std::runtime_error("grid exceeds MPI_Gatherv int count limit");

    // ---- process grid: dims[0] blocks along j (rows), dims[1] blocks along i (columns) ----
    int dims[2] = {0, 0};
    if (o.px > 0) {
        dims[0] = o.py; dims[1] = o.px;
        if (dims[0] * dims[1] != P) throw std::runtime_error("px*py must equal the number of ranks");
    } else {
        MPI_Dims_create(P, 2, dims);
    }
    if (dims[0] > N - 1 || dims[1] > N - 1)
        throw std::runtime_error("every block needs at least one interior point: need py, px <= N-1");
    int periods[2] = {0, 0};
    MPI_Comm cart;
    MPI_Cart_create(MPI_COMM_WORLD, 2, dims, periods, 0, &cart);  // reorder=0: cart rank == world rank
    int coords[2];
    MPI_Cart_coords(cart, rank, 2, coords);

    const Range ry = partition(N, dims[0], coords[0]);
    const Range rx = partition(N, dims[1], coords[1]);
    const int nx = rx.count, ny = ry.count, lw = nx + 2;

    // Neighbours (MPI_PROC_NULL at the physical edges).
    int down, up, left, right;
    MPI_Cart_shift(cart, 0, 1, &down, &up);
    MPI_Cart_shift(cart, 1, 1, &left, &right);

    // Local array with a ghost frame. Physical-boundary ghosts keep their boundary value in both buffers.
    std::vector<double> u(static_cast<std::size_t>(ny + 2) * lw), next(u.size());
    for (int lj = 0; lj <= ny + 1; ++lj)
        for (int li = 0; li <= nx + 1; ++li)
            u[idx(lw, li, lj)] = next[idx(lw, li, lj)] = initial(o.c, N, rx.first + li - 1, ry.first + lj - 1);

    // A column of ny doubles with stride lw (left/right halos are not contiguous in memory).
    MPI_Datatype column;
    MPI_Type_vector(ny, 1, lw, MPI_DOUBLE, &column);
    MPI_Type_commit(&column);

    auto at = [&](int li, int lj) { return u.data() + idx(lw, li, lj); };

    double comm = 0, comp = 0;
    MPI_Barrier(cart);
    const double total_start = MPI_Wtime();
    for (int step = 0; step < o.steps; ++step) {
        double t = MPI_Wtime();
        // Rows (contiguous): send top owned row up / receive bottom ghost row from below, then the reverse.
        MPI_Sendrecv(at(1, ny), nx, MPI_DOUBLE, up, 10, at(1, 0), nx, MPI_DOUBLE, down, 10, cart, MPI_STATUS_IGNORE);
        MPI_Sendrecv(at(1, 1), nx, MPI_DOUBLE, down, 11, at(1, ny + 1), nx, MPI_DOUBLE, up, 11, cart, MPI_STATUS_IGNORE);
        // Columns (strided): send right owned column right / receive left ghost column, then the reverse.
        MPI_Sendrecv(at(nx, 1), 1, column, right, 12, at(0, 1), 1, column, left, 12, cart, MPI_STATUS_IGNORE);
        MPI_Sendrecv(at(1, 1), 1, column, left, 13, at(nx + 1, 1), 1, column, right, 13, cart, MPI_STATUS_IGNORE);
        comm += MPI_Wtime() - t;

        t = MPI_Wtime();
        update(u, next, lw, nx, ny, o.r);
        u.swap(next);
        comp += MPI_Wtime() - t;
    }
    const double total = MPI_Wtime() - total_start;
    double local_times[3] = {total, comp, comm}, times[3] = {};
    MPI_Reduce(local_times, times, 3, MPI_DOUBLE, MPI_MAX, 0, cart);

    const double h = 1.0 / N, dt = o.r * h * h / 1.0, final_time = o.steps * dt;
    double err_inf = 0, err_sq = 0;
    if (o.c == 3) {
        const double pi = std::acos(-1.0);
        double local_inf = 0, local_sq = 0;
        // Owned cells, plus the physical boundary layer once (on the ranks that touch it),
        // just like the serial reference which sums over the whole grid.
        const int li0 = coords[1] == 0 ? 0 : 1, li1 = nx + (coords[1] == dims[1] - 1 ? 1 : 0);
        const int lj0 = coords[0] == 0 ? 0 : 1, lj1 = ny + (coords[0] == dims[0] - 1 ? 1 : 0);
        for (int lj = lj0; lj <= lj1; ++lj)
            for (int li = li0; li <= li1; ++li) {
                const double x = static_cast<double>(rx.first + li - 1) / N;
                const double y = static_cast<double>(ry.first + lj - 1) / N;
                const double exact = std::sin(pi * x) * std::sin(pi * y) * std::exp(-2.0 * pi * pi * final_time);
                const double e = u[idx(lw, li, lj)] - exact;
                local_inf = std::max(local_inf, std::abs(e));
                local_sq += e * e;
            }
        MPI_Reduce(&local_inf, &err_inf, 1, MPI_DOUBLE, MPI_MAX, 0, cart);
        MPI_Reduce(&local_sq, &err_sq, 1, MPI_DOUBLE, MPI_SUM, 0, cart);
    }

    if (!o.out.empty()) {
        // Pack my owned block contiguously, gather everything on rank 0, rebuild the full (N+1)x(N+1) grid.
        std::vector<double> block(static_cast<std::size_t>(nx) * ny);
        for (int lj = 1; lj <= ny; ++lj)
            for (int li = 1; li <= nx; ++li)
                block[static_cast<std::size_t>(lj - 1) * nx + (li - 1)] = u[idx(lw, li, lj)];
        std::vector<int> counts, displs;
        std::vector<double> gathered;
        if (rank == 0) {
            const std::uint16_t endian = 1;
            if (*reinterpret_cast<const unsigned char*>(&endian) != 1 || sizeof(double) != 8 || !std::numeric_limits<double>::is_iec559)
                throw std::runtime_error("unsupported binary format");
            int running = 0;
            for (int p = 0; p < P; ++p) {
                int c[2]; MPI_Cart_coords(cart, p, 2, c);
                const int cnt = partition(N, dims[1], c[1]).count * partition(N, dims[0], c[0]).count;
                counts.push_back(cnt); displs.push_back(running); running += cnt;
            }
            gathered.resize(static_cast<std::size_t>(running));
        }
        MPI_Gatherv(block.data(), nx * ny, MPI_DOUBLE, gathered.data(), counts.data(), displs.data(), MPI_DOUBLE, 0, cart);
        if (rank == 0) {
            std::vector<double> global(static_cast<std::size_t>(w) * w);
            for (int k = 0; k <= N; ++k) {  // the four physical boundaries
                global[idx(w, k, 0)] = initial(o.c, N, k, 0);
                global[idx(w, k, N)] = initial(o.c, N, k, N);
                global[idx(w, 0, k)] = initial(o.c, N, 0, k);
                global[idx(w, N, k)] = initial(o.c, N, N, k);
            }
            for (int p = 0; p < P; ++p) {
                int c[2]; MPI_Cart_coords(cart, p, 2, c);
                const Range qy = partition(N, dims[0], c[0]), qx = partition(N, dims[1], c[1]);
                for (int lj = 0; lj < qy.count; ++lj)
                    for (int li = 0; li < qx.count; ++li)
                        global[idx(w, qx.first + li, qy.first + lj)] =
                            gathered[static_cast<std::size_t>(displs[p]) + static_cast<std::size_t>(lj) * qx.count + li];
            }
            std::ofstream f(o.out, std::ios::binary);
            if (!f) throw std::runtime_error("cannot open output: " + o.out);
            f.write(reinterpret_cast<const char*>(global.data()), static_cast<std::streamsize>(global.size() * sizeof(double)));
            f.close();
            if (!f) throw std::runtime_error("failed writing output: " + o.out);
        }
    }

    if (rank == 0) {
        std::cout << std::setprecision(12) << "decomp=blocks P=" << P << " case=" << (o.c == 3 ? "V" : o.c == 1 ? "1" : "2")
                  << " N=" << N << " r=" << o.r << " steps=" << o.steps << " t_final=" << final_time
                  << " t_total=" << times[0] << " t_comp=" << times[1] << " t_comm=" << times[2];
        if (o.c == 3) std::cout << " err_inf=" << err_inf << " err_l2=" << std::sqrt(h * h * err_sq);
        std::cout << " py=" << dims[0] << " px=" << dims[1] << '\n';
    }
    MPI_Type_free(&column);
    MPI_Comm_free(&cart);
    return 0;
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank, P;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &P);
    try { int rc = solve(argc, argv, rank, P); MPI_Finalize(); return rc; }
    catch (const std::exception& e) { std::cerr << "rank " << rank << ": " << e.what() << '\n'; MPI_Abort(MPI_COMM_WORLD, 1); return 1; }
}