// MPI-free numerical test of the exact partition, initialization and update code.
// Emulates halo copying, NOT MPI transport or collective operations.
#include "../src/strip_grid.hpp"
#include <cassert>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
using namespace heat_strips;
int main(int argc,char** argv) {
    if(argc!=6) return 2;
    int c=std::stoi(argv[1]),N=std::stoi(argv[2]),P=std::stoi(argv[3]),steps=std::stoi(argv[4]);
    int w=N+1;
    std::vector<std::vector<double>> a(P),b(P);
    int expected=1;
    for(int p=0;p<P;++p) {
        auto s=partition(N,P,p);
        if(s.first!=expected || s.rows<1) throw std::runtime_error("partition invalid");
        expected+=s.rows;
        a[p].resize(static_cast<std::size_t>(s.rows+2)*w);
        for(int j=0;j<s.rows+2;++j) for(int i=0;i<w;++i) a[p][idx(w,i,j)]=initial(c,N,i,s.first+j-1);
        b[p]=a[p];
    }
    if(expected!=N) throw std::runtime_error("partition does not cover interior");
    for(int t=0;t<steps;++t) {
        for(int p=0;p<P-1;++p) {
            int n=partition(N,P,p).rows;
            std::copy_n(a[p].data()+idx(w,0,n),w,a[p+1].data());
            std::copy_n(a[p+1].data()+w,w,a[p].data()+idx(w,0,n+1));
        }
        for(int p=0;p<P;++p) {update(a[p],b[p],N,partition(N,P,p).rows,0.2); a[p].swap(b[p]);}
    }
    std::vector<double> global(static_cast<std::size_t>(w)*w);
    for(int i=0;i<w;++i) {global[idx(w,i,0)]=initial(c,N,i,0); global[idx(w,i,N)]=initial(c,N,i,N);}
    for(int p=0;p<P;++p) {auto s=partition(N,P,p);std::copy_n(a[p].data()+w,static_cast<std::size_t>(s.rows)*w,global.data()+idx(w,0,s.first));}
    std::ifstream f(argv[5],std::ios::binary);
    std::vector<double> ref(global.size()); f.read(reinterpret_cast<char*>(ref.data()),static_cast<std::streamsize>(ref.size()*sizeof(double)));
    if(!f || std::memcmp(ref.data(),global.data(),ref.size()*sizeof(double))) throw std::runtime_error("binary mismatch");
    return 0;
}
