from theory import dual
from price import *
_,y,s,D=list(cxr())[1]
n=len(y)
assert n==26684
# Use a variable aggregation weight within each price rectangle.
# At its four corners F(w) is convex (maximum of affine functions).
class Strength(Price):
    def __init__(self,d,y,r):
        super().__init__(d,y,0)
        self.r=r

    def envelope(self,l,h):
        box=super().envelope(l,h)
        if not self.r:return box
        low=np.minimum(box[0][1],box[1][1])
        # Any size of high-gain group satisfying the strict precondition works.
        for m in [self.r,self.r+3,self.r+12,self.r+50,self.r+150,self.r+500,self.r+2000]:
            if m>len(low):break
            high=np.argpartition(-low,m-1)[:m]
            lam=low[high].min()
            if lam<=0:break
            if any(a+g.sum()-g[high].sum()>=0 for a,g in box):continue
            F=high[np.argpartition(-low[high],self.r-1)[:self.r]]
            for _,g in box:g[F]=lam
            return [(a-self.r*lam,g) for a,g in box]
        # F may always be ignored, even if no high-gain bound was found.
        F=np.argpartition(-low,self.r-1)[:self.r]
        for _,g in box:g[F]=0
        return box

def veto(r,k,D=D,y=y):
    n=len(y)
    A,B=[Strength(d,y,r) for d in D]
    stack=[(1-n,n-1,1-n,n-1)]
    nodes=0
    while stack:
        l,h,u,v=stack.pop()
        nodes+=1
        if nodes>900:return False,nodes
        corners=list(product(A.envelope(l,h),B.envelope(u,v)))
        # A separating weight suffices, no conclusion if search incomplete.
        left,right=0,10000
        blocked=False
        while left<=right:
            w=(left+right)//2
            for (a,g),(b,f) in corners:
                vals=w*g+(10000-w)*f
                pick=np.argpartition(vals,n-k)[n-k:] if k else np.array([],int)
                A1=a+g[pick].sum()
                B1=b+f[pick].sum()
                if w*A1+(10000-w)*B1>=0:
                    if A1>=B1:right=w-1
                    else:left=w+1
                    break
            else:
                blocked=True
                break
        if blocked:continue
        if l==h and u==v:return False,nodes
        if h-l>=v-u:
            m=(l+h)//2
            stack.extend([(l,m,u,v),(m+1,h,u,v)])
        else:
            m=(u+v)//2
            stack.extend([(l,h,u,m),(l,h,m+1,v)])
    return True,nodes

def exclude_rate(bp):
    L=12454
    trace=[]
    while True:
        r=L*bp//10000
        if r>=286:return trace
        for step in [32,12,4,1]:
            k=((r+step)*10000-1)//bp
            ok,visits=veto(r,k)
            if ok:
                trace.append([L,k,r,visits]);L=k+1
                break
        else:return None

def find(bp):
    # For a given size, bisect the weight toward the contrast that fails.
    for r in range(285,210,-1):
        k=((r+1)*10000-1)//bp
        t=n-2*y.sum()
        g=np.maximum(0,(2*y-1)*(D*50-t))
        left,right=0,10000
        while left<=right:
            w=(left+right)//2
            m=np.zeros(n,bool)
            m[np.argsort(-(w*g[0]+(10000-w)*g[1]),kind='stable')[:k]]=True
            v=[dual(d,y,m,r) for d in D]
            if min(v)>0:
                assert all(passes(d,y,m,r) for d in D)
                return dict(k=k,r=r,t=t,w=w,price_margin=v)
            if v[0]<v[1]:left=w+1
            else:right=w-1
    return None
import subprocess
rng=np.random.default_rng(7201)
Z=np.array(list(product([0,1],repeat=8)))
p=Z.sum(1)
batch=[]
blocked=0
for i in range(100):
    y0=rng.permutation([0,1]*4)
    s0=rng.integers(0,7,(3,8))
    s0[0]+=rng.integers(0,9)*y0
    R=(2*rankdata(s0,axis=1)).astype(int)
    rows=R[0]-R[1:]
    costs=50*(Z@rows.T)-p[:,None]*(8-p[:,None])
    distance=Z@(Z!=y0).T
    vals=[]
    for r in range(9):
        worst=np.where((distance<=r)[:,:,None],costs,10**9).min(axis=1)
        vals.append(worst.tolist())
        k=(i+r)%9
        if veto(r,k,rows,y0)[0]:
            blocked+=1
            assert not ((p<=k)&(worst.min(1)>0)).any()
    batch.append([dict(zip('BAC',s0.tolist()),y=y0.tolist()),vals])
js="""
const audit=require('./gate/planner.js'),batch=JSON.parse(require('fs').readFileSync(0,'utf8'));
let checks=0,corrected=0;
for(const [data,vals] of batch)for(let r=0;r<=8;r++)for(let i=0;i<256;i++){
  const mask=data.y.map((_,j)=>(i>>(7-j))&1);
  audit(data,0,8,{mask,r,exact:true}).forEach((w,j)=>{
    if(w.minimum!==vals[r][i][j])throw Error('incorrect value '+JSON.stringify(w));
    if(w.minimum>w.margin)corrected++;
    checks++;
  })
}
console.log(JSON.stringify({checks,corrected}))
"""
out=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(batch).encode()))
out.update(rejections=blocked,budget_checks=900)
print(out,flush=True)
out['trace']=exclude_rate(167)
print('excluded',bool(out['trace']),flush=True)
save(73,out)
