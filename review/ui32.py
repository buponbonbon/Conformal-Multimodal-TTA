# RUN 586b Render local HTML content in memory because the managed browser disables file URLs.
# RUN 586 Chromium offline planning logic vs full independent recursion.
from free32 import oracle,random
from playwright.sync_api import sync_playwright
from pathlib import Path
rng=random.Random(586)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page();p.set_content(Path('review/decision32.html').read_text())
 assert 'Impossible' in p.inner_text('#answer') and '3 units' in p.inner_text('#answer')
 for _ in range(300):
    n=rng.randint(2,7);k=rng.randint(1,n);A=rng.randrange(1,2**n);E=[d for d in range(1,2**n) if d.bit_count()<=k+1 and rng.random()<.13]
    c=[rng.randint(1,9) for i in range(n)]
    ids=lambda s:[i+1 for i in range(n) if s>>i&1]
    got=p.evaluate('a=>plan(a)',dict(mandatory=ids(A),reversals=list(map(ids,E)),fees=c,k=k))
    assert [got[t] for t in ['fixed','adaptive']]==[None if x==float('inf') else x for x in oracle(n,k,A,E,c)]
 for s in ['{}','null','{"fees":[1],"mandatory":[1],"k":1,"reversals":[[2]]}']:
    p.fill('#src',s);p.click('#run');assert 'Invalid' in p.inner_text('#answer')
 b.close()
print('PASS rescue, 300 exhaustive oracle comparisons and three malformed inputs')
