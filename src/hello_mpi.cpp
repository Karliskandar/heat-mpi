
#include <mpi.h>
#include <iostream>

int main(int argc, char** argv) {

    // Initialize MPI
    MPI_Init(&argc, &argv);

    int rank, size;

    // Identify the current process
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);

    // Find the total number of processes
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    // Get the machine name
    char hostname[MPI_MAX_PROCESSOR_NAME];
    int name_length;

    MPI_Get_processor_name(hostname, &name_length);

    // Print information about this process
    std::cout << "Hello from rank " << rank
              << " of " << size
              << " on " << hostname << std::endl;

    // Shut down MPI
    MPI_Finalize();

    return 0;
}
