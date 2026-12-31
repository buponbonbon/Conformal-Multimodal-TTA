# RUN 481b Resolve Git LFS pointers via GitHub media, same locked roster.
# RUN 481 Frozen PMLB portfolio, identity and anytime controls and paired time.
from stress19 import *
import gzip
class Identity(Strong):
    def oracle_pf(self,y,s,b):
        alt,v=self.bundle(y,s,b)
        def mask(y,s):
            l,h=bounds(self.d,y,s,self.e,self.r)
            return (l>0)|(h<=0)
        def leaves(y,s,b):
            i=self.pick(y,s,b,'first')
            if i<0:return mask(y,s)
            if s[i]:
                z=self.tail(y,s.copy(),b)
                p,w=self.bundle(y,s,b)
                return mask(y,p if w>self.val(y,z) else z)
            u=s.copy();u[i]=1
            both=np.zeros(len(self.d),bool)
            for t in (0,1):
                a=y.copy();a[i]=t
                both|=leaves(a,u,b-self.c[i])
            return both
        return 1000 if (leaves(y,s,b)&~mask(y,alt)).any() else v
def fetch(n):
    try:return n,urllib.request.urlopen(f'https://media.githubusercontent.com/media/EpistasisLab/pmlb/master/datasets/{n}/{n}.tsv.gz',timeout=25).read()
    except Exception as exc:return n,str(exc)
def evaluate(item):
    n,raw=item
    if isinstance(raw,str):return [n,raw,'access',None],[]
    if not raw.startswith(b"\x1f\x8b"):return [n,"pointer","access",None],[]
    sha=hashlib.sha256(raw).hexdigest()
    df=pd.read_csv(io.BytesIO(gzip.decompress(raw)),sep='\t').drop_duplicates()
    target=df.pop('target')
    k=target.mode().iloc[0]
    y=(target==k).astype(int).values
    if len(y)<300 or min(np.bincount(y))<25:return [n,sha,'size',k],[]
    S,z=fit(df,y,2101)
    rows=[]
    for a,b in cases(S,z,2101):
        args=a.d,a.o,a.c,a.e,a.r
        if b==64:
            s=a.o.copy();cash=0
            initial=a.val(z,s)
        last=s.copy()
        while (s==a.o).any():
            i=a.pick(np.where(s,z,-1),s,int(a.c.sum()),'first')
            if cash+a.c[i]>b:break
            s[i]+=1;cash+=a.c[i]
        assert (s>=last).all() and (s-a.o)@a.c==cash<=b
        order=[PF,Strong,Identity] if b in [64,192] else [Identity,Strong,PF]
        r={q:perform(q,args,b,z) for q in order}
        (f,t),(g,u),(h,v)=[r[q] for q in [PF,Strong,Identity]]
        assert not (f&~h).any() and g.sum()>=f.sum()
        rows.append([n,a.e,a.r,b,initial,f.sum(),g.sum(),h.sum(),a.val(z,s),(f&~g).sum(),t,u,v])
    return [n,sha,'ok',k],rows
if __name__=='__main__':
    o=Path('results/E'+sys.argv[1])
    rows=[];meta=[]
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        for m,z in cpu.imap(evaluate,net.map(fetch,Path('review/roster21.txt').read_text().split())):
            meta.append(m);rows+=z;print(m[0],m[2])
            pd.DataFrame(meta,columns=['source','hash','status','class']).to_csv(o/'manifest.csv',index=False)
            x=pd.DataFrame(rows,columns='source e r budget initial pf bp identity anytime lost pf_ms bp_ms id_ms'.split())
            x.to_csv(o/'cells.csv',index=False)
    print('Completed',len(x),'cases on',x.source.nunique(),'tasks')
