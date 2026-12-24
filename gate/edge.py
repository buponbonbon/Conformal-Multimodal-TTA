from large import *
def support(d,m,r):
    c=d*50
    def f(t):
        p=(n-t)//2
        g=np.maximum(0,(2*y-1)*(c-t))*m
        return t*p-p*(n-p)+np.minimum(0,c-t).sum()+np.partition(g,n-r)[:n-r].sum()
    l,h=1-n,n-1
    while l<h:
        a=(l+h)//2
        if f(a)<f(a+1):l=a+1
        else:h=a
    return l,f(l)

def build():
    best=-10**15
    for r in range(285,249,-1):
        k=((r+1)*10000-1)//167
        T=np.full(2,n-2*y.sum())
        for iteration in range(6):
            g=np.maximum(0,(2*y-1)*(D*50-T[:,None]))
            lo,hi=0,1000000
            vm=-10**16
            while lo<=hi:
                w=(lo+hi)//2
                m=np.zeros(n,bool)
                m[np.argsort(-(w*g[0]+(1000000-w)*g[1]),kind='stable')[:k]]=True
                prices,v=map(np.array,zip(*[support(d,m,r) for d in D]))
                if min(v)>vm:vm=min(v);nextT=prices
                if min(v)>best:
                    best=min(v)
                    row=dict(k=k,r=r,T=T.tolist(),w=w,v=v.tolist(),support=prices.tolist())
                if best>0:
                    assert all(passes(d,y,m,r) for d in D)
                    return row
                if v[0]<v[1]:lo=w+1
                else:hi=w-1
            if np.array_equal(T,nextT):break
            T=nextT
    return row

row=build()
print(row,flush=True)
out={'candidate':row}
if min(row['v'])<=0:
    out['trace']=exclude_rate(167)
Path('results/E071/edge.json').write_text(json.dumps(out,indent=2,default=int)+'\n')
