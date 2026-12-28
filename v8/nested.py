import numpy as np,ctypes as ct,tempfile,subprocess
from pathlib import Path
def compile_scan():
    with tempfile.TemporaryDirectory() as t:
        so=t+'/nested.so'
        subprocess.run(['g++','-shared','-fPIC','-O3','-std=c++17',str(Path(__file__).with_name('bounds.cpp')),'-o',so],check=True)
        fn=ct.CDLL(so).scan
    I,P=ct.c_int64,ct.c_void_p
    fn.argtypes=[I,I,P,P,P,I,I,P]
    def scan(d,y,s,e,r):
        if any(np.asarray(x).dtype.kind not in 'bi' for x in (d,y,s)) or type(e)!=int or type(r)!=int:raise ValueError
        d,y,s=[np.ascontiguousarray(x,dtype=np.int64) for x in (d,y,s)]
        m,n=d.shape
        if y.shape!=(n,) or s.shape!=(n,) or not 0<=e<=n or r not in (0,1):raise ValueError
        a=np.empty((2,m),np.int64)
        if fn(n,m,d.ctypes.data,y.ctypes.data,s.ctypes.data,e,r,a.ctypes.data):raise ValueError
        return a
    return scan
