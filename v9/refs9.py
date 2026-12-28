# RUN 395 Cross-check vote entropy publication identity and verify zero-sensitive intervals with integer sums before division.
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd,numpy as np,sys,urllib.request as u,json,subprocess,hashlib
out=Path('results/E'+sys.argv[1])
def read(url):
    try:
        b=u.urlopen(url,timeout=14).read()
        if b.startswith(b'%PDF'):
            s=subprocess.check_output(['pdftotext','-','-'],input=b).decode(errors='replace').split('\f')
            return url,hashlib.sha256(b).hexdigest(),' '.join(s[0].split())[:150],[i+1 for i,t in enumerate(s) if 'vote entropy' in ' '.join(t.lower().split())]
        data=json.loads(b)['message']
        return url,[(x['DOI'],x['title'],[a.get('family') for a in x.get('author',[])]) for x in data.get('items',[data])][:3]
    except Exception as e:return url,str(e)
urls=['https://api.crossref.org/works/10.1613/jair.612','https://api.crossref.org/works?rows=3&query.title=Committee-Based%20Sample%20Selection%20for%20Probabilistic%20Classifiers','https://api.crossref.org/works/10.1145/130385.130417','https://arxiv.org/pdf/cs/9910001','https://arxiv.org/pdf/cs/9907001','https://arxiv.org/pdf/1105.5462','https://arxiv.org/pdf/cs/9907021']
with ThreadPoolExecutor(8) as pool:
    jobs=[pool.submit(read,url) for url in urls]
    g=pd.read_csv('results/E391b/blind.csv')
    assert len(g)==9072 and (g.fee<=g.budget).all()
    a=g.groupby(['e','r','source','arm']).value.sum().unstack()
    s=pd.read_csv('results/E391b/paired.csv')
    for i,row in s.iterrows():
        block=a.loc[row.e,row.r]
        d=(block.adaptive-block[row.arm]).to_numpy()
        boot=d[np.random.default_rng(391).integers(12,size=(20000,12))].sum(1)/36
        lo,hi=np.quantile(boot,[.025/24,1-.025/24])
        assert np.allclose([lo,hi,d.sum()/36],[row.low,row.high,row.delta])
        s.loc[i,['low','high','delta','W','T','L']]=[lo,hi,d.sum()/36,sum(d>0),sum(d==0),sum(d<0)]
    s.to_csv(out/'paired.csv',index=False)
    (out/'refs.json').write_text(json.dumps([j.result() for j in jobs],indent=2))
    print('Integer verification',sum((s.e>s.r)&(s.low>0)),'of 24 positive. HOLD overall.')
