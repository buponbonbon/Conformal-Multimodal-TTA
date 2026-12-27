"""Verify JSON exported from StopAudit. Requires numpy, scipy, oracle.py, frontier.py and compiled stop.so."""
from frontier import np,sys,frontier,audit
import json
def check(c):
    rows=np.asarray(c['rows'],float)
    if rows.ndim!=2 or rows.shape[1]!=3 or not 2<=len(rows)<=100:raise ValueError('table')
    b,a,s=rows.T
    if not (np.isfinite(rows).all() and np.isin(s,[-1,0,1]).all() and min(b.min(),a.min())>=0 and max(b.max(),a.max())<=1 and min(b.max(),a.max())>=.5):raise ValueError('domain')
    s=s.astype('i')
    ids=list(np.flatnonzero(s<0))
    k=len(ids)
    if not 2<=k<=24 or c['cap']!=0 or c['law']!='independent fair':raise ValueError('scope')
    if k<=8:
        z=np.tile(s,(1<<k,1))
        z[:,ids]=(np.arange(len(z))[:,None]>>np.arange(k))&1
        def pairs(v):
            return ((z@(2*(v[:,None]>v)+(v[:,None]==v)))*(1-z)).sum(1)
        p=z.sum(1)
        ok=50*(pairs(b)-pairs(a))>p*(len(s)-p)
        for u in [1,4]:
            U=u*p+(5-u)*sum(b>=.5);V=u*p+(5-u)*sum(a>=.5)
            ok&=500*((z@(b>=.5))*V-(z@(a>=.5))*U)>U*V
        good=z[ok]
        def fail(i,x,j,y):return int(not np.any((good[:,i]==x)&(good[:,j]==y)))
    else:
        call=audit(b,a)
        def fail(i,x,j,y):
            t=s.copy();t[i]=x;t[j]=y
            return int(not call(t,0)&4)
    def branch(i,x,j):return [fail(i,x,j,y) for y in [0,1]]
    best=max(sum(max(sum(branch(i,x,j)) for j in ids if i!=j) for x in range(2)) for i in ids)
    i=c['first']-1
    if i not in ids or len(c['branches'])!=2:raise ValueError('root')
    total=0
    for x,item in enumerate(c['branches']):
        j=item['line']-1
        if j not in ids or j==i or branch(i,x,j)!=item['stop'] or item['hits']!=sum(item['stop']):raise ValueError('leaf')
        total+=item['hits']
    if best!=total or best!=c['quarters']:raise ValueError('value')
    return best
if __name__=='__main__':print('Verified STOP probability',check(json.load(open(sys.argv[1]))),'/ 4')
