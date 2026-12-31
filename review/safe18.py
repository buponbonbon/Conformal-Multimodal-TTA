import numpy as np
from joint12 import scan
from blind import rank
from independent import bounds

def value(d,y,s,e,r):
    l,h=scan(d,np.where(s,y,0),s,e,r)
    return int(((l>0)|(h<=0)).sum())

class Audit:
    def __init__(self,d,o,c,e,r):
        self.d,self.o,self.c,self.e,self.r=d,o,c,e,r
    def val(self,y,s):
        return value(self.d,y,s,self.e,self.r)
    def scores(self,y,s,arm='first'):
        d,e,r=self.d,self.e,self.r
        l,h=scan(d,y.clip(0),s,e,r)
        live=(l<=0)&(h>0)
        return rank(arm,d,y,s,self.c,e,r,None,live),live,l,h
    def pick(self,y,s,b,arm):
        v,live,*_=self.scores(y,s,arm)
        ok=(s==self.o)&(self.c<=b)
        if not ok.any():return -1
        return int(np.argmax(np.where(ok,v,-np.inf)))
    def tail(self,y,s,b,arm='first'):
        while b>0:
            i=self.pick(y,s,b,arm)
            if i<0:break
            assert s[i]==1
            s[i]+=1;b-=self.c[i]
        return s
    def bundle(self,y,s,b):
        # Only use currently disclosed answers.
        current=self.val(y,s);best=s.copy()
        v,live,l,h=self.scores(y,s)
        obs=np.flatnonzero((self.o==1)&(s==1)&(self.c<=b))
        if not len(obs) or not live.any():return best,current
        def consider(order):
            nonlocal best,current
            z=s.copy();cash=b
            for i in order:
                if self.c[i]<=cash:
                    z[i]=2;cash-=self.c[i]
            val=self.val(y,z)
            if val>current:best,current=z,val
        consider(obs[np.argsort(-v[obs],kind='stable')])
        for j in np.flatnonzero(live):
            # Both directions near the boundary; never read a hidden label.
            for sign in (1,-1):
                impact=sign*self.d[j,obs]*(2*y[obs]-1)
                ids=np.argsort(-impact,kind='stable')
                consider(obs[ids[impact[ids]>0]])
        return best,current
    def oracle_pf(self,y,s,b):
        # Maximal terminal PF count over unknown replies, not access to archive.
        i=self.pick(y,s,b,'first')
        if i<0:return self.val(y,s)
        if s[i]:return self.val(y,self.tail(y,s.copy(),b))
        z=s.copy();z[i]=1
        out=[]
        for t in (0,1):
            a=y.copy();a[i]=t
            out.append(self.oracle_pf(a,z,b-self.c[i]))
        return max(out)
    def run(self,archive,b,arm):
        s=self.o.copy();y=np.where(s,archive,-1)
        while b>0:
            avail=np.flatnonzero((s==0)&(self.c<=b))
            if not len(avail):
                z=self.tail(y,s.copy(),b,'adaptive' if arm=='adaptive' else 'first')
                if arm in ('A','B'):
                    alt,val=self.bundle(y,s,b)
                    if val>self.val(y,z):return alt
                return z
            if arm=='B' and (len(avail)<3 or np.partition(self.c[avail],2)[:3].sum()>b):
                alt,val=self.bundle(y,s,b)
                if val>self.val(y,s) and val>=self.oracle_pf(y,s,b):return alt
            i=self.pick(y,s,b,'adaptive' if arm in ('A','adaptive') else 'first')
            if i<0:break
            if arm=='A' and s[i]:
                alt,val=self.bundle(y,s,b)
                if val>self.val(y,s):return alt
            s[i]+=1;y[i]=archive[i];b-=self.c[i]
        return s
