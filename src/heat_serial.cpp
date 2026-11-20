
#include <iostream>
#include <vector>
#include <utility>

int main() {
    // Number of intervals per direction
    const int N = 4;

    // Heat simulation parameters
    const double alpha = 1.0;
    const double r = 0.2;
    const double h = 1.0 / N;
    const double dt = r * h * h / alpha;

    // Total grid dimensions: (N+1) x (N+1)
    const int width = N + 1;

    std::vector<double> u(width * width, 0.0);
    std::vector<double> u_new(width * width, 0.0);

    // Convert 2D coordinates to a 1D array index
    auto idx = [width](int i, int j) {
        return j * width + i;
    };

    // Initialize all four boundaries to temperature 1
    for (int j = 0; j <= N; ++j) {
        for (int i = 0; i <= N; ++i) {
            if (i == 0 || i == N || j == 0 || j == N) {
                u[idx(i, j)] = 1.0;
                u_new[idx(i, j)] = 1.0;
            }
        }
    }

    // Perform two simulation time steps
    for (int step = 1; step <= 2; ++step) {

        // Update interior nodes only
        for (int j = 1; j < N; ++j) {
            for (int i = 1; i < N; ++i) {
                double center = u[idx(i, j)];
                double left   = u[idx(i - 1, j)];
                double right  = u[idx(i + 1, j)];
                double bottom = u[idx(i, j - 1)];
                double top    = u[idx(i, j + 1)];

                u_new[idx(i, j)] =
                    (1.0 - 4.0 * r) * center
                    + r * (left + right + bottom + top);
            }
        }

        // New temperatures become the current temperatures
        u.swap(u_new);

        std::cout << "\nGrid after step " << step << ":\n";

    for (int j = N; j >= 0; --j) {
        for (int i = 0; i <= N; ++i) {
            std::cout << u[idx(i, j)] << "\t";
        }
        std::cout << "\n";
    }

        std::cout << "Step " << step
                  << " time=" << step * dt
                  << " top-middle=" << u[idx(2, 3)]
                  << " center=" << u[idx(2, 2)]
                  << '\n';
    }

    return 0;
}
