from portable import search as baseline
from recovery import search,Pool,Path,np,contrasts,csv,json,verdict,sandwich,time
from scipy.optimize import milp,Bounds,LinearConstraint
import warnings
def worker(task):
    path,m=task
    data=np.load(path);y=data['z'][-1024:]
    S=data['S'][-1,:,-1024:]
    d=contrasts(S,[(i,(i+1)%20) for i in range(0,20,20//m)])
    out=[]
    for method in ['individual','uniform','normalized','loose','recovery']:
        result=(search if method=='recovery' else baseline)(d,y,716,method)
        out.append([path.stem,m,method,result['lo'],result['hi'],len(result['proof']),round(result['cpu'],4)])
        Path('results/E237/'+path.stem+'_'+str(m)+'_'+method+'.json').write_text(json.dumps(result,default=int)+'\n')
    t=time.process_time()
    G,H,_=sandwich(d,y,716)
    A=np.c_[G,-np.diag(np.maximum(G.sum(1)-H,0))]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        r=milp(np.r_[np.zeros(1024),-np.ones(m)],integrality=1,bounds=Bounds(0,1),
          constraints=[LinearConstraint(A,0,np.inf),LinearConstraint(np.r_[np.ones(1024),np.zeros(m)],0,716)],
          options=dict(threads=1,time_limit=2,mip_rel_gap=0.))
    lo=0;hi=m
    if r.x is not None:
        x=np.rint(r.x[:1024]).astype(int)
        assert x.sum()<=716
        lo=int(np.count_nonzero(verdict(d,np.where(x,y,-1))))
        hi=min(m,int(np.floor(-r.mip_dual_bound+1e-5)))
    assert max(lo,result['lo'])<=min(hi,result['hi'])
    return out,[path.stem,m,lo,hi,r.status,round(time.process_time()-t,4)]
if __name__=='__main__':
    with Pool(3) as pool,open('results/E237/run.csv','w') as f,open('results/E237/milp.csv','w') as g:
        w=csv.writer(f,lineterminator='\n');w.writerow('name m method lo hi proofs cpu'.split())
        v=csv.writer(g,lineterminator='\n');v.writerow('name m lo hi status cpu'.split())
        for part,r in pool.imap(worker,[(p,m) for m in (10,20) for p in sorted(Path('/tmp/trajectories194').glob('*.npz'))]):
            w.writerows(part);f.flush();v.writerow(r);g.flush()
