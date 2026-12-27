#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
// For each queried mask, bit x marks a projection compatible with success.
extern "C" void project(int k, unsigned char* ok,int* adaptive,int* fixed){
 int m=1<<k;
 vector<uint32_t> hits(m);
 vector<vector<int>> value(m);
 for(int h=0;h<=5;h++){
    for(int mask=0;mask<m;mask++)if(__builtin_popcount(mask)==h){
        int size=1<<h;
        uint32_t seen=0,all=size==32?UINT32_MAX:((1u<<size)-1);
        for(int z=0;z<m && seen!=all;z++)if(ok[z]){
            int x=0;
            for(int bits=mask;bits;bits&=bits-1)x=(x<<1)+!!(z&(bits&-bits));
            seen|=1u<<x;
        }
        hits[mask]=seen;
        fixed[h]=max(fixed[h],size-__builtin_popcount(seen));
    }
    for(int l=h;l>=0;l--)for(int mask=0;mask<m;mask++)if(__builtin_popcount(mask)==l){
        value[mask].assign(1<<l,0);
        for(int x=0;x<(1<<l);x++){
            int &v=value[mask][x];
            if(!(hits[mask]&(1u<<x))){v=1<<(h-l);continue;}
            if(l==h)continue;
            for(int left=(m-1)^mask;left;left&=left-1){
                int bit=left&-left;
                int lo=1<<__builtin_popcount(mask&~(bit-1));
                int y=(x%lo)+(x/lo)*(2*lo);
                auto &a=value[mask|bit];
                v=max(v,a[y]+a[y+lo]);
            }
        }
    }
    adaptive[h]=value[0][0];
 }
}
