import numpy as np
import tempfile,ctypes as ct,subprocess
from pathlib import Path
def compile_oracle():
    with tempfile.TemporaryDirectory() as tmp:
        so=tmp+'/oracle.so'
        subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_name('stream.cpp')),'-o',so],check=True)
        fn=ct.CDLL(so).scan
    I=ct.c_int64;P=ct.c_void_p
    fn.argtypes=[I,I,P,P,P,I,P,P];fn.restype=ct.c_int
    def scan(d,y,mask,e):
        if not all(np.asarray(a).dtype.kind in 'bi' for a in (d,y,mask)):raise ValueError('expected integers')
        d,y,mask=[np.ascontiguousarray(a,dtype=np.int64) for a in (d,y,mask)]
        m,n=d.shape
        if not (1<=m<=20 and 1<=n<=1024 and y.shape==mask.shape==(n,) and type(e)==int and 0<=e<=n):
            raise ValueError('invalid panel')
        val=np.empty((2,m),np.int64);witness=np.empty((2,m,n),np.int64)
        if fn(n,m,d.ctypes.data,y.ctypes.data,mask.ctypes.data,e,val.ctypes.data,witness.ctypes.data):
            raise ValueError('invalid ranks, mask or labels')
        return val,witness
    return scan
