from portable import search as baseline
from recovery import search,Pool,Path,np,contrasts,csv,json,verdict,sandwich,time
from scipy.optimize import milp,Bounds,LinearConstraint
import warnings
def worker(task):
    path,m,sl=task
    data=np.load(path); S=data['S'][:,sl:sl+1024];y=data['y'][sl:sl+1024]
    d=contrasts(S,[(i,(i+1)%20) for i in range(0,20,20//m)])
    out=[]
    for method in ['individual','uniform','normalized','loose']:
        result=(search if method=='recovery' else baseline)(d,y,716,method)
        out.append([path.stem,sl,m,method,result['lo'],result['hi'],len(result['proof']),round(result['cpu'],4)])
        from checkproof import check
        check(S,y,m,method,json.loads(json.dumps(result,default=int)))
    return out
if __name__=='__main__':
    with Pool(4) as pool,open('results/E247/control.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('source split m method lo hi proofs cpu'.split())
        for rows in pool.imap_unordered(worker,[(p,m,sl) for p in Path('/tmp/scores244').glob('*.npz') for sl in (0,1024) for m in (10,20)]):w.writerows(rows);f.flush()
