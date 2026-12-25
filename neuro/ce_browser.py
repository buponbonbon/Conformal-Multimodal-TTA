from deadline import *
from playwright.sync_api import sync_playwright
src=Path('neuro/policy.py').read_text()
out=Path('results/E142')
old=list(csv.DictReader(open('results/E141/frontier.csv')))
n=0
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page()
 page.set_content(Path('neuro/StopAudit.html').read_text())
 for seed in range(13701,13704):
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        hidden=[int(np.where(Z[0]!=Z[1<<i])[0][0]) for i in range(N)]
        fees=np.random.default_rng(seed).choice([1,2,4],size=100)[hidden].tolist()
        for i in [1,2]:
            if min(scores[0].max(),scores[i].max())<.5:continue
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                if T.all() or not T.any():continue
                if n==0:
                    ids=hidden+[x for x in range(100) if x not in hidden]
                    rows='\n'.join(f'{scores[0,h]} {scores[i,h]} '+('?' if h in hidden else str(Z[0,h])) for h in ids)
                    page.fill('#table',rows)
                    page.fill('#cap',str(r))
                    page.click('#run')
                    assert 'ngân sách' in page.locator('#plan').inner_text()
                for tag,c in [('C',[1]*N),('E',fees),('stress',[4,4,2,2,1,1,1,1])]:
                    results=page.evaluate('([T,c])=>Array.from({length:1+c.reduce((a,b)=>a+b)},(_,b)=>deadline(T,c,b))',[T.astype(int).tolist(),c])
                    for b,x in enumerate(results):
                        o=old[n];n+=1
                        assert [str(v) for v in (seed,name,i,r,tag,b,x['v'],x['best'])]==list(o.values())
                        if x['next']>=0:assert c[x['next']]<=b
 browser.close()
assert n==len(old)==2345
(out/'check.txt').write_text('2345 matched score pairs, recommended actions affordable, UI rendered.\n')
