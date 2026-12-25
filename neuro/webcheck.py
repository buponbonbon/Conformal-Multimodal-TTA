from oracle import *
from playwright.sync_api import sync_playwright
from functools import lru_cache
from itertools import permutations
rng=np.random.default_rng(13301)
Z=np.array([[(i>>j)&1 for j in range(6)] for i in range(64)])
def independent(t):
    @lru_cache(None)
    def cost(I):
        if len({t[i] for i in I})==1:return 0,0
        c=[]
        for j in range(6):
            a=tuple(i for i in I if i>>j&1)
            if len(a) in [0,len(I)]:continue
            b=tuple(i for i in I if not i>>j&1)
            x,y=cost(a),cost(b)
            c.append((len(I)+x[0]+y[0],1+max(x[1],y[1])))
        return min(v[0] for v in c),min(v[1] for v in c)
    if len(set(t))==1:return 0,0,0
    @lru_cache(None)
    def mass(m):
        h={}
        for i,v in enumerate(t):h.setdefault(i&m,set()).add(v)
        return sum(len(v)>1 for v in h.values())*(64//len(h))
    def fixed(seq):
        m=0;c=0
        for i in seq:c+=mass(m);m|=1<<i
        return c
    e,w=cost(tuple(range(64)))
    return e/64,w,min(map(fixed,permutations(range(6))))/64
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page()
 page.set_content(Path('neuro/StopAudit.html').read_text())
 assert page.locator('#status').inner_text().startswith('STOP')
 page.select_option('#mode','many')
 assert 'đồng thời' in page.locator('#reason').inner_text()
 page.fill('#table','1 0 2')
 page.click('#run')
 assert 'không hợp lệ' in page.locator('#status').inner_text()
 active=0
 for _ in range(20):
    X=rng.integers(0,5,(4,6))/4
    X[:,0]=1
    for r in range(7):
        pairs={(i,j):brute(X[i],X[j],Z,r) for i in range(4) for j in range(4) if i!=j}
        for multi in [False,True]:
            rows=np.column_stack((X[:4 if multi else 2].T,[-1]*6)).tolist()
            a=page.evaluate('([rows,r,m])=>late(rows,r,m)',[rows,r,multi])
            if multi:
                T=sum((i+1)*np.logical_and.reduce([pairs[i,j][0] for j in range(4) if i!=j]) for i in range(4))
                assert a['pair']==[i+1 for i in range(4) if all(pairs[i,j][0].any() for j in range(4) if i!=j)]
            else:T=np.logical_and(*pairs[0,1]).astype(int)
            assert a['T']==T.tolist()
            active+=int(len(set(a['T']))>1)
            P=a['P']
            assert (P['expected'],P['worst'],P['fixed'])==independent(a['T'])
 b.close()
print(active)
Path('results/E135/browser.txt').write_text(f'280 tables, {active} nonconstant. 17920 outcomes and all three cost values matched. Demo and invalid input passed.\n')
