# RUN 585 Locked response transfer at two block sizes, same images and score construction.
from field32 import *
p=Path('/tmp/ch.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4b0283f9b2ae72a616eeb4a2a38474cc2a238eb041bfb8df5ead3a8a47f35aa3'
key='cifar10_test_test_idx'
df=pd.read_csv(p).query('is_attn_check==0 and reaction_time>0').sort_values([key,'annotator_id','trial_index']).drop_duplicates([key,'annotator_id'])
df=df[df.groupby(key)[key].transform('size')>=50].groupby(key).head(50)
ids=np.random.default_rng(585).permutation(len(df)//50)
ids=ids[:len(ids)//192*192]
def get(a):return df[a].to_numpy().reshape(-1,50)[ids][:,[0,1,2,3,48,49]]
v=get('chosen_label');v=((v>=2)&(v<=7)).astype(int);t=get('reaction_time')
print('images',len(ids))
ok=True
for n in [12,64]:
 masks=np.zeros((1+n+n*(n-1)//2+n*(n-1)*(n-2)//6,n),np.int8)
 j=1
 for r in (1,2,3):
    for a in combinations(range(n),r):masks[j,list(a)]=1;j+=1
 weights=masks.sum(1);rows=[]
 for i in range(0,len(ids),n):
    x=v[i:i+n];r=t[i:i+n]
    s=np.array([m[:,list(h)].sum(1) for w in [1,2] for h in combinations(range(4),w) for m in [x,-r]])
    u=2*rankdata(s,axis=1);z=masks^x[:,4];p=z.sum(1)
    f=50*(z@(u[::2]-u[1::2]).T)>p[:,None]*(n-p[:,None])
    stable=(f[weights<3]==f[0]).all(0)
    E=masks[(f[:,stable]!=f[0,stable]).any(1)]
    A=np.arange(n)<3;F=A.copy()
    while True:
        b=F|E[E@F==2].any(0)
        if (b==F).all():break
        F=b
    diff=x[:,4]!=x[:,5]
    B=A|E[(E@A==2)&(E[:,:3]==diff[:3]).all(1)].any(0)
    assert (B<=F).all()
    both=all(sum(diff[m])<=2 and sum(diff[~m])<=1 for m in [F,B])
    rows.append([stable.sum(),F@r[:,5],B@r[:,5],both])
 a=np.array(rows);red=1-a[:,2].sum()/a[:,1].sum()
 print(n,len(a),sum(a[:,0]==0),a.sum(0),red)
 ok &= red>.1
print('PASS' if ok else 'HOLD','uniform transfer')
