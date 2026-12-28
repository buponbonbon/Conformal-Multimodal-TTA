# RUN 364 Offline clean-source verification of v6 proof layers over E334. Check full E346 residual sets and E356 replay including B intervals. Use E244 hash-checked cache.
from pathlib import Path
import subprocess,tempfile,os,sys
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    print('source',commit)
    paths=['v6','v5','v4','v3','budgetlab','results/E244/fit.txt','results/E245']+['results/E'+str(i) for i in [314,'316b',321,324,327,332,334,342,343,344,346,347,348,353,355,356]]
    subprocess.run(['git','archive','-o',str(t/'src.tar'),commit,*paths],check=True)
    subprocess.run(['tar','xf',str(t/'src.tar')],cwd=t,check=True)
    fresh=t/'results/Eclean'
    fresh.mkdir()
    for script,id,artifact in [('rebuild',346,'live.jsonl'),('cross',356,'conflicts.csv')]:
        out=subprocess.check_output([sys.executable,'v6/'+script+'.py','clean'],cwd=t,text=True,env=dict(os.environ,PYTHONPATH='',PYTHONNOUSERSITE='1'))
        baseline=t/('results/E'+str(id))
        assert out==(baseline/'log.txt').read_text()
        assert (fresh/artifact).read_bytes()==(baseline/artifact).read_bytes()
        print(out.strip())
    print('PASS clean export, identical residual groups and 36 conflict intervals')
