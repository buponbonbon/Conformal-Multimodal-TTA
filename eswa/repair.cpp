#include <algorithm>
#include <numeric>
#include <vector>
#include <cmath>
using namespace std;
// 100 times paired rank margin numerator, n <= 2048
extern "C" void bounds(int n,const int*d,const int*ord,const int*y,int*L,int*U){
 int p=0,base=0;
 for(int i=0;i<n;i++)if(y[i]==1){p++;base+=50*d[i];}
 *L=*U=base-p*(n-p);
 int l=p,h=p,a=base,b=base;
 for(int k=0;k<n;k++){
    int i=ord[k],j=ord[n-1-k];
    if(y[i]<0){a+=50*d[i];++l;*L=min(*L,a-l*(n-l));}
    if(y[j]<0){b+=50*d[j];++h;*U=max(*U,b-h*(n-h));}
 }
}
extern "C" void shift(int n,const int*d,const int*old,const int*y,int*L,int*U){
 for(int i=0;i<n;i++){
    int diff=50*(d[i]-old[i]);
    if(y[i]==1){*L+=diff;*U+=diff;}
    if(y[i]<0){*L+=min(0,diff);*U+=max(0,diff);}
 }
}
extern "C" int replay(int n,int m,int*D,int*old,int*truth,int*y,int*L,int*U,int policy,int*trace,int*stats){
 vector<vector<int>> order(m);
 vector<int> open(m,1);
 vector<double> score(n);
 int count=0;
 if(old && policy==3){
    for(int j=0;j<m;j++){
        shift(n,D+n*j,old+n*j,y,L+j,U+j);
        if(L[j]>0||U[j]<=0){open[j]=0;stats[0]++;}
    }
 }
 while(true){
    fill(score.begin(),score.end(),0.);
    int active=0;
    for(int j=0;j<m;j++)if(open[j]){
        int*d=D+j*n;
        auto&o=order[j];
        if(o.empty()){
            o.resize(n);iota(o.begin(),o.end(),0);
            sort(o.begin(),o.end(),[&](int a,int b){return d[a]<d[b];});
        }
        bounds(n,d,o.data(),y,L+j,U+j);stats[1]++;
        if(L[j]>0||U[j]<=0){open[j]=0;continue;}
        active++;
        double denom=0;
        if(policy>=2)for(int i=0;i<n;i++)if(y[i]<0)denom+=abs(d[i]);
        for(int i=0;i<n;i++)if(y[i]<0){
            double v=abs(d[i]);
            if(policy==0)score[i]=max(score[i],v);
            else score[i]+=policy==1?v:v/max(1.,denom);
        }
    }
    if(!active)return count;
    int i=-1;
    for(int k=0;k<n;k++)if(y[k]<0 && (i<0 || score[k]>score[i]))i=k;
    if(i<0)return -1;
    trace[count++]=i;y[i]=truth[i];
 }
}
