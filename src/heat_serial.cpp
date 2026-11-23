
#include <iostream>
#include <vector>
#include <utility>
#include <string>
#include <exception>
#include <cmath>
#include <fstream>  //Write files
#include <cstdint>  // Fixed-size integer types
#include <limits>  //Verify double format
#include <chrono>
#include <iomanip>



int main(int argc, char* argv[]) {


    
    // Default simulation parameters
    int case_id = 1;
    int N = 4;
    double r = 0.2;
    int steps = 2;


    std::string out_path;
    std::string decomp = "serial";
   

    // Read command-line arguments in pairs
    for (int k = 1; k < argc; k += 2) {

        if (k + 1 >= argc) {
            std::cerr << "Error: missing value for "
                      << argv[k] << '\n';
            return 1;
        }

        std::string option = argv[k];
        std::string value = argv[k + 1];

        if (option == "--case") {
            if (value == "1") {
                case_id = 1;
            }
            else if (value == "2") {
                case_id = 2;
            }
            else if (value == "V") {
                case_id = 3;  //Iternal identifier for Case V
            }
            else {
                std::cerr << "Error: case must be 1 or 2\n";
                return 1;
            }
        }
        else if (option == "--N") {
            try {
                std::size_t used = 0;
                N = std::stoi(value, &used);

                if (used != value.size() || N < 2) {
                    std::cerr << "Error: N must be an integer >= 2\n";
                    return 1;
                }
            }
            catch (const std::exception&) {
                std::cerr << "Error: invalid grid size N\n";
                return 1;
            }
        }

        else if (option == "--r") {
            try {
                std::size_t used = 0;
                double parsed_r = std::stod(value, &used);

                if (used != value.size() ||
                    !std::isfinite(parsed_r) ||
                    parsed_r <= 0.0 ||
                    parsed_r > 0.25) {

                    std::cerr
                        << "Error: r must satisfy 0 < r <= 0.25\n";
                    return 1;
                }

                r = parsed_r;
            }
            catch (const std::exception&) {
                std::cerr << "Error: invalid r value\n";
                return 1;
            }
        }
        else if (option == "--steps") {
            try {
                std::size_t used = 0;
                int parsed_steps = std::stoi(value, &used);

                if (used != value.size() || parsed_steps < 1) {
                    std::cerr
                        << "Error: steps must be a positive integer\n";
                    return 1;
                }

                steps = parsed_steps;
            }
            catch (const std::exception&) {
                std::cerr << "Error: invalid steps value\n";
                return 1;
            }
        }

        else if (option == "--out") {

            if (value.empty()) {
                std::cerr << "Error: output filename cannot be empty\n";
                return 1;
            }

            out_path = value;
        }

        else if (option == "--decomp") {

            if (value != "serial") {
                std::cerr
                    << "Error: heat_serial supports only --decomp serial\n";
                return 1;
            }

            decomp = value;
        }



        else {
            std::cerr << "Error: unknown option "
                      << option << '\n';
            return 1;
        }
    }





    // Heat simulation parameters
    const double alpha = 1.0;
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

    
    const double pi = std::acos(-1.0);

    // Initialize the boundary conditions
    for (int j = 0; j <= N; ++j) {
        for (int i = 0; i <= N; ++i) {

            double temperature = 0.0;

            if (case_id == 1) {
                // All four edges hot
                if (i == 0 || i == N || j == 0 || j == N) {
                    temperature = 1.0;
                }
            }
            else if (case_id == 2) {
                // Top and bottom hot, including corners
                if (j == 0 || j == N) {
                    temperature = 1.0;
                }
            }
            else if (case_id == 3) {
                // Verification Case V:
                // Zero on all boundaries, sine profile inside

                if (i > 0 && i < N && j > 0 && j < N) {
                    double x = static_cast<double>(i) / N;
                    double y = static_cast<double>(j) / N;

                    temperature = std::sin(pi * x) * std::sin(pi * y);
                }           
            }

            u[idx(i, j)] = temperature;
            u_new[idx(i, j)] = temperature;
        }
    }


    const auto start_time = std::chrono::steady_clock::now();

    // Perform two simulation time steps
    for (int step = 1; step <= steps; ++step) {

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
        
        // New temperatures become the current temperatures
        u.swap(u_new);

        // Print the complete grid only for small N
    }
    
    const auto end_time = std::chrono::steady_clock::now();
    
    const double t_comp = std::chrono::duration<double>(end_time - start_time).count();
    
    

    // Always print a short summary
    
    
    double max_error = 0.0;
    double l2_error = 0.0;

    // Measure numerical error for Verification Case V
    if (case_id == 3) {

        double sum_squared_error = 0.0;

        // Final simulated time
        double final_time = steps * dt;

        // Compare numerical and exact values at every node
        for (int j = 0; j <= N; ++j) {
            for (int i = 0; i <= N; ++i) {

                double x = static_cast<double>(i) / N;
                double y = static_cast<double>(j) / N;

                // Exact solution at the final time
                double exact =
                    std::sin(pi * x) *
                    std::sin(pi * y) *
                    std::exp(-2.0 * pi * pi * final_time);

                // Difference between numerical and exact
                double error = u[idx(i, j)] - exact;

                // Update the maximum absolute error
                double absolute_error = std::abs(error);

                if (absolute_error > max_error) {
                    max_error = absolute_error;
                }

                // Accumulate squared errors
                sum_squared_error += error * error;
            }
        }

        // Discrete L2 norm
        l2_error = std::sqrt(h * h * sum_squared_error);

    }


    // Save the final temperature field if --out was provided
    if (!out_path.empty()) {

        // Project requires 8-byte IEEE-754 doubles
        // stored in little-endian order.
        const std::uint16_t endian_probe = 1;

        if (*reinterpret_cast<const unsigned char*>(&endian_probe) != 1 ||
            sizeof(double) != 8 ||
            !std::numeric_limits<double>::is_iec559) {

            std::cerr << "Error: unsupported binary data format\n";
            return 1;
        }

        // Open the requested file in binary mode
        std::ofstream file(out_path, std::ios::binary);

        if (!file) {
            std::cerr << "Error: cannot open output file: "
                    << out_path << '\n';
            return 1;
        }

        // Write all doubles in row-major order
        file.write(
            reinterpret_cast<const char*>(u.data()),
            static_cast<std::streamsize>(u.size() * sizeof(double))
        );

        file.close();

        if (!file) {
            std::cerr << "Error: failed to write output file\n";
            return 1;
        }

        
    }

    // Print one machine-readable summary line
    std::cout << std::setprecision(12)
            << "decomp=" << decomp
            << " P=1"
            << " case=" << (case_id == 3 ? "V" : (case_id == 1 ? "1" : "2"))
            << " N=" << N
            << " r=" << r
            << " steps=" << steps
            << " t_final=" << steps * dt
            << " t_comp=" << t_comp
            << " t_comm=0";

    if (case_id == 3) {
        std::cout << " err_inf=" << max_error
                << " err_l2=" << l2_error;
    }

    std::cout << '\n';

    return 0;
}
