# RUN 307b Diagnose UCI 545 file layout without altering E307 sample. Report the first five in original order separately if readable.
from external_check import *
src,slug,expected=sources[4]
url=f'https://archive.ics.uci.edu/static/public/{src}/{slug}.zip'
raw=urllib.request.urlopen(url,timeout=30).read()
def files(raw):
    z=zipfile.ZipFile(io.BytesIO(raw))
    for f in z.namelist():
        print(f)
        if f.endswith('.zip'):yield from files(z.read(f))
        else:yield f,z.read(f)
items=list(files(raw))
for path,body in items:
    if path.lower().endswith(('.xls','.xlsx','.arff')) and '__MACOSX' not in path:break
else:raise ValueError('no supported table')
if path.lower().endswith('.arff'):
    from scipy.io import arff
    df=pd.DataFrame(arff.loadarff(io.StringIO(body.decode()))[0])
    df.iloc[:,-1]=df.iloc[:,-1].str.decode('utf-8')
else:df=pd.read_excel(io.BytesIO(body))
print('shape',df.shape,'columns',list(df.columns))
assert len(df)==3810 and df.shape[1]==8
buf=io.BytesIO()
df.to_excel(buf,index=False)
fixed=io.BytesIO()
with zipfile.ZipFile(fixed,'w') as z:z.writestr(expected,buf.getvalue())
result=fit(4,fixed.getvalue())
result['raw']=hashlib.sha256(raw).hexdigest()
Path('results/E307b/rice.json').write_text(json.dumps(result))
with np.load('/tmp/uci545.npz') as r:s,y=r['S'],r['y']
with open('results/E307/results.csv') as f:
    rs=list(csv.DictReader(f))[:8]
diffs=[int(x['pairs_width'])-int(x['high_order_width']) for x in rs]
for m in (10,20):
    a=archive(s,y,m)
    p=solve(a,m if m==10 else 3,8 if m==10 else 3)
    verify(a,p)
    pair=[c for c in p['cuts'] if c[0].bit_count()<=2]
    u=upper(m,1024,pair)
    verify(a,dict(p,degree=2,cuts=pair,hi=u))
    delta=sum(u[b]-p['hi'][b] for b in GRID)
    print('rice',m,delta)
    diffs.append(delta)
gain=np.array(diffs).reshape(-1,2).mean(1)/66
ci=np.percentile(np.random.default_rng(307).choice(gain,(10000,5)).mean(1),[2.5,97.5])
print('Original five gain %.5f CI %.5f to %.5f'%(gain.mean(),*ci))
