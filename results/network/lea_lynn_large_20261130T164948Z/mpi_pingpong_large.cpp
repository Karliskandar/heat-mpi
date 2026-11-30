#include <mpi.h>
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <vector>
int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (size != 2) {
        if (rank == 0) std::cerr << "Run with exactly 2 ranks\n";
        MPI_Finalize(); return 1;
    }
    if (rank == 0) std::cout << "bytes,repetitions,roundtrip_seconds,oneway_seconds\n" << std::setprecision(12);
    for (int m = 2*1024*1024; m <= 16*1024*1024; m *= 2) {
        std::vector<unsigned char> buf(m, 0x5a);
        const int reps = std::max(3, std::min(30, (1024*1024)/m));
        const int warmup = 1;
        auto exchange = [&] {
            if (rank == 0) {
                MPI_Send(buf.data(), m, MPI_BYTE, 1, 0, MPI_COMM_WORLD);
                MPI_Recv(buf.data(), m, MPI_BYTE, 1, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            } else {
                MPI_Recv(buf.data(), m, MPI_BYTE, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
                MPI_Send(buf.data(), m, MPI_BYTE, 0, 1, MPI_COMM_WORLD);
            }
        };
        for(int i=0;i<warmup;++i) exchange();
        MPI_Barrier(MPI_COMM_WORLD);
        const double start=MPI_Wtime();
        for(int i=0;i<reps;++i) exchange();
        const double elapsed=MPI_Wtime()-start;
        if(rank==0) std::cout << m << ',' << reps << ',' << elapsed/reps << ',' << elapsed/(2.0*reps) << std::endl;
    }
    MPI_Finalize();
}
