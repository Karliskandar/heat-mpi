
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

void run_experiment(double r, const std::string& name) {
    const int N = 64;
    const int steps = 300;
    const int width = N + 1;
    const double pi = std::acos(-1.0);

    std::vector<double> u(width * width, 0.0);
    std::vector<double> u_new(width * width, 0.0);

    auto idx = [width](int i, int j) {
        return j * width + i;
    };

    // Case V initial condition plus tiny checkerboard noise
    // The noise exposes high-frequency instability.
    for (int j = 1; j < N; ++j) {
        for (int i = 1; i < N; ++i) {
            double x = static_cast<double>(i) / N;
            double y = static_cast<double>(j) / N;

            double smooth = std::sin(pi * x) * std::sin(pi * y);
            double noise = ((i + j) % 2 == 0) ? 1e-6 : -1e-6;

            u[idx(i, j)] = smooth + noise;
        }
    }

    std::string csv_path =
        "results/serial/stability_" + name + "_N64.csv";

    std::ofstream csv(csv_path);
    if (!csv) {
        throw std::runtime_error("Cannot open " + csv_path);
    }

    csv << std::setprecision(15);
    csv << "step,time,min_temp,max_temp,max_abs\n";

    for (int step = 0; step <= steps; ++step) {

        // Record the temperature range every 25 steps.
        if (step % 25 == 0) {
            auto bounds = std::minmax_element(u.begin(), u.end());

            double min_temp = *bounds.first;
            double max_temp = *bounds.second;

            double max_abs = std::max(
                std::abs(min_temp),
                std::abs(max_temp)
            );

            csv << step << ','
                << step * r / (N * N) << ','
                << min_temp << ','
                << max_temp << ','
                << max_abs << '\n';

            std::cout << name
                      << " step=" << step
                      << " max_abs=" << max_abs << '\n';
        }

        if (step == steps) {
            break;
        }

        // Same five-point stencil as our serial solver.
        for (int j = 1; j < N; ++j) {
            for (int i = 1; i < N; ++i) {
                u_new[idx(i, j)] =
                    (1.0 - 4.0 * r) * u[idx(i, j)]
                    + r * (
                        u[idx(i - 1, j)]
                        + u[idx(i + 1, j)]
                        + u[idx(i, j - 1)]
                        + u[idx(i, j + 1)]
                    );
            }
        }

        u.swap(u_new);
    }

    // Save final field so we can create a heatmap.
    std::string bin_path =
        "results/serial/stability_" + name + "_N64.bin";

    std::ofstream binary(bin_path, std::ios::binary);
    if (!binary) {
        throw std::runtime_error("Cannot open " + bin_path);
    }

    binary.write(
        reinterpret_cast<const char*>(u.data()),
        static_cast<std::streamsize>(u.size() * sizeof(double))
    );

    if (!binary) {
        throw std::runtime_error("Cannot write " + bin_path);
    }
}

int main() {
    try {
        run_experiment(0.25, "stable");
        run_experiment(0.2625, "unstable");
    }
    catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }

    return 0;
}
