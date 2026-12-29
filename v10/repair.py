# RUN 400 Expert corrections. Check every reviewed flip under conditioning and renewal using direct reconstruction.
from common10 import *
def extrema(F,ok):
    x=F[ok]
    return np.stack([x.min(0),x.max(0)])
def labels(v):return (v[0]>0).astype(int)-(v[1]<=0)
def cached(F,total,review,wrong,e,r):
    return extrema(F,wrong&(total<=e+1)&(review<=r+1))
def rebuild(F,y,S,R,j,e,r):
    x=y.copy();x[j]^=1
    delta=Z!=x
    return extrema(F,(~delta[:,j])&(delta[:,S].sum(1)<=e)&(delta[:,R].sum(1)<=r))
if __name__=='__main__':
    rows=[]
    for i,d,y,o,c,F in panels():
        O=int(o@bits);Y=int(y@bits);D=ids^Y
        for e in (1,2):
            for r in (0,1):
                n=lost=flip=preserved=0
                for a in ids:
                    R=Z[a].astype(bool)&(o>0);S=R|(o>0)|(Z[a]>0)
                    total=pop[D&(O|a)];review=pop[D&O&a]
                    old=(total<=e)&(review<=r)
                    before=labels(extrema(F,old))
                    for j in np.flatnonzero(R):
                        wrong=Z[:,j]!=y[j]
                        renewed=cached(F,total,review,wrong,e,r)
                        assert np.array_equal(renewed,rebuild(F,y,S,R,j,e,r))
                        after=labels(renewed);n+=1
                        lost+=int(((before!=0)&(after==0)).sum())
                        flip+=int((before*after<0).sum())
                        if r:
                            v=extrema(F,old&wrong)
                            assert np.array_equal(v,rebuild(F,y,S,R,j,e-1,r-1))
                            assert ((before==0)|(before==labels(v))).all()
                            preserved+=1
                        else:assert not (old&wrong).any()
                rows.append([i,e,r,n,preserved,lost,flip])
    save('corrections','trial e r renewals conditioned lost reversed',rows)
    print('PASS renewals, consistent conditioning, lost verdicts, reversals',np.sum(rows,0)[3:].tolist())
