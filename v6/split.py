# RUN 355 Complete remaining lifetime gaps via integral priced exchange enumeration on each PASS slope. Store re-playable nonnegative prices and verify every residual.
from dual import *
from audit import validate
def finish(D,y,b,stored=None):
    r=1024-b;row=forms(D,y);ts=set(allowed(row,b))
    log=[];nodes=0;unresolved=0
    while ts:
        if stored is None:
            t=sorted(ts)[len(ts)//2]
            a,h=row(0,t);g,k=row(1,0)
            lp=linprog(-np.ones(1024),A_ub=[a,g],b_ub=[h,k],bounds=(0,1))
            weights=np.rint(-lp.ineqlin.marginals*10**9).astype('int64')
            if np.sort(weights[0]*a+weights[1]*g)[:r].sum()<=weights[0]*h+weights[1]*k:
                expansion=boundary(row,r,t)
            else:expansion=None
            if expansion is None:U=[0];v=weights.tolist()
            else:U,v=expansion[2:4]
        else:t,U,v=stored[len(log)]
        assert t in ts and len(U)<30 and len(v)==len(U)+1 and min(v)>=0 and max(v)<=10**10
        assert all(type(u)==int and abs(u)<=2048 for u in U)
        log.append([t,U,v])
        M,V=map(np.array,zip(*(row(1,u) for u in U)))
        fixed=np.array(v[1:])@M;bound=int(np.array(v[1:])@V)
        for q in list(ts):
            g,h=row(0,q)
            price=fixed+v[0]*g
            slack=bound+v[0]*h-int(np.partition(price,r-1)[:r].sum())
            if slack<0:ts.remove(q)
        if t not in ts:continue
        ts.remove(t);unresolved+=1
        g,h=row(0,t);price=v[0]*g+fixed
        order=np.argsort(price,kind='stable')
        keep=order[:r];other=order[r:]
        slack=bound+v[0]*h-int(price[keep].sum())
        bits=np.zeros(1024,bool);bits[keep]=True
        B,W=row(1,0)
        def walk(i,j,cap,a,c):
            nonlocal nodes
            nodes+=1
            if a<=h and c<=W:
                z=y.copy();z[bits]=-1
                if all(verdict(D,z)):return np.flatnonzero(~bits).tolist()
            if j==len(other):return
            for x in range(i,-1,-1):
                u=keep[x]
                if price[other[j]]-price[u]>cap:break
                bits[u]=False
                for k in range(j,len(other)):
                    w=other[k];delta=price[w]-price[u]
                    if delta>cap:break
                    bits[w]=True
                    ans=walk(x-1,k+1,cap-delta,a+g[w]-g[u],c+B[w]-B[u])
                    if ans is not None:return ans
                    bits[w]=False
                bits[u]=True
        rows=walk(r-1,0,slack,int(g[keep].sum()),int(B[keep].sum()))
        if rows is not None:return 'rows',rows,nodes,unresolved
    if stored is not None:assert len(log)==len(stored)
    return 'exchange',log,nodes,unresolved
if __name__=='__main__':
    with open('results/E'+sys.argv[1]+'/proof.jsonl','w') as f:
        for name,s,y,d,o in panels(10):
            if name not in ('Higgs_0_10','eye_movements_1_10'):continue
            b=569 if name.startswith('Higgs') else 702
            how,obj,n,u=finish(d[:2],y,b)
            if how=='rows':validate(d[:2],y,b,how,obj)
            else:assert finish(d[:2],y,b,obj)[0]=='exchange'
            print(name,b,how,n,u)
            print(json.dumps([name,b,how,obj]),file=f)
    print('PASS both remaining lifetime boundaries determined')
