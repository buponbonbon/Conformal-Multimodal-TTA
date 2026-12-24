from theory import dual
from price import *
_,y,s,D=list(cxr())[1]
n=len(y)
assert n==26684
# Use a variable aggregation weight within each price rectangle.
# At its four corners F(w) is convex (maximum of affine functions).
def veto(r,k):
    A,B=[Price(d,y,r) for d in D]
    stack=[(1-n,n-1,1-n,n-1)]
    nodes=0
    while stack:
        l,h,u,v=stack.pop()
        nodes+=1
        if nodes>600:return False,nodes
        corners=list(product(A.envelope(l,h),B.envelope(u,v)))
        # A separating weight suffices, no conclusion if search incomplete.
        left,right=0,10000
        blocked=False
        while left<=right:
            w=(left+right)//2
            for (a,g),(b,f) in corners:
                vals=w*g+(10000-w)*f
                pick=np.argpartition(vals,n-k)[n-k:]
                A1=a+g[pick].sum()
                B1=b+f[pick].sum()
                if w*A1+(10000-w)*B1>=10000:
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
if __name__=='__main__':
    out=dict(exclusions={},plans={})
    for bp in [169,168,167,166,165,164,163,162]:
        z=exclude_rate(bp)
        print('excluded',bp,bool(z),flush=True)
        if not z:break
        out['exclusions'][bp]=z
    for bp in range(162,min(out['exclusions'],default=170)):
        z=find(bp)
        print('found',bp,z,flush=True)
        if not z:break
        out['plans'][bp]=z
    Path('results/E068/large.json').write_text(json.dumps(out,indent=2,default=int)+'\n')
