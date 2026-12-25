from pathlib import Path
src=Path('sequential/panel.py').read_text()
exec(src[:src.index('def trial')])
rng=random.Random(9301)
def trial(y,s):
 n=len(y);N=n-7
 ranks=2*rankdata(s,axis=1)
 d=(50*(ranks[0]-ranks[1:])).astype(int)
 Z=np.c_[np.tile(y[:N],(128,1)),bits]
 a=Z.sum(1)
 base=Z@d.T
 # suffix labels held as answers for now. test full Hamming balls.
 ok=[np.ones(128,bool) for i in range(3)]
 for j,c in enumerate(d):
  gain=(1-2*Z)*c
  lo=np.sort(np.where(Z==0,gain,10**8),axis=1)[:,:2]
  hi=np.sort(np.where(Z==1,gain,10**8),axis=1)[:,:2]
  for u in range(3):
   for v in range(3-u):
    p=a+u-v
    ok[u+v]&=base[:,j]+lo[:,:u].sum(1)+hi[:,:v].sum(1)>p*(n-p)
 F=ok[0]&ok[1]
 H=F&ok[2]
 # Independent exhaustive changes on the first suffix of every panel.
 c=50*(np.sign(s[0,:,None]-s[0,None,:]).sum(1)-np.sign(s[1:,:,None]-s[1:,None,:]).sum(2))
 z0=Z[0];u=1-2*z0;v=c@z0;delta=c*u
 p=a[0]+u
 W=bool((v>a[0]*(n-a[0])).all() and (v[:,None]+delta>p*(n-p)).all())
 p2=a[0]+u[:,None]+u[None,:]
 ok2=v[:,None,None]+delta[:,:,None]+delta[:,None,:]>p2*(n-p2)
 assert F[0]==W and H[0]==(W and (ok2|np.eye(n,dtype=bool)).all())
 z=sum(int(a)<<j for j,a in enumerate(y[N:]))
 return [*opt(F,H,np.full(7,.5),z)[:3],*opt(F,H,np.clip(s[:,N:].mean(0),.1,.9),z)]
exec(src[src.index("out=Path('results/E092')"):].replace('E092','E093').replace('len(z)),52','len(z)),82'))
exec(Path('sequential/summarize.py').read_text().replace('E092','E093'))
