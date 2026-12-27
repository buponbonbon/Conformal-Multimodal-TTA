from frontier import *
from kernel import truth
import ctypes as ct
fun=ct.CDLL('/tmp/projection.so').project
fun.restype=None
expected={(r['name'],int(r['k']),int(r['b'])):int(r['value']) for r in csv.DictReader(open('results/E181/depth.csv'))}
with open('results/E190/values.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('name k b adaptive fixed'.split())
 for n,k,B,A,s in panels():
    if k>16:continue
    ok=[]
    for x in range(0,1<<k,1024):
        ids=np.arange(x,min(1<<k,x+1024))
        z=np.tile(s,(len(ids),1))
        z[:,s<0]=(ids[:,None]>>np.arange(k))&1
        ok.extend(truth(B,A,z,[0,1])[0])
    ok=np.asarray(ok,dtype=np.uint8)
    a=np.zeros(6,dtype='i');g=a.copy()
    fun(k,*[ct.c_void_p(v.ctypes.data) for v in [ok,a,g]])
    for h in range(2,6):
        assert g[h]<=a[h]==expected[n,k,h],(n,k,h,a[h],expected[n,k,h])
        w.writerow([n,k,h,a[h],g[h]])
    f.flush()
