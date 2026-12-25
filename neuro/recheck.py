from policy import *
from playwright.sync_api import sync_playwright
import json,urllib.request as u, urllib.parse as url,concurrent.futures as cf
def lookup(q):
 try:
    path='https://api.crossref.org/works?'+url.urlencode({'query.bibliographic':q,'rows':10,'select':'DOI,title'})
    return [(x['DOI'],x.get('title')) for x in json.load(u.urlopen(path,timeout=18))['message']['items']]
 except Exception as e:return str(e)
pool=cf.ThreadPoolExecutor(2)
qs=['adaptive evaluation classifiers ROC AUC','active model selection test labels best classifier identification','stochastic score classification adaptive decision tree']
fs=[pool.submit(lookup,q) for q in qs]
total=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page()
 page.set_content(Path('neuro/StopAudit.html').read_text())
 for multi in [False,True]:
    old=iter(csv.DictReader(open('results/E132/cells.csv' if multi else 'results/E131/cells.csv')))
    for name,scores,Z,y,orders in tables(multi):
        # Restore bit index order for exact policy ties after permuting table rows.
        hidden=[int(np.where(Z[0]!=Z[1<<i])[0][0]) for i in range(N)]
        ids=hidden+[j for j in range(100) if j not in hidden]
        for k in ([2,5,10,20] if multi else [1,2]):
            X=scores[:k] if multi else scores[[0,k]]
            a=np.column_stack([X.T,Z[0]])[ids]
            a[:8,-1]=-1
            for r in caps:
                v=next(old)
                assert name==v['name'] and r==int(v['cap'])
                ans=page.evaluate('([rows,r,m])=>late(rows,r,m)',[a.tolist(),r,multi])
                t=np.array(ans['T']);P=ans['P']
                assert [float(v[h]) for h in header]==evaluate(t,y,orders)
                assert [P['expected'],P['fixed'],P['worst']]==[float(v[h]) for h in header[:3]]
                if multi:
                    assert len(ans['pair'])==int(v['pair_possible'])
                    assert len(set(t)-{0})==int(v['common_possible'])
                    for i in range(k):
                        win=np.ones(M,bool)
                        for j in range(k):
                            if i==j:continue
                            win&=truth(X[i],X[j],Z,[r],True)[0]
                            if not win.any():break
                        assert np.array_equal(t==i+1,win)
                else:assert np.array_equal(t,truth(*X,Z,[r])[0])
                total+=1
        print(name,total,flush=True)
 b.close()
(out/'check.txt').write_text(f'{total} cells, {total*M} completions agree.\n')
(out/'prior.json').write_text(json.dumps({q:f.result() for q,f in zip(qs,fs)},indent=2)+'\n')
