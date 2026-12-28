# RUN 318c Retry exact same source order with corrected UCI filenames and EEG data marker.
# RUN 318 First five readable UCI binary tables under GATES, preprocessing and fits E306.
# RUN 319 Paired LP validation on locked E318 scores, bootstrap by source.
from base import *
import external_check as ext
from engine import archive,solve,upper,lower,table
from auditcheck import verify
from refine import refine
import time,io,zipfile,urllib.request,pandas as pd
from scipy.io import arff
from pathlib import Path
sources=[(264,'eeg+eye+state','eeg eye state.arff'),(372,'htru2','htru_2.csv'),(563,'iranian+churn+dataset','customer churn.csv'),(471,'electrical+grid+stability+simulated+data','data_for_uci_named.csv'),(357,'occupancy+detection','datatraining.txt'),(329,'diabetic+retinopathy+debrecen','messidor_features.arff'),(254,'qsar+biodegradation','biodeg.csv')]
def prepare():
    selected=[]
    for src,slug,file in sources:
        try:
            raw=urllib.request.urlopen(f'https://archive.ics.uci.edu/static/public/{src}/{slug}.zip',timeout=18).read()
            body=ext.member(raw,file)
            if src==264:df=pd.read_csv(io.BytesIO(body.lower().split(b'@data')[-1]),header=None)
            elif file.endswith('.arff'):
                df=pd.DataFrame(arff.loadarff(io.StringIO(body.decode()))[0])
            else:
                df=pd.read_csv(io.BytesIO(body),header=None if src in (372,254) else 0,sep=';' if src==254 else ',')
            if src==471:df=df.drop(columns='stab')
            if src==357:df=df.drop(columns='date')
            buf=io.BytesIO()
            ext.sources=[(src,slug,'frame.csv')]
            # E306 reads a header except for its named datasets. Strip it here.
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,'w') as z:z.writestr('frame.csv',df.to_csv(index=False,header=False))
            info=ext.fit(0,buf.getvalue())
            info['raw']=hashlib.sha256(raw).hexdigest()
            selected.append(info)
            print(src,df.shape)
        except Exception as e:print(src,type(e).__name__,str(e)[:80])
        if len(selected)==5:break
    Path('results/E318c/sources.json').write_text(json.dumps(selected,indent=2))
    print('PASS' if len(selected)==5 else 'HOLD',len(selected),'sources')
def evaluate():
    diffs=[]
    for info in json.loads(Path('results/E318c/sources.json').read_text()):
        with np.load('/tmp/uci%d.npz'%info['id']) as f:s,y=f['S'],f['y']
        assert hashlib.sha256(s.tobytes()+y.tobytes()).hexdigest()==info['scores']
        start=time.perf_counter()
        a=archive(s,y,10)
        p=solve(a,10,8)
        verify(a,p)
        grid={b:(p['lo'][b],p['hi'][b]) for b in GRID}
        d=contrasts(s,[(j,j+1) for j in range(0,20,2)])
        rows,extra=refine(d,y,p['rows'],grid)
        l=lower(1024,rows)
        verify(a,dict(p,lo=l))
        for mask,b,w in extra:
            J=[i for i in range(10) if mask>>i&1]
            g,h,_=sandwich(d[J],y,b)
            assert min(w)>0 and sum(sorted(map(int,np.array(w)@g))[:1024-b])>sum(int(x)*int(v) for x,v in zip(w,h))
        u=upper(10,1024,p['cuts']+[c[:2] for c in extra])
        assert all(p['lo'][b]<=l[b]<=u[b]<=p['hi'][b] for b in GRID)
        old=sum(h-t for t,h in grid.values())
        new=sum(u[b]-l[b] for b in GRID)
        print(info['source'],old,new,len(extra),round(time.perf_counter()-start,3))
        diffs.append((old,new))
    x=np.array(diffs)
    ci=np.percentile(np.random.default_rng(4311).choice((x[:,0]-x[:,1])/66,(10000,len(x))).mean(1),[2.5,97.5])
    a,b=x.sum(0)
    print('PASS' if len(x)==5 and ci[0]>0 and b<=.75*a else 'HOLD','width',a,b,'CI',*ci)
if __name__=='__main__':
    if sys.argv[1].startswith('318'):prepare()
    else:evaluate()
