# RUN 316b Fix missing RNG argument, unchanged E316 search and verification.
# RUN 316 Hidden-set cardinality preserving exchange on last open case, seeds 31600 to 31659. Never trust proposal energy; exact rank scan mandatory.
from base import *
import ctypes as ct,subprocess,tempfile
def search(d,y):
    n=len(y);p=int(y.sum())
    sign=verdict(d,y)
    assert (sign!=0).all()
    with tempfile.TemporaryDirectory() as tmp:
        so=tmp+'/lib.so'
        subprocess.run(['g++','-O3','-shared','-fPIC','v4/swap.cpp','-o',so],check=True)
        hunt=ct.CDLL(so).hunt
        hunt.restype=ct.c_double
        hunt.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]
        T=np.zeros(len(d),int)
        for j in range(60):
            # Linear conditions at prevalence displacement T/2.
            raw=sign[:,None]*(50*d+2*p-n+T[:,None])*(2*y-1)
            g=np.maximum(0,raw)
            margin=sign*(50*(d@y)-p*(n-p))-(sign>0)-sign*(T*T//4)
            lp=linprog(-np.ones(n),A_ub=g,b_ub=margin,bounds=(0,1))
            if not lp.success:break
            scale=np.maximum(1,g.max(1))
            reduced=lp.lower.marginals+lp.upper.marginals
            pool=np.argsort(reduced-lp.x)
            start,end=[(264,360),(225,427),(280,343),(250,390),(288,332)][j%5]
            order=np.arange(end-start,dtype=np.int32)
            fixed=pool[:start]
            A=np.ascontiguousarray((g[:,pool[start:end]]/scale[:,None]).T)
            H=np.ascontiguousarray((margin-g[:,fixed].sum(1))/scale)
            score=hunt(A.ctypes.data,H.ctypes.data,len(order),len(d),order.ctypes.data,308-start,31600+j,1600000)
            free=np.r_[fixed,pool[start+order[:308-start]]]
            z=y.copy()
            z[free]=-1
            count=int(np.count_nonzero(verdict(d,z)))
            print(j,round(score,6),count)
            if count==len(d):return np.flatnonzero(z>=0).tolist()
            a=np.sort(d[:,free]*sign[:,None],axis=1)
            pos=int(z[z>=0].sum())+np.arange(309)
            values=50*((d@(z==1))[:,None]*sign[:,None]+np.c_[np.zeros(len(d)),a.cumsum(1)])-sign[:,None]*pos*(n-pos)
            T=2*(pos[values.argmin(1)]-p)
            if j%6==5:T[:]=0
for name,s,y,d,obj in panels(20,True):
    if name.startswith('house'):
        rows=search(d,y)
        if rows:
            check(s,y,20,'recovery',dict(lo=20,hi=20,rows=rows,proof=[]))
            Path('results/E316b/rows.json').write_text(json.dumps(rows))
        print('PASS 20 of 20 verified' if rows else 'HOLD no feasible witness found')
