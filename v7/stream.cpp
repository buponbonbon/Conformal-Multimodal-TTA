#include <algorithm>
#include <vector>
#include <limits>
#include <cstdint>
using I=int64_t;
using Vec=std::vector<I>;
struct Line { I m,q,t; };
static Vec prefix(Vec& indices,const I* d,I sign) {
    std::sort(indices.begin(),indices.end(),[&](I a,I b){
        return d[a]==d[b]?a<b:sign*d[a]<sign*d[b];
    });
    Vec sum{0};
    for(I id:indices)sum.push_back(sum.back()+sign*d[id]);
    return sum;
}
extern "C" int scan(I n,I m,const I* d,const I* y,const I* seen,I e,I* value,I* witness) {
    if(n<1 || n>1024 || m<1 || m>20 || e<0 || e>n)return 1;
    for(I i=0;i<n;i++)if((y[i]!=0&&y[i]!=1)||(seen[i]<0||seen[i]>2))return 2;
    for(I i=0;i<n*m;i++)if(d[i]<-2*n||d[i]>2*n)return 3;
    for(I side=0;side<2;side++)for(I row=0;row<m;row++){
        const I* D=d+row*n;
        I sign=1-2*side;
        Vec P,N,H;
        I trusted=0,offset=0;
        for(I i=0;i<n;i++){
            if(seen[i]==2){trusted+=y[i];offset+=y[i]*D[i];}
            else (!seen[i]?H:y[i]?N:P).push_back(i);
        }
        I p=N.size(),u=P.size(),r=H.size();
        Vec a=prefix(P,D,sign),c=prefix(N,D,-sign),h=prefix(H,D,sign);
        std::vector<Line> lines;
        for(I x=0;x<=r;x++){
            I t=sign==1?r-x:x;
            Line l{2*sign*t,50*h[t]+sign*t*(t-n),t};
            while(lines.size()>1){
                Line b=lines.back(),v=lines[lines.size()-2];
                if((b.q-v.q)*(b.m-l.m)<(l.q-b.q)*(v.m-b.m))break;
                lines.pop_back();
            }
            lines.push_back(l);
        }
        size_t k=0;
        I j=std::min(e,p),best=std::numeric_limits<I>::max(),bi=0,bj=0,bt=0;
        for(I z=-std::min(e,p);z<=std::min(e,u);z++){
            I left=std::max(I(0),-z),right=std::min({(e-z)/2,p,u-z});
            if(j>right || (j>left && a[j+z]+c[j]>=a[j+z-1]+c[j-1]))j--;
            if(j<left||j>right)return 4;
            I b=trusted+p+z;
            while(k+1<lines.size() && (lines[k].m-lines[k+1].m)*b>=lines[k+1].q-lines[k].q)k++;
            Line l=lines[k];
            I score=50*(sign*offset-c.back()+a[j+z]+c[j])-sign*b*(n-b)+l.m*b+l.q;
            if(score<best){best=score;bi=j+z;bj=j;bt=l.t;}
        }
        I idx=side*m+row;
        value[idx]=sign*best;
        I* w=witness+idx*n;
        for(I i=0;i<n;i++)w[i]=seen[i]==2?y[i]:0;
        for(I i=0;i<bi;i++)w[P[i]]=1;
        for(I i=bj;i<p;i++)w[N[i]]=1;
        for(I i=0;i<bt;i++)w[H[i]]=1;
    }
    return 0;
}
