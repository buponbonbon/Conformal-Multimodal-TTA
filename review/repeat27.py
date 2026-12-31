# RUN 517c Replicate interruptible deadline comparison on votes 23 and 24.
from joint12 import scan
from independent import bounds
from confirm18 import *
class Trace(Strong):
    def run(self,archive,b,arm):
        s=self.o.copy();y=np.where(s,archive,-1)
        self.order=[]
        while b>0:
            avail=np.flatnonzero((s==0)&(self.c<=b))
            if not len(avail):
                z=self.tail(y,s.copy(),b,'adaptive' if arm=='adaptive' else 'first')
                if arm in ('A','B'):
                    alt,val=self.bundle(y,s,b)
                    if val>self.val(y,z):return alt
                return z
            if arm=='B' and (len(avail)<3 or np.partition(self.c[avail],2)[:3].sum()>b):
                alt,val=self.bundle(y,s,b)
                if val>self.val(y,s) and val>=self.oracle_pf(y,s,b):return alt
            i=self.pick(y,s,b,'adaptive' if arm in ('A','adaptive') else 'first')
            if i<0:break
            if arm=='A' and s[i]:
                alt,val=self.bundle(y,s,b)
                if val>self.val(y,s):return alt
            if not s[i]:self.order.append(i)
            s[i]+=1;y[i]=archive[i];b-=self.c[i]
        return s
p=Path('/tmp/ch.zip')
if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/jcpeterson/cifar-10h/master/data/cifar10h-raw.zip',p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4b0283f9b2ae72a616eeb4a2a38474cc2a238eb041bfb8df5ead3a8a47f35aa3'
key='cifar10_test_test_idx'
df=pd.read_csv(p).query('is_attn_check==0 and reaction_time>0').sort_values([key,'annotator_id','trial_index']).drop_duplicates([key,'annotator_id'])
df=df[df.groupby(key)[key].transform('size')>=24].groupby(key).head(24)
rng=np.random.default_rng(509)
ids=rng.permutation(len(df)//24)
def get(k):return df[k].to_numpy().reshape(-1,24)[ids]
a=get('chosen_label')
v=((a>=2)&(a<=7)).astype(int)
t=get('true_label')[:,0]
c=np.ceil(np.median(get('reaction_time')[:,:20],axis=1)/250).astype(int)
print(len(ids),sum(v[:,22]!=v[:,23]),np.median(c))
times=get('reaction_time')
rows=[]
for j in range(len(ids)//256):
    sl=slice(j*256,j*256+256)
    x=v[sl];y=x[:,22];truth=((t[sl]>=2)&(t[sl]<=7)).astype(int)
    S=np.array([x[:,i:i+5].mean(1) if k==0 else x[:,i+5:i+8].mean(1) for i in range(10) for k in range(2)])
    d=contrasts(S,[(i,i+1) for i in range(0,20,2)])
    o=np.zeros(256,int);o[rng.permutation(256)[:179]]=1
    for e,r in [(1,0),(3,1),(5,0)]:
        for m in [16,32,48,64]:
            b=int(np.ceil(np.median(c[sl])))*m
            row=[j,e,r,m,b]
            for quote in [b,b//2]:
                a=Trace(d,o,c[sl],e,r)
                s=a.run(y,quote,'B')
                assert (s-o)@a.c<=quote
                order=a.order+list(np.flatnonzero(s==2))
                assert sorted(order)==list(np.flatnonzero(s!=o))
                delays=[int(times[sl][i,22+o[i]]) for i in order]
                elapsed=0;u=o.copy()
                for i,tick in zip(order,delays):
                    used=min(tick,250*b-elapsed)
                    elapsed+=used
                    if used<tick:break
                    u[i]+=1
                assert elapsed==min(sum(delays),250*b)
                def check(z):
                    ans=np.where(z==2,x[:,23],y)
                    l,h=bounds(d,ans,z,e,r)
                    val=a.val(ans,z)
                    assert val==int(((l>0)|(h<=0)).sum())
                    return val
                row.extend([check(s),check(u),sum(delays),elapsed,sum(s!=u)])
            rows.append(row)
z=pd.DataFrame(rows,columns='panel e r m budget full capped ms used lost half halfcap halfms halfused halflost'.split())
z.to_csv('results/E'+sys.argv[1]+'/deadline.csv',index=False)
for k in ['full','capped','half','halfcap']:
    v=z.capped-z[k]
    print(k,int(z[k].sum()),sum(v>0),sum(v==0),sum(v<0))
print('PASS deadlines',len(z)*2,'truncated',sum(z.lost>0),sum(z.halflost>0),'loss',sum(z.full-z.capped))
for g in [pd.read_csv('results/E517/deadline.csv'),z]:
    t=(g.halfcap-g.capped).groupby(g.panel).sum()
    print('panels',len(t),sum(t>0),sum(t==0),sum(t<0),sum(t))
