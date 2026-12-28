# RUN 353 Try every PASS slope with adaptive FAIL support on E351 gaps. Retain partial intervals only with both deletion witnesses. Recheck all 36.
from partition import *
from math import ceil
import enhance,tempfile
def tighten(D,y,b):
    row=forms(D,y)
    r=1024-b;proof=[]
    todo=list(allowed(row,b))
    skipped=[]
    while todo:
        t=todo[len(todo)//2]
        A,h=row(0,t)
        slopes=[0]
        cut=False
        for _ in range(15):
            M,V=map(np.array,zip((A,h),*[row(1,u) for u in slopes]))
            lp=linprog(-np.ones(1024),A_ub=M,b_ub=V,bounds=(0,1))
            if not lp.success:break
            if -lp.fun<r-1e-9:
                weights=np.maximum(0,np.rint(-lp.ineqlin.marginals*10**9)).astype('int64')
                cost=weights[1:]@M[1:];rhs=weights[1:]@V[1:]
                def excluded(q):
                    g,v=row(0,q);z=weights[0]*g+cost
                    return np.partition(z,r-1)[:r].sum()>weights[0]*v+rhs
                if not excluded(t):break
                proof.append([slopes,weights.tolist()])
                todo=[a for a in todo if not excluded(a)]
                cut=True;break
            idx=np.argsort(lp.x)
            for rep in range(2):
                if rep:
                    opt=milp(np.zeros(1024),bounds=Bounds(0,1),integrality=np.ones(1024),constraints=[LinearConstraint(M,-np.inf,V),LinearConstraint(np.ones(1024),r,r)],options={'time_limit':.25})
                    if opt.x is None:break
                    idx=np.argsort(opt.x)
                z=np.full(1024,-1);z[idx[:b]]=y[idx[:b]]
                if np.all(verdict(D,z)):return 'rows',idx[:b].tolist()
                pos=z[z>=0].sum()+np.arange(r+1)
                loss=50*(D[1]@(z==1)+np.r_[0,np.sort(D[1,idx[b:]])[::-1].cumsum()])-pos*(1024-pos)
                u=2*int(y.sum()-pos[loss.argmax()])
                if u not in slopes:
                    slopes.append(u);break
            if len(slopes)<=_+1:break
        if not cut:
            skipped.append(t);todo.remove(t)
            if len(skipped)>=10:return
    if not skipped:return 'partition',proof
def replay_partition(D,y,b,proof):
    p=int(y.sum());r=1024-b
    sign=verdict(D,y)
    assert sign[0]==1 and (len(D)==1 or sign[1]==-1)
    for t in range(-2*r,2*r+1):
        def calc(j,L):
            raw=(50*D[j]+2*p-1024-L)*(2*y-1)*sign[j]
            margin=sign[j]*(50*int(D[j]@y)-p*(1024-p)-L*L//4)-int(sign[j]>0)
            return np.maximum(raw,0),int(margin)
        A,H=calc(0,t)
        if np.partition(A,r-1)[:r].sum()<=H:
            for slopes,v in proof:
                assert len(v)==1+len(slopes) and min(v)>=0 and max(v)<10**10 and max(map(abs,slopes))<=2048
                cost=v[0]*A;rhs=v[0]*H
                for u,w in zip(slopes,v[1:]):
                    g,h=calc(1,u)
                    cost+=w*g;rhs+=w*h
                if np.partition(cost,r-1)[:r].sum()>rhs:break
            else:raise ValueError('uncovered slope')
def singleton(D,y,b):
    low=-1;high=1024;proof=None;rows=list(range(1024))
    while high-low>1:
        mid=(low+high)//2
        ans=enhance.search(D,y,mid,True)
        if not ans:break
        if ans[0]=='rows':high=mid;rows=ans[1]
        else:low=mid;proof=ans[1]
    return [low+1,high,proof,rows]
out=Path('results/E'+sys.argv[1])
prior={x[0]:x[-1] for x in map(json.loads,open('results/E349/proof.jsonl'))}
patch={x[0]:x[1:] for x in map(json.loads,open('results/E351/proof.jsonl'))}
full=0;total=0
with tempfile.TemporaryDirectory() as tmp,open(out/'proof.jsonl','w') as f:
    enhance.hunt=enhance.setup(tmp)
    for name,s,y,d,o in panels(10):
        if name in prior:pack=prior[name]
        else:pack=[singleton(d[[j]],y,0) for j in (0,1)]+[None]
        override=-1
        if name in patch:
            k,a,h,p,rows=patch[name];D=d[:k]
            override=0 if k==1 else 2
            for b in range(h-1,a,-1):
                ans=tighten(D,y,b)
                if not ans:continue
                if ans[0]=='rows':h=b;rows=ans[1]
                else:a=b;p=ans[1];break
            pack[override]=[a+1,h,p,rows]
        for j,(l,h,cut,S) in enumerate(pack):
            D=d[[j]] if j<2 else d[:2]
            assert 0<l<=h<=1024
            if j==override:replay_partition(D,y,l-1,cut)
            else:validate(D,y,l-1,'cut',cut)
            validate(D,y,h,'rows',S)
        left=max(pack[0][1],pack[1][1]);last=pack[2][0]-1
        assert left<=last
        complete=all(l==h for l,h,_,_ in pack)
        full+=complete;total+=1
        print(name,left,last,complete,[(l,h) for l,h,_,_ in pack])
        print(json.dumps([name,left,last,override,pack]),file=f)
print('PASS intervals',total,'complete',full)
