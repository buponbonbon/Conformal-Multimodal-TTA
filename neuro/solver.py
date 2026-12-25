import subprocess
from scipy.stats import rankdata

def plan(B,A,y,r,limit,mode='joint',targets=None):
    n=len(y)
    d=(100*(rankdata(B)-rankdata(A))).astype(int)
    c=[2*int(b>=.5)+int(a>=.5) for b,a in zip(B,A)]
    text=f'{n} {r} 0 {n+1} {limit}\n'+''.join(f'{i} {j} {k}\n' for i,j,k in zip(d,c,y))
    command=['/tmp/neuroboxes',str(['joint','AUROC','F'].index(mode))]
    if targets:command=['/tmp/neuroboxes','3',*map(str,targets)]
    lo,hi,calls,*S=map(int,subprocess.check_output(command,input=text.encode()).split())
    if lo==n+1:
        return dict(size=None,status='impossible',calls=calls)
    if hi==n+1:
        return dict(size=None,status='unresolved',calls=calls,lower=lo)
    assert len(S)==hi
    return dict(size=hi,cases=S,lower=lo,status='optimal' if hi==lo else 'bounded',calls=calls)
