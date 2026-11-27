#include <mpi.h>
#include "strip_grid.hpp"
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using namespace heat_strips;
struct Options { int c=1,N=4,steps=2; double r=0.2; std::string out; bool debug=false; };
int integer(const std::string& s, int min) {
    std::size_t n=0; int x=std::stoi(s,&n);
    if(n!=s.size() || x<min) throw std::runtime_error("invalid integer: "+s);
    return x;
}
Options parse(int argc,char** argv) {
    Options o;
    for(int k=1;k<argc;++k) {
        std::string a=argv[k];
        if(a=="--debug-halos") {o.debug=true; continue;}
        if(k+1==argc) throw std::runtime_error("missing value for "+a);
        std::string s=argv[++k];
        if(a=="--case") {if(s=="1")o.c=1; else if(s=="2")o.c=2; else if(s=="V")o.c=3; else throw std::runtime_error("case must be 1, 2 or V");}
        else if(a=="--N") o.N=integer(s,2);
        else if(a=="--steps") o.steps=integer(s,1);
        else if(a=="--r") {std::size_t n=0; o.r=std::stod(s,&n); if(n!=s.size() || !std::isfinite(o.r) || o.r<=0 || o.r>0.25) throw std::runtime_error("r must satisfy 0 < r <= 0.25");}
        else if(a=="--out") {if(s.empty()) throw std::runtime_error("empty output path"); o.out=s;}
        else if(a=="--decomp") {if(s!="strips") throw std::runtime_error("heat_strips supports only --decomp strips");}
        else throw std::runtime_error("unknown option: "+a);
    }
    return o;
}
int solve(int argc,char** argv,int rank,int P) {
    const Options o=parse(argc,argv);
    const int N=o.N;
    if(N==std::numeric_limits<int>::max()) throw std::runtime_error("N too large");
    if(P>N-1) throw std::runtime_error("strips require P <= N-1 (at least one interior row per rank)");
    if(o.debug && N>16) throw std::runtime_error("--debug-halos requires N <= 16");
    const int w=N+1;
    if(!o.out.empty() && static_cast<long long>(w)*w>std::numeric_limits<int>::max()) throw std::runtime_error("grid exceeds MPI_Gatherv int count limit");
    const Strip s=partition(N,P,rank);
    const int below=rank==0?MPI_PROC_NULL:rank-1, above=rank==P-1?MPI_PROC_NULL:rank+1;
    std::vector<double> u(static_cast<std::size_t>(s.rows+2)*w), next(u.size());
    for(int j=0;j<=s.rows+1;++j) for(int i=0;i<w;++i) {
        // Internal ghosts are overwritten by MPI before each update. Physical boundary ghosts persist in both buffers.
        u[idx(w,i,j)]=next[idx(w,i,j)]=initial(o.c,N,i,s.first+j-1);
    }
    auto row=[&](int j){return u.data()+idx(w,0,j);};
    double comm=0,comp=0;
    MPI_Barrier(MPI_COMM_WORLD);
    const double total_start=MPI_Wtime();
    for(int step=0;step<o.steps;++step) {
        double t=MPI_Wtime();
        // Send upward, receive from below; then send downward, receive from above.
        // Opposite send/receive peers allow all ranks to execute the same call concurrently.
        MPI_Sendrecv(row(s.rows),w,MPI_DOUBLE,above,10,row(0),w,MPI_DOUBLE,below,10,MPI_COMM_WORLD,MPI_STATUS_IGNORE);
        MPI_Sendrecv(row(1),w,MPI_DOUBLE,below,11,row(s.rows+1),w,MPI_DOUBLE,above,11,MPI_COMM_WORLD,MPI_STATUS_IGNORE);
        comm+=MPI_Wtime()-t;
        if(o.debug && step==0) {
            for(int p=0;p<P;++p) {
                if(p==rank) {
                    std::cerr<<"rank="<<rank<<" first="<<s.first<<" rows="<<s.rows<<" before first update (after halo exchange)\n";
                    for(int j=0;j<=s.rows+1;++j) {
                        std::cerr<<(j==0||j==s.rows+1?"ghost ":"owned ")<<"global_j="<<s.first+j-1<<":";
                        for(int i=0;i<w;++i) std::cerr<<' '<<u[idx(w,i,j)];
                        std::cerr<<'\n';
                    }
                    std::cerr.flush();
                }
                MPI_Barrier(MPI_COMM_WORLD);
            }
        }
        t=MPI_Wtime();
        update(u,next,N,s.rows,o.r);
        u.swap(next);
        comp+=MPI_Wtime()-t;
    }
    const double total=MPI_Wtime()-total_start;
    double local_times[3]={total,comp,comm}, times[3]={};
    MPI_Reduce(local_times,times,3,MPI_DOUBLE,MPI_MAX,0,MPI_COMM_WORLD);
    const double h=1.0/N, dt=o.r*h*h/1.0, final_time=o.steps*dt;
    double err_inf=0,err_sq=0;
    if(o.c==3) {
        const double pi=std::acos(-1.0);
        double local_inf=0,local_sq=0;
        // Include each physical boundary once, just as the serial reference does.
        for(int j=(rank==0?0:1);j<=s.rows+(rank==P-1);++j) for(int i=0;i<w;++i) {
            const double x=static_cast<double>(i)/N,y=static_cast<double>(s.first+j-1)/N;
            const double exact=std::sin(pi*x)*std::sin(pi*y)*std::exp(-2.0*pi*pi*final_time);
            const double e=u[idx(w,i,j)]-exact;
            local_inf=std::max(local_inf,std::abs(e)); local_sq+=e*e;
        }
        MPI_Reduce(&local_inf,&err_inf,1,MPI_DOUBLE,MPI_MAX,0,MPI_COMM_WORLD);
        MPI_Reduce(&local_sq,&err_sq,1,MPI_DOUBLE,MPI_SUM,0,MPI_COMM_WORLD);
    }
    if(!o.out.empty()) {
        std::vector<double> global;
        std::vector<int> counts,displs;
        if(rank==0) {
            const std::uint16_t endian=1;
            if(*reinterpret_cast<const unsigned char*>(&endian)!=1 || sizeof(double)!=8 || !std::numeric_limits<double>::is_iec559) throw std::runtime_error("unsupported binary format");
            global.resize(static_cast<std::size_t>(w)*w);
            for(int i=0;i<w;++i) {global[idx(w,i,0)]=initial(o.c,N,i,0); global[idx(w,i,N)]=initial(o.c,N,i,N);}
            for(int p=0;p<P;++p) {auto part=partition(N,P,p); counts.push_back(part.rows*w); displs.push_back(part.first*w);}
        }
        MPI_Gatherv(row(1),s.rows*w,MPI_DOUBLE,global.data(),counts.data(),displs.data(),MPI_DOUBLE,0,MPI_COMM_WORLD);
        if(rank==0) {
            std::ofstream f(o.out,std::ios::binary);
            if(!f) throw std::runtime_error("cannot open output: "+o.out);
            f.write(reinterpret_cast<const char*>(global.data()),static_cast<std::streamsize>(global.size()*sizeof(double)));
            f.close(); if(!f) throw std::runtime_error("failed writing output: "+o.out);
        }
    }
    if(rank==0) {
        std::cout<<std::setprecision(12)<<"decomp=strips P="<<P<<" case="<<(o.c==3?"V":o.c==1?"1":"2")<<" N="<<N<<" r="<<o.r<<" steps="<<o.steps<<" t_final="<<final_time<<" t_total="<<times[0]<<" t_comp="<<times[1]<<" t_comm="<<times[2];
        if(o.c==3) std::cout<<" err_inf="<<err_inf<<" err_l2="<<std::sqrt(h*h*err_sq);
        std::cout<<'\n';
    }
    return 0;
}
int main(int argc,char** argv) {
    MPI_Init(&argc,&argv); int rank,P;
    MPI_Comm_rank(MPI_COMM_WORLD,&rank); MPI_Comm_size(MPI_COMM_WORLD,&P);
    try {int rc=solve(argc,argv,rank,P); MPI_Finalize(); return rc;}
    catch(const std::exception& e) {std::cerr<<"rank "<<rank<<": "<<e.what()<<'\n'; MPI_Abort(MPI_COMM_WORLD,1); return 1;}
}
