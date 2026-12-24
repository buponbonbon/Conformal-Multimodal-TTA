"""Paired crossover. No individual-level output."""
import sys,csv,json
from pathlib import Path
import numpy as np


def analyze(rows):
    users={}
    for row in rows:
        uid=row['participant'].strip()
        seq=row['sequence']
        period=int(row['period'])
        if not uid or seq not in ('CW','WC') or period not in (1,2):
            raise ValueError("Missing ID or invalid allocation")
        arm=seq[period-1]
        if arm!=row['condition'] or row['packet']!='AB'[period-1]:
            raise ValueError("Allocation mismatch")
        sec=float(row['seconds'])
        if not np.isfinite(sec) or sec<=0 or row['certified'] not in ('0','1') or row['truth'] not in ('0','1'):
            raise ValueError("Invalid endpoint")
        pair=users.setdefault(uid,dict(sequence=seq))
        if arm in pair or pair['sequence']!=seq:
            raise ValueError("Duplicate or inconsistent allocation")
        pair[arm]=(sec,int(row['certified']=='1' and row['truth']=='0'),
                   int(row['certified']==row['truth']))
    if not users or any(len(p)!=3 for p in users.values()):
        raise ValueError("Incomplete pairs")
    pairs=list(users.values())
    gains=np.array([1-p['W'][0]/p['C'][0] for p in pairs])
    rng=np.random.default_rng(3301)
    indices=[np.array([i for i,p in enumerate(pairs) if p['sequence']==s],int) for s in ('CW','WC')]
    if min(map(len,indices))<2:
        raise ValueError("Both sequences need replication")
    boot=[]
    for _ in range(100):
        sample=np.hstack([rng.choice(ix,(100,len(ix))) for ix in indices])
        boot.extend(np.median(gains[sample],axis=1))
    ci=np.quantile(boot,[.025,.975]).tolist()
    errors={arm:sum(p[arm][1] for p in pairs) for arm in 'CW'}
    correct={arm:sum(p[arm][2] for p in pairs) for arm in 'CW'}
    median=float(np.median(gains))
    return dict(n=len(pairs),sequences=list(map(len,indices)),median_reduction=median,
                paired_ci=ci,false_certificates=errors,correct=correct,
                numerical_screen=bool(median>=.2 and ci[0]>0 and errors['W']<=errors['C']),
                warning='Descriptive screen only. Verify enrollment, task key, pairing and safety independently.')


if __name__=='__main__':
    if sys.argv[1]=='--self-test':
        rows=[dict(participant=str(i),sequence=s,period=str(j+1),condition=a,
                   packet='AB'[j],seconds='100' if a=='C' else '75',certified='0',truth='0')
              for i,s in enumerate(['CW','WC']*4) for j,a in enumerate(s)]
        assert analyze(rows)['numerical_screen']
        assert not analyze([dict(r,seconds='90') if r['condition']=='W' else r for r in rows])['numerical_screen']
        rows[1]['certified']='1'
        assert not analyze(rows)['numerical_screen']
        try: analyze(rows[:-1])
        except ValueError: pass
        else: raise AssertionError("Accepted missing pair")
        out=Path('results/E033')
        out.mkdir()
        (out/'checks.json').write_text('{"synthetic_only":true,"software_checks_passed":4}\n')
    else:
        with open(sys.argv[1],newline='') as f:
            print(json.dumps(analyze(list(csv.DictReader(f))),indent=2))
