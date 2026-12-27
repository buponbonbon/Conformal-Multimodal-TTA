from frontier import *
import statistics as st
# Keep the exact same oracle and leaf code. Only the root search changes.
src=Path('neuro/frontier.py').read_text()
exec(src[src.index('def frontier'):src.index('def panels')].replace('def frontier','def linear').replace('if fast:\n        for g in groups:', 'if False:\n        for g in groups:'))
with open('results/E171/check.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('name k adaptive fixed linearCalls fastCalls linearMS fastMS'.split())
 for idx,(n,k,b,a,s) in enumerate(panels()):
    call=audit(b,a)
    if call(s,0)!=7:continue
    costs=[[],[]];counts=[0,0]
    for rep in range(3 if k==128 else 1):
        for i in [(idx+rep)%2,1-(idx+rep)%2]:
            start=time.perf_counter()
            status,v,c=(linear,frontier)[i](b,a,s.copy(),True)
            costs[i].append(1000*(time.perf_counter()-start));counts[i]=c
            if i==0:lv=v
            else:fv=v
        assert lv==fv
    # A pair attaining any fixed score can be checked by complete enumeration.
    ids=np.flatnonzero(s<0);fixed=0
    for h,i in enumerate(ids):
        for j in ids[h+1:]:
            score=0
            for x in range(4):
                s[i]=x//2;s[j]=x%2
                score+=int(not call(s,0)&4)
            fixed=max(score,fixed)
            s[i]=s[j]=-1
    assert fixed<=fv
    w.writerow([n,k,fv,fixed,*counts,*[round(st.median(t),4) for t in costs]]);f.flush()
