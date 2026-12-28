"""A packet certifies one joint exclusion for fixed rank inputs, not a whole optimum."""
from common import *
def require(ok):
    if not ok:raise ValueError('invalid certificate')
def integer(x,limit):
    require(type(x)==int and 0<=x<=limit)
def array(x,limit):
    require(type(x)==list and len(x)<=limit)
def verify(p):
    require(type(p)==dict and set(p)=={'labels','pairs','budget','proof'})
    y=p['labels']
    array(y,1024)
    n=len(y)
    require(n>=2)
    for t in y:integer(t,1)
    integer(p['budget'],n)
    pairs=p['pairs']
    array(pairs,20)
    m=len(pairs)
    require(m>0)
    for pair in pairs:
        array(pair,2)
        require(len(pair)==2)
        for row in pair:
            array(row,n)
            require(len(row)==n)
            for v in row:integer(v,2**53-1)
    proof=p['proof']
    array(proof,2)
    require(len(proof)==2)
    steps,last=proof
    array(steps,4)
    length=m
    def weights(w):
        array(w,length)
        prev=-1
        for item in w:
            array(item,2)
            require(len(item)==2)
            j,v=item
            integer(j,length-1)
            integer(v,2**53-1)
            require(j>prev and v>0)
            prev=j
    for batch in steps:
        array(batch,m)
        seen=set()
        for row in batch:
            array(row,3)
            require(len(row)==3)
            j,a,b=row
            integer(j,m-1)
            require(j not in seen)
            seen.add(j)
            weights(a)
            weights(b)
        length+=len(batch)
    weights(last)
    require(bool(last))
    from scipy.stats import rankdata
    r=(2*rankdata(np.asarray(pairs),axis=2)).astype('int64')
    return replay(r[:,0]-r[:,1],np.array(y),p['budget'],proof)
