# RUN 584b Fix independent oracle to permit only one outside error, skipping triples needing two. Unchanged data and gates.
# RUN 584 Direct pair counts, same-completion support and padding controls, independent check of the two external response tables.
from field32 import *
from hyper32 import embed,game
import random
def validate():
 source=pd.read_csv('results/E568/external.csv')
 for name,a,t in sources():
    ids=np.random.default_rng(568).permutation(len(a)//6)
    rows=[]
    bits=np.arange(4096)[:,None]>>np.arange(12)&1
    for j in range(len(ids)//12):
        g=ids[12*j:12*j+12];v=a.reshape(-1,6)[g];r=t.reshape(-1,6)[g]
        s=np.array([m[:,list(h)].sum(1) for w in [1,2] for h in combinations(range(4),w) for m in [v,-r]])
        Q=2*(s[:,:,None]>s[:,None,:])+(s[:,:,None]==s[:,None,:])
        z=(bits^v[:,4]).astype(float);p=z.sum(1)
        d=((z@(Q[::2]-Q[1::2]))*(1-z)).sum(2)
        tests=50*d>p*(12-p)
        stable=(tests[:,bits.sum(1)<=2]==tests[:,:1]).all(1)
        bad=(tests[stable]!=tests[stable,:1]).any(0)
        flips=v[:,4]^v[:,5]
        triples=bits[bad&(bits.sum(1)<=3)]
        # All fixed batches, tested by the actual allowed masks.
        masks=bits[7::8]
        valid=masks[(masks@triples.T!=2).all(1)]
        F=valid[valid.sum(1).argmin()]
        assert (valid>=F).all()
        P=[]
        for c in bits[:7,:3]:
            require=triples[((triples[:,:3]==c).all(1))&(triples[:,3:].sum(1)<=1)].any(0)
            B=np.maximum(bits[7],require)
            assert not (bad&((bits*B).sum(1)<=2)&((bits*(1-B)).sum(1)<=1)&(bits[:,:3]==c).all(1)).any()
            P.append(B)
        B=P[min(6,flips[:3]@[1,2,4])] if sum(flips[:3])<=2 else bits[7]
        cost=np.rint(r[:,5]*1e6).astype(int)
        item=source[(source.source==name)&(source.k==2)&(source.block==j)].iloc[0]
        assert [F@cost,max(np.array(P)@cost),B@cost,stable.sum()]==[item.fixed,item.worst,item.realized,item.stable]
        both=F@flips<=2 and B@flips<=2 and (1-F)@flips<=1 and (1-B)@flips<=1
        rows.append([int(both),int(stable.any()),F@cost,B@cost,bad[flips@(1<<np.arange(12))]])
    x=np.array(rows)
    for tag,w in [('both',x[:,0]>0),('live_both',x[:,0]*x[:,1]>0)]:
        y=x[w];assert not y[:,4].any()
        print(name,tag,len(y),y[:,2:4].sum(0),round(1-y[:,3].sum()/y[:,2].sum(),5))
def proof():
 # Explicit balanced rescue: use the actual permutations from the construction.
 import inspect
 g={'np':np}
 exec(inspect.getsource(embed).replace('return q+1','return s,r,y'),g)
 D=[]
 for edge in [(0,1,2),(2,3)]:
    s,r,y=g['embed'](len(edge),10)
    perm=list(edge)+[i for i in range(len(y)) if i not in edge]
    d=np.empty_like(s);d[perm]=s-r
    D.append(d)
 D=np.array(D);p=y.sum()
 bad=[]
 for i in range(16):
    z=y.copy();z[:4]=np.arange(4)*0+((i>>np.arange(4))&1)
    if 100*max(D@z)>z.sum()*(len(y)-z.sum()):bad.append(i)
 assert set(bad)=={7,12,13,14,15}
 # Labels on padding rows yield no positive gain. Up to three flips cannot create a new minimal reversal.
 assert all((d[4:]*(1-2*y[4:])<=0).all() for d in D)
 from free32 import oracle
 assert oracle(4,2,3,[7,12,13,14],[1]*4)==(float('inf'),3)
 checks=0
 for k in [1,2,3,5]:
    for e in [2,3,5]:
        for graph in range(64):
            edges=[b for i,b in enumerate([3,5,9,6,10,12]) if graph>>i&1]
            opt=min(i.bit_count() for i in range(16) if all(i&b for b in edges))
            # Private pads do not help more than replacing them with an endpoint.
            residual=[b|(((1<<(e-2))-1)<<(4+j*(e-2))) for j,b in enumerate(edges)]
            def hit(E):
                if not E:return 0
                return 1+min(hit([b for b in E if not (1<<i)&b]) for i in range(E[0].bit_length()) if E[0]>>i&1)
            assert k+hit(residual)==k+opt;checks+=1
 print('padding checks',checks)
if __name__=='__main__':
 proof();validate();print('PASS rescue, covers and independent primary response checks')
