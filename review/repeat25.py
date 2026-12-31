# RUN 509c Supersede incorrect diagnostic in 509b. Nested cap r applies to reviewed rows only.
# RUN 509b Import independent checker and repeat locked design.
from joint12 import scan
from independent import bounds
# RUN 509 Test frozen B+ under observed repeat annotation with time proxies.
from confirm18 import *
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
            for K in [Tail,Strong]:
                policy=K(d,o,c[sl],e,r)
                s=policy.run(y,b,'B')
                l,h=bounds(d,y,s,e,r)
                val=int(((l>0)|(h<=0)).sum())
                assert val==policy.val(y,s) and ((s==o)|(s==o+1)).all() and (s-o)@c[sl]<=b
                wrong=truth!=y
                ok=sum(wrong&(s>0))<=e and sum(wrong&(s==2))<=r
                row.extend([val,sum(s==2),sum((s==2)&(x[:,21]!=y)),int(ok)])
            assert row[-4]>=row[-8]
            rows.append(row)
z=pd.DataFrame(rows,columns='panel e r m budget pf pr pd pc bp br bd bc'.split())
z.to_csv('results/E'+sys.argv[1]+'/repeat.csv',index=False)
print(z.groupby('m').apply(lambda g:((g.br>0).sum(),(g.bd>0).sum(),((g.bd==0)&(g.bc==1)).sum())))
print('PASS cases',len(z),'W/T/L',sum(z.bp>z.pf),sum(z.bp==z.pf),0,'reviews',sum(z.br>0),'halt',sum(z.bd>0),'compatible',sum(z.bc),'both',sum((z.bc==1)&(z.bd==0)))
