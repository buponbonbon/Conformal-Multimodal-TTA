// n <= 512. Doubled midrank differences. Return existential A, F, joint and universal joint bits.
#include <algorithm>
#include <vector>
using namespace std;
extern "C" int audit(int n,int r,int*d,int*c,int*s){
 struct Item {int sum,hi,lo;};
 vector<int> g[4]; int fixed[4]={},tot[4]={},base=0,hi=-9999,lo=9999;
 for(int i=0;i<n;i++){
  int j=c[i];tot[j]++;
  if(s[i]<0)g[j].push_back(d[i]);
  else if(s[i]){fixed[j]++;base+=d[i];hi=max(hi,d[i]);}
  else lo=min(lo,d[i]);
 }
 vector<Item> v[4];
 for(int j=0;j<4;j++){
  auto &a=g[j];sort(a.begin(),a.end(),greater<int>());
  int z=0;
  for(int k=0;k<=(int)a.size();k++){
   v[j].push_back({z,k?a.front():-9999,k<(int)a.size()?a.back():9999});
   if(k<(int)a.size())z+=a[k];
  }
 }
 int mb=tot[2]+tot[3],ma=tot[1]+tot[3],bits=8;
 auto auc=[&](int p,int z){return p>0&&p<n&&50*z>p*(n-p);};
 auto f=[&](int p,int b,int a){
  for(int u:{1,4}){
   int w=5-u,U=u*p+w*mb,W=u*p+w*ma;
   if(500LL*(b*W-a*U)<=1LL*U*W)return false;
  }
  return true;
 };
 int k[4];
 for(k[0]=0;k[0]<(int)v[0].size();k[0]++)
 for(k[1]=0;k[1]<(int)v[1].size();k[1]++)
 for(k[2]=0;k[2]<(int)v[2].size();k[2]++)
 for(k[3]=0;k[3]<(int)v[3].size();k[3]++){
  int p=0,b=0,a=0,z=base,h=hi,l=lo,m[4];
  for(int j=0;j<4;j++){
   m[j]=fixed[j]+k[j];p+=m[j];b+=m[j]*(j/2);a+=m[j]*(j%2);
   auto t=v[j][k[j]];z+=t.sum;h=max(h,t.hi);l=min(l,t.lo);
  }
  bool A=auc(p,z)&&(!r||(auc(p-1,z-h)&&auc(p+1,z+l)));
  bool F=f(p,b,a);
  if(r)for(int j=0;j<4&&F;j++){
   if(m[j])F=f(p-1,b-j/2,a-j%2);
   if(F&&m[j]<tot[j])F=f(p+1,b+j/2,a+j%2);
  }
  bits|=A+2*F+4*(A&&F);
  if(bits&8){
   // reverse prefixes minimize the robust rank margin
   z=base;h=hi;l=lo;
   for(int j=0;j<4;j++){
    int t=g[j].size()-k[j];
    z+=v[j].back().sum-v[j][t].sum;
    if(k[j])h=max(h,g[j][t]);
    if(t)l=min(l,g[j][t-1]);
   }
   if(!F||!auc(p,z)||(r&&(!auc(p-1,z-h)||!auc(p+1,z+l))))bits&=7;
  }
  if(bits==7)return bits;
 }
 return bits;
}
