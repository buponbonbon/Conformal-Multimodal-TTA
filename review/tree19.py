from strong18 import Strong
import numpy as np

def covers(new,old):
    return all(v>=w or any(i in b and b[i]!=t for i,t in a.items())
               for a,v,_ in new for b,w,_ in old)

def score(tree):
    return sum(v/2**len(a) for a,v,_ in tree)

class Tree(Strong):
    def end(self,y,s,b):
        z,v=self.bundle(y,s,b)
        if not ((s==0)&(self.c<=b)).any():
            tail=self.tail(y,s.copy(),b)
            w=self.val(y,tail)
            if w>=v:return tail,w
        return z,v

    def branch(self,y,s,b,i,one=False):
        tree=[]
        z=s.copy();z[i]=1
        for t in (0,1):
            a=y.copy();a[i]=t
            cash=b-self.c[i]
            if one:
                plan,v=self.end(a,z,cash)
                sub=[({},v,plan)]
            else:sub=self.base(a,z,cash)
            tree.extend([({i:t,**path},v,p) for path,v,p in sub])
        return tree

    def base(self,y,s,b):
        if ((s==0)&(self.c<=b)).any():
            plan,v=self.bundle(y,s,b)
            if v>self.val(y,s) and v>=self.oracle_pf(y,s,b):return [({},v,plan)]
            i=self.pick(y,s,b,'first')
            if s[i]==0:return self.branch(y,s,b,i)
            # all comparisons already resolved, reference may choose review
            assert self.val(y,s)==len(self.d)
            return [({},len(self.d),s)]
        plan,v=self.end(y,s,b)
        return [({},v,plan)]

    def choose(self,y,s,b,h):
        old=self.base(y,s,b)
        best=old
        if score(old)==len(self.d):return best
        z,v=self.bundle(y,s,b)
        pf=self.pick(y,s,b,'first')
        order=h[np.argsort(-(abs(self.d[:,h]).sum(0)/self.c[h]),kind='stable')]
        options=[[({},v,z)]]
        for i in dict.fromkeys([pf,h[self.c[h].argmin()],*order[:2]]):
            if not s[i]:options.append(self.branch(y,s,b,i,True))
        for tree in options:
            if score(tree)>score(best) and covers(tree,old):best=tree
        return best

    def run(self,archive,b,arm):
        s=self.o.copy();y=np.where(s,archive,-1)
        while b>0:
            h=np.flatnonzero((s==0)&(self.c<=b))
            if not len(h):return self.end(y,s,b)[0]
            if len(h)<3 or np.partition(self.c[h],2)[:3].sum()>b:
                tree=self.choose(y,s,b,h)
                if len(tree)==1:return tree[0][2]
                # Read only the label selected at the current node.
                while len(tree)>1:
                    i=next(iter(tree[0][0]))
                    assert all(next(iter(a))==i for a,_,_ in tree)
                    t=archive[i]
                    tree=[({j:u for j,u in a.items() if j!=i},v,z) for a,v,z in tree if a[i]==t]
                return tree[0][2]
            i=self.pick(y,s,b,'first')
            s[i]+=1;y[i]=archive[i];b-=self.c[i]
        return s
