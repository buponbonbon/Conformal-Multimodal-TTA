# RUN 512c Mirror reference tie handling when no live comparison remains, verify every simulated terminal mask.
# RUN 512b Isolate recursive reference from Guard dispatch. Supersede E512.
# RUN 512 Frozen review plans under shared repeat answers and realized task durations.
from joint12 import scan
from independent import bounds
from confirm18 import *
from itertools import combinations

def gap(A,B,k,fa,fb):
    def subsets(x,t):
        for n in range(t+1):yield from map(frozenset,combinations(sorted(x),n))
    return min(min(fa(w|u) for u in subsets(A-B,k-len(w)))-
               max(fb(w|u) for u in subsets(B-A,k-len(w)))
               for w in subsets(A&B,k))

class Guard(Strong):
    tested=blocked=leaves=0
    def oracle_pf(self,y,s,b):
        alt,v=self.bundle(y,s,b)
        if v<Strong(self.d,self.o,self.c,self.e,self.r).oracle_pf(y,s,b):return 1000
        self.tested+=1
        def terminal(x,z,fee):
            i=self.pick(x,z,fee,'first')
            if i<0:yield x,z
            elif z[i] and ((z==0)&(self.c<=fee)).any():
                q=z.copy();q[i]=2
                yield from terminal(x,q,fee-self.c[i])
            elif z[i]:
                h=self.tail(x,z.copy(),fee)
                g,u=self.bundle(x,z,fee)
                yield x,g if u>self.val(x,h) else h
            else:
                q=z.copy();q[i]=1
                for t in [0,1]:
                    a=x.copy();a[i]=t
                    yield from terminal(a,q,fee-self.c[i])
        def scorer(x,z):
            def f(ids):
                a=x.copy();a[list(ids)]=1-a[list(ids)]
                return self.val(a,z)
            return f
        for x,z in terminal(y,s,b):
            self.leaves+=1
            ref=Tail(self.d,self.o,self.c,self.e,self.r)
            assert np.array_equal(ref.run(x.clip(0),b+int((s-self.o)@self.c),"B"),z)
            if gap(set(np.flatnonzero(alt==2)),set(np.flatnonzero(z==2)),1,scorer(y,alt),scorer(x,z))<0:
                self.blocked+=1
                return 1000
        return v
p=Path('/tmp/ch.zip')
if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/jcpeterson/cifar-10h/master/data/cifar10h-raw.zip',p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4b0283f9b2ae72a616eeb4a2a38474cc2a238eb041bfb8df5ead3a8a47f35aa3'
key='cifar10_test_test_idx'
df=pd.read_csv(p).query('is_attn_check==0 and reaction_time>0').sort_values([key,'annotator_id','trial_index']).drop_duplicates([key,'annotator_id'])
df=df[df.groupby(key)[key].transform('size')>=22].groupby(key).head(22)
rng=np.random.default_rng(509)
ids=rng.permutation(len(df)//22)
def get(k):return df[k].to_numpy().reshape(-1,22)[ids]
a=get('chosen_label')
v=((a>=2)&(a<=7)).astype(int)
t=get('true_label')[:,0]
c=np.ceil(np.median(get('reaction_time')[:,:20],axis=1)/250).astype(int)
print(len(ids),sum(v[:,20]!=v[:,21]),np.median(c))
times=get('reaction_time')
rows=[]
for j in range(len(ids)//256):
    sl=slice(j*256,j*256+256)
    x=v[sl];y=x[:,20];truth=((t[sl]>=2)&(t[sl]<=7)).astype(int)
    S=np.array([x[:,i:i+5].mean(1) if k==0 else x[:,i+5:i+8].mean(1) for i in range(10) for k in range(2)])
    d=contrasts(S,[(i,i+1) for i in range(0,20,2)])
    o=np.zeros(256,int);o[rng.permutation(256)[:179]]=1
    for e,r in [(1,0),(3,1),(5,0)]:
        for m in [16,32,48,64]:
            b=int(np.ceil(np.median(c[sl])))*m
            row=[j,e,r,m,b]
            for K in [Tail,Strong,Guard]:
                a=K(d,o,c[sl],e,r)
                s=a.run(y,b,'B')
                assert (s-o)@a.c<=b and ((s==o)|(s==o+1)).all()
                x2=np.where(s==2,x[:,21],y)
                l,h=bounds(d,x2,s,e,r)
                val=int(((l>0)|(h<=0)).sum())
                assert val==a.val(x2,s)
                ms=times[sl][(s==1)&(o==0),20].sum()+times[sl][s==2,21].sum()
                row.extend([a.val(y,s),val,sum(x2!=y),int(ms)])
            rows.append(row+[a.tested,a.blocked,a.leaves])
z=pd.DataFrame(rows,columns='panel e r m budget pf p pc pt bp b bc bt gp g gc gt tested blocked leaves'.split())
assert ((z.blocked>0)|(z.g==z.b)).all()
old=pd.read_csv('results/E509c/repeat.csv')
assert z[old.columns[:6]].equals(old.iloc[:,:6]) and z.bp.equals(old.bp)
z.to_csv('results/E'+sys.argv[1]+'/guard.csv',index=False)
print(z[['tested','blocked','leaves']].sum().to_dict())
for k in 'pbg':
    v=z[k]-z.p
    print(k,sum(v>0),sum(v==0),sum(v<0),sum(v),sum(z[k+'c']>0),sum(z[k+'c']>1),sum(z[k+'t']>250*z.budget),np.median(z[k+'t']/(250*z.budget)))
ok=(z.gc<=1)&(z.pc<=1)
assert (z.g[ok]>=z.p[ok]).all()
print('PASS eligible',sum(ok),'wins',sum(ok&(z.g>z.p)),'gain',sum((z.g-z.p)[ok]),'unsafe ordinary switches',sum(z.bc.le(1)&z.pc.le(1)&z.b.lt(z.p)))
