#include "stop.cpp"
#include <chrono>
#include <unordered_map>
#include <string>
#include <functional>
using Clock=chrono::steady_clock;
struct Search{
 int n,r,*d,*c,*s,*q,D,fast;
 long calls=0;
 Clock::time_point deadline;
 unordered_map<string,int> memo;
 int visit(int h){
    if(Clock::now()>deadline)throw 1;
    string key((char*)s,n*sizeof(int));
    auto it=memo.find(key);
    if(it!=memo.end())return it->second;
    calls++;
    int status=audit(n,r,d,c,s),unit=1;
    for(int i=1;i<h;i++)unit*=D;
    if(!(status&4))return memo[key]=h?unit*D:1;
    if(!h || (status&8))return memo[key]=0;
    vector<vector<int>> groups(4*(D+1));
    for(int i=0;i<n;i++)if(s[i]<0)groups[c[i]*(D+1)+q[i]].push_back(i);
    int best=0;
    for(auto &g:groups)if(!g.empty()){
        sort(g.begin(),g.end(),[&](int a,int b){return d[a]<d[b]||(d[a]==d[b]&&a<b);});
        int w=q[g.front()];
        auto child=[&](int j,int x){int i=g[j];s[i]=x;int v=visit(h-1);s[i]=-1;return v;};
        auto probe=[&](int j){int a=child(j,0),b=child(j,1);best=max(best,(D-w)*a+w*b);return pair<int,int>(a,b);};
        if(!fast){for(int j=0;j<(int)g.size();j++)probe(j);continue;}
        auto left=probe(0);
        if(g.size()==1)continue;
        auto right=probe(g.size()-1);
        if(h==1)continue;
        function<void(int,int,int,int)> split=[&](int l,int u,int oneL,int zeroU){
            if(u-l<2 || (D-w)*zeroU+w*oneL<=best)return;
            int mid=(l+u)/2;
            auto v=probe(mid);
            split(l,mid,oneL,v.first);split(mid,u,v.second,zeroU);
        };
        split(0,g.size()-1,left.second,right.first);
        if(best==D*unit)break;
    }
    return memo[key]=best;
 }
};
extern "C" long depth(int n,int r,int*d,int*c,int*s,int*q,int D,int fast,int h,long*cnt){
 Search a{n,r,d,c,s,q,D,fast};
 a.deadline=Clock::now()+chrono::seconds(5);
 int v=-1;
 try{v=a.visit(h);}catch(int){}
 *cnt=a.calls;return v;
}
