from oracle import *
from playwright.sync_api import sync_playwright
rng=np.random.default_rng(12701)
S=np.array(list(itertools.product([-1,0,1],repeat=6)))
Z=np.array(list(itertools.product([0,1],repeat=6)))
comp=((S[:,None]<0)|(S[:,None]==Z)).all(2)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page()
 page.goto(Path('neuro/StopAudit.html').resolve().as_uri())
 assert page.locator('#status').inner_text().startswith('STOP')
 page.fill('#table','1 0 2')
 page.click('#run')
 assert 'không hợp lệ' in page.locator('#status').inner_text()
 for _ in range(40):
    B,A=rng.integers(0,5,(2,6))/4
    B[0]=A[1]=1
    for r in [0,1]:
        a,f=brute(B,A,Z,r)
        target=sum((1<<j)*(comp&t).any(1) for j,t in enumerate([a,f,a&f]))+8*(~comp|(a&f)).all(1)
        got=page.evaluate('([B,A,S,r])=>S.map(s=>solve(s.map((v,i)=>[B[i],A[i],v]),r).bits)',[B.tolist(),A.tolist(),S.tolist(),r])
        assert np.array_equal(target,got)
 browser.close()
Path('results/E127/check.txt').write_text('Chromium 58320 states matched. Demo STOP and invalid input passed.\n')
