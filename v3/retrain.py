# RUN 308b Clean git archive with isolated scratch folder, redownload and refit all six UCI matrices including Rice. Same seeds, hash and selection gates.
from pathlib import Path
import os,sys,tempfile,subprocess,json
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    proc=subprocess.Popen(['git','archive','HEAD','v3','budgetlab'],stdout=subprocess.PIPE)
    subprocess.run(['tar','-xf','-','-C',folder],stdin=proc.stdout,check=True)
    assert proc.wait()==0
    for id in ('306','307','307b'):
        (root/'results'/('E'+id)).mkdir(parents=True)
    for file in ('external_check.py','rice.py'):
        f=root/'v3'/file
        text=f.read_text().replace('/tmp/uci',str(root)+'/uci')
        f.write_text(text)
    for file,k in [('external_check.py','306'),('external_check.py','307'),('rice.py','307b')]:
        output=subprocess.check_output([sys.executable,'v3/'+file,k],cwd=folder,text=True,env=dict(os.environ,PYTHONPATH='',PYTHONHASHSEED='0'))
        print(k,output.strip().splitlines()[-1])
        assert output.strip().splitlines()[-1]==Path('results/E'+k+'/log.txt').read_text().strip().splitlines()[-1]
    for file in ('E306/sources.json','E307/results.csv','E307b/rice.json'):
        path=Path('results')/file
        assert (root/path).read_bytes()==path.read_bytes()
    print('PASS 6 raw archives and score hashes, E307 table and both five-source intervals reproduced')
