"""Independent integer replay. Run without -O from repository root."""
from pathlib import Path
from scipy.stats import rankdata
from itertools import product
import numpy as np, hashlib, csv, json
if not __debug__: raise RuntimeError
W=10**10
def replay(d,proof):
    n=d.shape[1]
    assert d.shape==(5,n) and n<=2048 and abs(d).max()<2*n and len(proof)==33
    base=abs(d).sum(axis=1)//2
    one=max(0,max(int(np.searchsorted(np.cumsum(sorted(abs(row),reverse=True)),b))+1 if b>0 else 0 for row,b in zip(d,base-n*n//200)))
    bounds=[]
    for signs,w in zip([(0,)*5]+list(product((-1,1),repeat=5)),proof):
        assert len(w)==5 and all(type(t)==int and 0<=t<=2*W for t in w)
        total=w@abs(d)
        best=(total+abs((np.array(signs)*w)@d))//2 if signs[0] else total
        value=sum(t*(int(b)+(1 if s==1 else -(n*n//200))) for t,b,s in zip(w,base,signs))
        bounds.append(-((sum(max(int(x)-W,0) for x in best)-value)//W))
    shared=max(one,bounds[0])
    return [one,shared,max(shared,min(bounds[1:]))]
if __name__=="__main__":
    groups={}
    for run,count in [(204,56),(205,4),(208,6),(209,50)]:
        path=Path('results/E'+str(run))
        rows=list(csv.DictReader((path/'screen.csv').open()))
        assert len(rows)==count
        for row,line in zip(rows,(path/'proof.jsonl').read_text().splitlines(),strict=True):
            item=json.loads(line)
            name,n,mode=row['source'],int(row['n']),row['pairs']
            assert (item['name'],item['n'])==(name,n)
            S=np.load('/tmp/'+('trajectories194' if run==204 else 'transfer205')+'/'+name+'.npz')['S']
            if run==204:S=S[-1,:,:n]
            k=int(row.get('block',0))
            pairs=[(i+1,0) if mode=='star' else (2*i,2*i+1) for i in range(5)]
            if run==209:pairs=[(2*i+1,2*k if mode=='star' else (2*k+2*i)%10) for i in range(5)]
            assert item['pairs']==list(map(list,pairs))
            d=np.array([2*(rankdata(S[i])-rankdata(S[j])) for i,j in pairs],dtype=np.int64)
            assert hashlib.sha256(d.tobytes()).hexdigest()==item['hash']
            a,b,c=replay(d,item['proof'])
            assert [a,b,c]==item['result']==[int(row[x]) for x in ['single','shared','proposed']]
            key=('pilot' if run==204 else 'balanced' if run==209 else 'transfer',n,mode)
            groups.setdefault(key,{}).setdefault(name,[]).append(((c-b)*100/n,int(b<=2*n//5<c),float(row['seconds'])))
        print(run,count,'verified')
    for key,data in groups.items():
        assert all(len(v)==(5 if key[0]=='balanced' else 1) for v in data.values())
        g=np.array([np.mean(v,axis=0)[0] for v in data.values()])
        ci=np.percentile(np.random.default_rng(20201).choice(g,(10000,len(g))).mean(1),[2.5,97.5])
        cells=np.vstack(list(data.values()))
        print(*key,round(g.mean(),3),ci.round(3),sum(g>0),int(cells[:,1].sum()),cells[:,2].max(),g.round(2))
