"""Recheck dual weights with integer arithmetic, no LP, SciPy or rankdata."""
import numpy as np,json,csv,sys
from pathlib import Path
def mid(a):
    order=np.sort(a)
    return np.searchsorted(order,a)+np.searchsorted(order,a,side='right')
def verify(S,y,c):
    n=len(y);p=int(sum(y));W=c['scale'];w=c['weights']
    assert len(w)==S.shape[0]*(S.shape[1]-1) and type(W)==int and W>0
    assert all(type(v)==int and v>=0 for v in w)
    cols=[0]*n;total=0
    for i,v in enumerate(w):
        if not v:continue
        t,j=divmod(i,S.shape[1]-1)
        d=(mid(S[t,j+1])-mid(S[t,0])).tolist()
        positive=50*sum(z for z,label in zip(d,y) if label)>p*(n-p)
        if positive:
            l=sum(z<0 for z,label in zip(d,y) if label)
            h=p+sum(z<0 for z,label in zip(d,y) if not label)
            total+=v*(1+l*h)
        else:total-=v*p*p
        for k,z in enumerate(d):
            coef=50*z+l+h-n if positive else n-2*p-50*z
            a=int(z<0 if positive else coef<0)
            total-=v*coef*a
            cols[k]+=v*coef*(int(y[k])-a)
    upper=sum(max(0,a-W) for a in cols)
    assert c['lower']==max(0,-((upper-total)//W))
    return c['lower']
if __name__=='__main__':
 out=Path('results/E201')
 if '--generate' in sys.argv:
    from tight import cover
    for f in Path('/tmp/trajectories194').glob('*.npz'):
        a=np.load(f);c={}
        cover(a['S'],a['z'],c)
        (out/(f.stem+'.json')).write_text(json.dumps(c)+'\n')
 bounds={r['source']:int(r['all']) for r in csv.DictReader(open('results/E200/bounds.csv'))}
 assert len(bounds)==7
 for name,expected in bounds.items():
    a=np.load('/tmp/trajectories194/'+name+'.npz')
    assert verify(a['S'],a['z'],json.load(open(out/(name+'.json'))))==expected
    costs=[int(r['cumulative']) for r in csv.DictReader(open('results/E197/replay.csv')) if r['source']==name and r['n']=='2048' and r['models']=='20' and r['version']=='10']
    assert len(costs)==4 and min(costs)>=expected
 print('Verified seven bounds summing to',sum(bounds.values()))
