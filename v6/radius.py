# RUN 361 Exact error radius under fixed E317 rows vs full visibility, witness of first reversal per comparison. Check nestedness and E345b counts on 1080 decisions.
from live import *
from native import compile_oracle
from fixed import bundle
from net import bounds
def rad(d,y,S):
    # A constant comparison may never reverse, even with every label free.
    sign=verdict(d,y)
    l=np.full(len(d),-1,int);r=np.full(len(d),int(S.sum())+1,int)
    while np.any(l+1<r):
        todo=np.flatnonzero(l+1<r)
        for e in np.unique((l[todo]+r[todo])//2):
            j=todo[(l[todo]+r[todo])//2==e]
            v,w=scan(d[j],y,S,int(e))
            ok=(v[0]>0)|(v[1]<=0)
            l[j[ok]]=e;r[j[~ok]]=e
    for i,e in enumerate(r):
        if e>0:
            lo,hi=bounds(d[i:i+1],y,S,int(e)-1)
            assert lo[0]>0 or hi[0]<=0
        if e<=S.sum():
            v,w=scan(d[i:i+1],y,S,int(e))
            z=w[int(sign[i]<0),0]
            assert np.count_nonzero((y!=z)&S)==e and verdict(d[i:i+1],z)[0]!=sign[i]
        else:r[i]=len(y)+1
    return r
scan=compile_oracle();anchors=bundle()
out=Path('results/E'+sys.argv[1])
data=[]
with open(out/'radii.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['panel','comparison','first_flip_selected','first_flip_all'])
    for m in (10,20):
        for name,s,y,d,o in panels(m):
            if name in anchors:o=anchors[name]['anchor']
            S=np.zeros(1024,bool);S[o['rows']]=True
            a=rad(d,y,S);b=rad(d,y,np.ones(1024,bool))
            assert np.all(a<=b)
            for j,(l,h) in enumerate(zip(a,b)):
                data.append([l,h]);w.writerow([name,j,l,h])
totals=[(np.array(data)>e).sum(0).tolist() for e in [0,1,2,5,10]]
assert [a for a,b in totals]==[867,508,425,329,244]
print('PASS radii',len(data),'fixed and full',totals)
