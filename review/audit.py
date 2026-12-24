"""Fresh independent oracle; Python standard library only. Run at repository root."""
from itertools import product, accumulate
from pathlib import Path
import random,csv,json,hashlib,time
from collections import Counter

def ranks(v):
    hist=Counter(v)
    r={}
    j=0
    for x,count in sorted(hist.items()):
        r[x]=2*j+count+1
        j+=count
    return [r[x] for x in v]

def direct(s,z):
    return sum((2 if a>b else int(a==b)) for a,x in zip(s,z) if x
               for b,y in zip(s,z) if not y)

def margin(d,state,r,a,b,verify=False):
    # h: positives among reviewed. j: positives among reviewed zeros.
    n=len(d)
    rev=sorted((x,v==0) for x,v in zip(d,state) if v!=-1)
    A=list(accumulate((x for x,v in rev if not v),initial=0))
    B=list(accumulate((x for x,v in rev if v),initial=0))
    F=list(accumulate(sorted(x for x,v in zip(d,state) if v==-1),initial=0))
    P=len(A)-1
    def free(h,f):return b*F[f]-2*a*(h+f)*(n-h-f)
    f=len(F)-1
    j=0
    curves=[[],[]]
    for h in range(len(rev)+1):
        if h:j+=int(rev[h-1][1])
        if abs(h-P)>r:continue
        l=min(j,(r+h-P)//2)
        assert max(0,h-P)<=l<=min(h,len(B)-1)
        while f and free(h,f-1)<=free(h,f):f-=1
        val=b*(A[h-l]+B[l])+free(h,f)
        curves[h%2].append(val)
        if verify:
            assert val==min(b*(A[h-x]+B[x])+free(h,g)
                for x in range(max(0,h-P),min(len(B)-1,h,(r+h-P)//2)+1)
                for g in range(len(F)))
    for seq in curves:
        assert all(i+k>=2*j for i,j,k in zip(seq,seq[1:],seq[2:]))
        assert all(x==min(seq) for i,x in enumerate(seq)
                   if (not i or seq[i-1]>=x) and (i+1==len(seq) or seq[i+1]>=x)) if verify else True
    return min(map(min,filter(bool,curves)))

def price(d,state,r):
    # Direct linear minimization at every integer price. No cutoff or tie formula.
    n=len(d)
    peak=-10**12
    for t in range(1-n,n):
        base=sum(min(0,50*x-t) if y==-1 else y*(50*x-t) for x,y in zip(d,state))
        changes=sorted(min(0,(1-2*y)*(50*x-t)) for x,y in zip(d,state) if y!=-1)
        peak=max(peak,base+sum(changes[:r])+min(t*p-p*(n-p) for p in range(n+1)))
    return peak

def check():
    rng=random.Random(7401)
    count=0
    gaps=Counter()
    n=6
    labels=list(product(range(2),repeat=n))
    tables=[([0]*6,[0]*6),(list(range(6)),list(range(5,-1,-1)))]
    tables += [(rng.choices(range(4),k=n),rng.choices(range(5),k=n)) for _ in range(10)]
    for s,u in tables:
        d=[x-y for x,y in zip(ranks(s),ranks(u))]
        truth=[(direct(s,z)-direct(u,z),sum(z)*(n-sum(z))) for z in labels]
        for state in product([-1,0,1],repeat=n):
            dist=[sum(x!=-1 and x!=y for x,y in zip(state,z)) for z in labels]
            for r in range(n-state.count(-1)+1):
                for a,b in [(0,1),(1,100),(1,37),(1,2),(1,1)]:
                    M=margin(d,state,r,a,b,True)
                    assert M==min(b*c-2*a*p for (c,p),e in zip(truth,dist) if e<=r)
                    if b==100:
                        gap=M//2-price(d,state,r)
                        assert gap in [0,1]
                        gaps[gap]+=1
                    count+=1
    return dict(tables=len(tables),margins_checked=count,gaps=gaps)

def rsna(raw=False):
    tables={}
    for line in Path('claims/inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        if not name.startswith('rsna'):continue
        f=Path('/tmp/cxr34')/name
        assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
        with open(f) as h:
            t={r['patientId']:r for r in csv.DictReader(h)}
        assert len(t)==26684
        tables[name]=t
    labels=tables['rsna_labels.csv']
    ids=sorted(labels)
    y=[int(labels[i]['target_any']) for i in ids]
    def read(model):
        v=tables['rsna_predictions_'+model+'.csv']
        return ranks([float(v[i]['score']) for i in ids])
    b=read('densenet121')
    D=[[j-k for j,k in zip(b,read(name))] for name in ['efficientnet_b0','resnet50']]
    if raw:return y,D
    def gain(d,i):return max(0,(2*y[i]-1)*(50*d[i]-14660))
    S=set(sorted(range(len(y)),key=lambda i:-467*gain(D[0],i)-9533*gain(D[1],i))[:17228])
    state=[v if i in S else -1 for i,v in enumerate(y)]
    M=[margin(d,state,285,1,100)//2 for d in D]
    full=[[margin(d,y,r,1,100)//2 for d in D] for r in (285,286)]
    assert min(M)>0 and min(full[0])>0 and min(full[1])<=0
    return dict(selected=M,full_285_286=full)
if __name__=='__main__':
    data=dict(toy=check(),rsna=rsna())
    out=Path('results/E074')
    out.mkdir()
    (out/'summary.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
