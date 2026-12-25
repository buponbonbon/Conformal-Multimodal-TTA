// Exact feasibility for a fixed cap; input via stdin, output via stdout.
#include <bits/stdc++.h>
using namespace std;
using V=vector<int>;
using Box=array<int,8>;
int mode,n,r,k,ma,mb,goal[2],calls,cap;
V D,Y,C,asc,catOrder,witness;
array<V,8> groups;
bool rawF(const Box &t){
 if(mode==1)return true;
 int g[3][4]={};
 for(int i=0;i<8;i++){
  g[i%2][i/2]=t[i];g[2][i/2]+=int(groups[i].size())-t[i];
 }
 for(int rem=0;rem<=min(r,goal[1]);rem++)for(int add=0;add<=min(goal[0],r-rem);add++){
  int x=0,y=0,p=goal[1]-rem+add;
  for(int s=0;s<2;s++){
   int q=s?goal[1]-rem:add;
   for(int c:catOrder){
    int m=min(q,g[s][c]);q-=m;x+=m*(c/2);y+=m*(c%2);
   }
  }
  auto pass=[&](){
   for(int v:{1,4}){
    long long U=(5-v)*p+v*mb,W=(5-v)*p+v*ma;
    if(500*(x*W-y*U)<=U*W)return false;
   }
   return true;
  };
  if(!pass())return false;
  for(int c:catOrder)for(int j=0;j<g[2][c];j++){
   x+=c/2;y+=c%2;p++;
   if(!pass())return false;
  }
 }
 return true;
}
V materialize(const Box&t){
 V mask(n);
 for(int g=0;g<8;g++)for(int j=0;j<t[g];j++)mask[groups[g][j]]=1;
 return mask;
}
bool rawA(const Box &t){
 if(mode==2)return true;
 V mask=materialize(t),plus,minus,freecost;
 long long base=0;
 for(int i:asc){
  if(!mask[i])freecost.push_back(D[i]);
  else if(Y[i]){minus.push_back(D[i]);base+=D[i];}
  else plus.push_back(D[i]);
 }
 long long a=base;
 for(int i=0;i<=min(goal[1],r);i++){
  if(i)a-=minus[minus.size()-i];
  long long b=a;
  for(int j=0;j<=min(goal[0],r-i);j++){
   if(j)b+=plus[j-1];
   int p=goal[1]-i+j;
   long long z=b-1LL*p*(n-p);
   for(int v:freecost){
    int inc=v+2*p+1-n;
    if(inc>=0)break;
    z+=inc;p++;
   }
   if(z<=0)return false;
  }
 }
 return true;
}

// Under mode 3, the common set must contain a globally minimum
// certificate for each metric. Each inner choice can use its own labels.
int target[2];
V allowed[2];
Box fullbox;
bool sub(const Box&t,int metric,int positives){
 int old0=goal[0],old1=goal[1];
 goal[0]=target[metric]-positives;goal[1]=positives;
 Box pick={};
 for(int s=0;s<2;s++){
  int need=goal[s];
  if(metric==1){
   for(int j=0;j<4;j++){
    int i=2*catOrder[s?3-j:j]+s;
    pick[i]=min(need,t[i]);need-=pick[i];
   }
  }else{
   while(need){
    int idx=-1,v=INT_MIN;
    for(int i=s;i<8;i+=2)if(pick[i]<t[i]){
     int w=(2*s-1)*D[groups[i][pick[i]]];
     if(w>v){idx=i;v=w;}
    }
    if(idx<0)break;
    pick[idx]++;need--;
   }
  }
  if(need){goal[0]=old0;goal[1]=old1;return false;}
 }
 bool pass=metric==1?rawF(pick):rawA(pick);
 goal[0]=old0;goal[1]=old1;
 return pass;
}
bool supports(const Box&t,int metric){
 for(int p:allowed[metric]){
  if(p>goal[1]||target[metric]-p>goal[0])continue;
  if(sub(t,metric,p))return true;
 }
 return false;
}
bool acheck(const Box&t){return mode==3?supports(t,0):rawA(t);}
bool fcheck(const Box&t){return mode==3?supports(t,1):rawF(t);}
bool save(const Box&t){witness=materialize(t);return true;}
bool dfs(Box l,Box h){
 if(++calls>cap)throw 1;
 Box f=l,a=l;
 for(int s:{0,1}){
  int m=goal[s];
  for(int i=s;i<8;i+=2)m-=l[i];
  int left=m;
  for(int j=0;j<4;j++){
   int i=2*catOrder[s?3-j:j]+s;
   int take=min(h[i]-l[i],left);f[i]+=take;left-=take;
  }
  if(left||m<0)return false;
 }
 if(!fcheck(f))return false;
 if(mode==2)return save(f);
 for(int s:{0,1}){
  int left=goal[s];
  for(int i=s;i<8;i+=2)left-=l[i];
  while(left-->0){
   int idx=-1,v=INT_MIN;
   for(int i=s;i<8;i+=2)if(a[i]<h[i]){
    int w=(2*s-1)*D[groups[i][a[i]]];
    if(w>v){idx=i;v=w;}
   }
   a[idx]++;
  }
 }
 if(!acheck(a))return false;
 if(fcheck(a))return save(a);
 if(acheck(f))return save(f);
 int j=0;
 for(int i=1;i<8;i++)if(abs(f[i]-a[i])>abs(f[j]-a[j]))j=i;
 if(a[j]==f[j])throw logic_error("contradiction");
 int mid=(a[j]+f[j])/2;
 Box H=h,L=l;H[j]=mid;L[j]=mid+1;
 return dfs(l,H)||dfs(L,h);
}
bool feasible(int size){
 k=size;
 Box l={},h={};
 int positive=0;
 for(int i=0;i<8;i++){
  h[i]=groups[i].size();
  if(i%2)positive+=h[i];
 }
 for(int m=max(0,k-n+positive);m<=min(positive,k);m++){
  goal[1]=m;goal[0]=k-m;
  if(dfs(l,h))return true;
 }
 return false;
}
int main(int argc,char**argv){
 if(argc>1)mode=atoi(argv[1]);
 int lo,hi;
 cin>>n>>r>>lo>>hi>>cap;
 for(int i=0;i<n;i++){
  int d,c,y;cin>>d>>c>>y;
  D.push_back(d);Y.push_back(y);C.push_back(c);
  groups[c*2+y].push_back(i);
  ma+=c%2;mb+=c/2;asc.push_back(i);
 }
 catOrder=ma<mb?V{1,3,0,2}:V{1,0,3,2};
 sort(asc.begin(),asc.end(),[](int i,int j){return D[i]<D[j];});
 for(auto &g:groups)sort(g.begin(),g.end(),[](int i,int j){return (2*Y[i]-1)*D[i]>(2*Y[j]-1)*D[j];});
 if(mode==3){
  for(int i=0;i<8;i++)fullbox[i]=groups[i].size();
  for(int a=0;a<2;a++){
   target[a]=atoi(argv[2+a]);
   for(int j=0;j<=target[a];j++)if(sub(fullbox,a,j))allowed[a].push_back(j);
   if(allowed[a].empty())return 2;
  }
 }
 try{
  while(lo<hi){
   int mid=(lo+hi)/2;
   if(feasible(mid))hi=mid;else lo=mid+1;
  }
 }catch(int){}
 cout<<lo<<" "<<hi<<" "<<calls;
 for(int i=0;i<(int)witness.size();i++)if(witness[i])cout<<" "<<i;
 cout<<endl;
}
