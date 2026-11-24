
cmake_minimum_required(VERSION 3.16)

project(HeatMPI LANGUAGES CXX)

# Use C++17
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Build the serial heat solver
add_executable(heat_serial
    src/heat_serial.cpp
)

# Required compiler options
target_compile_options(heat_serial PRIVATE
    -O2
    -ffp-contract=off
)


# Separate experiment for Task 6.7
# Deliberately tests a time step above the stability limit.
add_executable(heat_stability_demo
    src/heat_stability_demo.cpp
)

target_compile_options(heat_stability_demo PRIVATE
    -O2
    -ffp-contract=off
)
