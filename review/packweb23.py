# RUN 501c Keep incumbent minimum when the second purchase branch exceeds it.
# RUN 501b Resolve name collision with E495 driver, unchanged web checks.
# RUN 501 Portable local web build, differential RQ6 display and service regression.
from pathlib import Path
import tempfile,sys,shutil,subprocess,json,zipfile,numpy as np,pandas as pd
sys.path.insert(0,"review/web23")
from patch import patch
out=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as folder:
    d=Path(folder)/'v9';d.mkdir()
    for name in 'api.py store9.py planner.py index.html style.css ui.js check.js example.json testapp.py history.py differential.py'.split():
        shutil.copy(Path('v9')/name,d/name)
    shutil.copy('review/web23/cover.js',d)
    patch(d)
    p=d/'testapp.py'
    p.write_text(p.read_text().replace("page.screenshot(path='/tmp/v9desk.png'","expect(page.locator('#match')).to_contain_text('Khớp hoặc vượt')\n        page.screenshot(path='/tmp/v9desk.png'"))
    for seed in [496,498]:
        rng=np.random.default_rng(seed);packets=[]
        for i in range(48):
            scores=rng.integers(4,size=(4,2,7));obs=rng.integers(2,size=3);c=rng.integers(1,4,size=7)
            for e,r in [(1,0),(2,1)]:
                packets.append(dict(labels=obs.tolist()+[0]*4,known=[1]*3+[0]*4,cost=c.tolist(),pairs=scores.tolist(),errors=e,reviewErrors=r))
        js="""const solve=require('./check.js'),cover=require('./cover.js'),data=JSON.parse(require('fs').readFileSync(0,'utf8')),out=[];
        for(const p of data){let q={};solve(p,q);for(let b=1;b<=8;b++)out.push([...cover(q,b,0),...cover(q,b,1)])}console.log(JSON.stringify(out))"""
        x=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(packets),text=True,cwd=d))
        assert x==pd.read_csv(f'results/E{seed}/price.csv')[['adaptive','static','relaxed','static_relaxed']].values.tolist()
    for script in ['differential','history']:
        subprocess.run([sys.executable,'v9/'+script+'.py'],check=True,cwd=folder)
    with zipfile.ZipFile(out/'web.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in d.iterdir():
            if p.is_file():z.write(p,'v9/'+p.name)
        z.write('review/web23/README.md','README.md')
print('PASS 6144 RQ6 costs, desktop/mobile and packet regression')
