# RUN 340b Include missing results/E312/proofs.json in clean export. Same E340 criteria.
# RUN 340 Fresh git archive of E339. Match all E331 source hashes and paired decisions on redownload, check E328 strict proof, replay E335 with hash-checked cached E244, rerun Chromium.
import subprocess,tempfile,csv,sys,os
from pathlib import Path
from importlib.metadata import version
print('Python',sys.version.split()[0])
for pkg in ['numpy','scipy','scikit-learn','pandas','fastapi','playwright','cryptography','uvicorn','httpx']:
    print(pkg,version(pkg))
for cmd in ['node','chromium']:
    print(subprocess.check_output([cmd,'--version'],text=True).strip())
with tempfile.TemporaryDirectory() as tmp:
    code=Path(tmp)
    pack=code/'src.tar'
    subprocess.run(['git','archive','-o',str(pack),'HEAD','v5','v4','v3','budgetlab','results/E244/fit.txt','results/E245','results/E312/proofs.json','results/E321','results/E322','results/E324','results/E327','results/E328','results/E331','results/E332','results/E334','results/E335'],check=True)
    subprocess.run(['tar','xf',str(pack)],cwd=code,check=True)
    def run(*cmd):
        return subprocess.check_output([sys.executable,*cmd],cwd=code,text=True,env=dict(os.environ,PYTHONPATH='',PYTHONNOUSERSITE='1'))
    print(run('-c',"import sys,json;sys.path.insert(0,'v5');from packet import verify;assert verify(json.load(open('results/E328/strict.json'))['packet']);print('strict accepted')").strip())
    print(run('v5/interactive.py').strip())
    (code/'results/Eclean').mkdir()
    print(run('v5/external.py','clean').strip())
    def decisions(id):
        return [(r['source'],r['sha256'],r['budget'],r['arm'],r['timeout'],r['excluded']) for r in csv.DictReader((code/('results/E'+id+'/paired.csv')).open())]
    assert decisions('331')==decisions('clean') and len(decisions('331'))==960
    print('960 matched')
    assert run('v5/reconstruct.py')==(code/'results/E335/log.txt').read_text()
    print('PASS fresh git snapshot, external redownload and 960 decisions, cached E244 grid replay, Chromium')
