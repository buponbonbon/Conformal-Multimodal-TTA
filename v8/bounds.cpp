#include <vector>
#include <algorithm>
#include <cstdint>
using I=int64_t;
using V=std::vector<I>;
extern "C" int scan(I n,I m,const I* d,const I* y,const I* s,I e,I r,I* result){
  if(n<1||n>1024||m<1||m>20||e<0||e>n||r<0||r>1)return 1;
  for(I i=0;i<n;i++)if(s[i]<0||s[i]>2||y[i]<0||y[i]>1)return 2;
  for(I j=0;j<m;j++)for(I side=0;side<2;side++){
    I sign=1-2*side,base=0,p=0;
    V v[5]; // hidden, ordinary additions/removals, reviewed additions/removals
    for(I i=0;i<n;i++){
      I a=d[j*n+i];
      if(a < -2*n || a>2*n)return 3;
      if(!s[i])v[0].push_back(a*sign);
      else{
        base+=a*y[i];p+=y[i];
        v[2*s[i]-1+y[i]].push_back(sign*a*(1-2*y[i]));
      }
    }
    for(auto& w:v){
      std::sort(w.begin(),w.end());
      w.insert(w.begin(),0);
      for(size_t i=1;i<w.size();i++)w[i]+=w[i-1];
    }
    I best=INT64_MAX;
    for(I q=-e;q<=e;q++){
      I cost=INT64_MAX;
      for(I h=-r;h<=r;h++){
        if(h && v[h>0?3:4].size()<2)continue;
        I offset=h?v[h>0?3:4][1]:0;
        for(I b=std::max(I(0),h-q);b<(I)v[2].size();b++){
          I a=b+q-h;
          if(a>=(I)v[1].size()||a+b+std::abs(h)>e)break;
          cost=std::min(cost,v[1][a]+v[2][b]+offset);
        }
      }
      if(cost==INT64_MAX)continue;
      for(I k=0;k<(I)v[0].size();k++){
        I t=p+q+k;
        best=std::min(best,50*(sign*base+cost+v[0][k])-sign*t*(n-t));
      }
    }
    result[side*m+j]=sign*best;
  }
  return 0;
}
