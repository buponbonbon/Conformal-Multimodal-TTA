"""Separate performance probe on first alphabetic E194 panel."""
from prelabel import *
from time import perf_counter
from resource import getrusage,RUSAGE_SELF
import platform
S=np.load('/tmp/trajectories194/a9a.npz')['S'][-1,:,:256]
print(platform.machine(),S.shape)
for m in (5,7,10):
    d=contrasts(S,[(2*i,2*i+1) for i in range(m)])
    t=perf_counter()
    result,proof=solve(d)
    print(m,len(proof),result,round(perf_counter()-t,3),getrusage(RUSAGE_SELF).ru_maxrss,flush=True)
