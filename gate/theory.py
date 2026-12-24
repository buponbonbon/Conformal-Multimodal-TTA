from core import *
from itertools import product
from fractions import Fraction

def dual(d,y,mask,r):
    c=50*d
    n=len(y)
    def value(t):
        p=(n-t)//2
        gain=np.maximum(0,(2*y-1)*(c-t))*mask
        return t*p-p*(n-p)+np.minimum(c-t,0).sum()+np.sort(gain)[:n-r].sum()
    l,h=1-n,n-1
    while l<h:
        m=(l+h)//2
        if value(m)<value(m+1):l=m+1
        else:h=m
    return value(l)

def small():
    rng=np.random.default_rng(6401)
    Z=np.array(list(product([0,1],repeat=8)))
    k=Z.sum(1)
    batch=[]
    count=zero=unsafe=partial=feasible=0
    rates=[]
    for i in range(100):
        y=rng.permutation([0,1]*4)
        s=rng.integers(0,6,(3,8))
        s[0]+=rng.integers(0,10)*y
        a=(rankdata(s,axis=1)*2).astype(int)
        D=a[0]-a[1:]
        def direct(x):
            M=2*(x[:,None]>x)+(x[:,None]==x)
            return ((Z@M)*(1-Z)).sum(1)
        delta=direct(s[0])-np.maximum(direct(s[1]),direct(s[2]))
        assert np.array_equal(delta,(Z@D.T).min(1))
        # Enumerate distance to the nearest violating completion on each selection.
        dist=(Z@(Z[50*delta<=k*(8-k)]!=y).T).min(1)
        fixed=(Z@(Z[delta<=0]!=y).T).min(1)
        zero+=int((fixed!=dist).any())
        if dist.max():
            feasible+=1
            f=max(Fraction(int(v),int(b)) for v,b in zip(dist,k) if b)
            rates.append(str(f))
            partial+=int(f>Fraction(int(dist[-1]),8))
            first=np.flatnonzero(dist>0)
            unsafe+=int(dist[first[k[first].argmin()]]==1)
        for r in range(3):
            cert=np.ones(len(k),bool)
            for d in D:
                good=np.zeros(len(k),bool)
                for t in range(-7,8):
                    p=(8-t)//2
                    gain=Z*np.maximum(0,(2*y-1)*(50*d-t))
                    B=t*p-p*(8-p)+np.minimum(50*d-t,0).sum()
                    # Direct top-r subtraction and independent capped-gain representation.
                    trim=np.sort(gain,axis=1)[:,:8-r].sum(1)
                    caps=np.unique(gain)
                    assert np.array_equal(trim,np.max([np.minimum(gain,L).sum(1)-r*L for L in caps],axis=0))
                    good|=B+trim>0
                cert&=good
            batch.append([dict(zip("BAC",s.tolist()),y=y.tolist()),r,(dist>r).tolist()])
            assert np.all(~cert | (dist>r))
            count+=len(k)
    # Positive margin is not one affine decision on valid completions.
    # Score vectors tie the bottom two in A and swap their midrank in B.
    a=np.arange(16);a[1]=0
    b=np.arange(16);b[:2]=[1,0]
    d=(2*(rankdata(b)-rankdata(a))).astype(int)
    x=np.r_[1,0,1,np.zeros(13,int)]
    h=x.copy();h[3:15]=1
    u=x.copy();u[3:9]=1
    v=x.copy();v[9:15]=1
    assert np.array_equal(x+h,u+v)
    M=[int(50*d@z-z.sum()*(16-z.sum())) for z in [x,h,u,v]]
    assert M==[22,22,-14,-14]
    import subprocess
    js="""
    const audit=require('./gate/planner.js'),batch=JSON.parse(require('fs').readFileSync(0,'utf8'));
    let checks=0;
    for(const [data,r,expected] of batch)for(let i=0;i<256;i++){
      const mask=data.y.map((_,j)=>(i>>(7-j))&1);
      const ok=audit(data,0,8,{mask,r}).every(w=>w.pass);
      if(ok!==expected[i])throw Error('mismatch');checks++;
    }
    const A=Array.from({length:20},(_,i)=>i<6?2*Math.floor(i/2):i);
    const B=A.map((x,i)=>i<6?x+1-i%2:x),y=B.map((x,i)=>+(i<6?i%2===0:i<13));
    const edge=audit({A,B,C:A,y},0,20,{mask:y.map(()=>1),r:1})[0];
    console.log(JSON.stringify({edge,checks}));
    """
    out=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(batch).encode()))
    assert out['checks']==count and out['edge']['pass'] and out['edge']['margin']==0
    d=np.r_[np.tile([1,-1],3),np.zeros(14,int)]
    y=np.r_[np.tile([1,0],3),np.ones(7,int),np.zeros(7,int)]
    assert passes(d,y,np.ones(20,bool),1)
    save(64,dict(equal_sum_witness=M,zero_changed_tables=zero,enumerated_tables=100))
    save(65,dict(nominal_feasible=feasible,first_nominal_minimum_fails_one_error=unsafe))
    save(66,dict(exact_multicover_vs_dual=count,mismatches=0,trim_vs_caps=True))
    # At delta=.5, c=d for doubled midranks. Perfect separation vs reverse.
    y=np.array([0,0,1,1])
    d=(2*(rankdata(y)-rankdata(1-y))).astype(int)
    cand=Z[:16,4:]
    cand=cand[(cand!=y).sum(1)<=1]
    p=cand.sum(1)
    true=min(cand@d-p*(4-p))
    price=max(min(cand@d-t*p)+min(t*i-i*(4-i) for i in range(5)) for t in range(-3,4))
    assert (true,price)==(1,0)
    tests=0
    for n in (12,31,80,211):
        for i in range(200):
            y=rng.integers(0,2,n)
            s=rng.integers(0,8,(2,n))
            s[0]+=rng.integers(0,15)*y
            d=(2*(rankdata(s[0])-rankdata(s[1]))).astype(int)
            mask=rng.random(n)<rng.uniform(.35,1)
            r=int(rng.integers(0,1+n//4))
            assert (dual(d,y,mask,r)>0)==passes(d,y,mask,r)
            tests+=1
    for name,y,s,D in cxr():
        for d in D:
            for r in (0,1,2,100,285,286):
                m=np.ones(len(y),bool)
                assert (dual(d,y,m,r)>0)==passes(d,y,m,r)
                tests+=1
    save(67,dict(extra_checks=tests,edge=out,other_margin=dict(delta=.5,true=true,price=price)))
    return dict(exact_exclusive_thresholds=rates,partial_strictly_better=partial)

if __name__=='__main__':
    p=Path('results/E068')
    p.mkdir()
    (p/'small.json').write_text(json.dumps(small(),indent=2)+'\n')
