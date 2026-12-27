#include <algorithm>
#include <cmath>
#include <random>
#include <vector>
using namespace std;
// Each swap preserves the number of hidden rows. Penalize positive excess only.
extern "C" double hunt(double *loss,double *limit,int n,int m,int *order,int r,int seed,int steps){
    mt19937 rng(seed);
    uniform_real_distribution<double> random(0,1);
    vector<int> x(order,order+n);
    vector<double> residual(m),delta(m);
    auto excess=[](double a){return max(a,0.)+0.05*max(a,0.)*max(a,0.);};
    double e=0;
    for(int j=0;j<m;j++){
        residual[j]=-limit[j];
        for(int i=0;i<r;i++)residual[j]+=loss[x[i]*m+j];
        e+=excess(residual[j]);
    }
    double best=e;
    for(int t=0;t<steps&&best>1e-9;t++){
        int i=rng()%r,k=r+rng()%(n-r);
        const double *a=loss+x[i]*m,*b=loss+x[k]*m;
        double next=0;
        for(int j=0;j<m;j++){
            delta[j]=residual[j]+b[j]-a[j];
            next+=excess(delta[j]);
        }
        double temp=0.18*exp(-6.*t/steps);
        if(next<=e||random(rng)<exp((e-next)/temp)){
            e=next;swap(x[i],x[k]);residual.swap(delta);
            if(e<best){
                best=e;
                copy(x.begin(),x.end(),order);
            }
        }
    }
    return best;
}
