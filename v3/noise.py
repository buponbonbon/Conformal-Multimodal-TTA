# RUN 290 Flip exact label fractions 1, 5 and 10 percent on each E244 split. Replay modified archives.
# RUN 291 Quantize to quartiles and perturb 1 or 10 percent of score cells. Replay modified archives.
# RUN 292 Construct prevalence 1, 5, 95 and 99 percent, explicitly synthetic, labels resampled independently.
from data import *
from engine import archive,solve
from auditcheck import verify
k=int(sys.argv[1])
rng=np.random.default_rng(k)
settings={290:[.01,.05,.10],291:[0,.01,.10],292:[.01,.05,.95,.99]}[k]
with open(f'results/E{k}/sensitivity.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('condition panels flips decisions baseline_width modified_width'.split())
    for rate in settings:
        flips=before=after=0
        for name,s,y,d,obj in panels(10):
            a=archive(s,y,10)
            base=solve(a,2,0)
            v=y.copy()
            r=s.copy()
            if k==290:v[rng.choice(1024,round(rate*1024),replace=False)]^=1
            if k==291:
                if rate==0:r=np.minimum(3,np.floor(4*r))
                else:
                    ix=rng.choice(r.size,round(rate*r.size),replace=False)
                    r.flat[ix]=rng.random(len(ix))
            if k==292:
                v[:]=0
                v[rng.choice(1024,round(rate*1024),replace=False)]=1
            a=archive(r,v,10)
            p=solve(a,2,0)
            verify(a,p)
            e=contrasts(r,[(i,i+1) for i in range(0,20,2)])
            flips+=int(np.count_nonzero(verdict(d,y)!=verdict(e,v)))
            before+=sum(base['hi'][b]-base['lo'][b] for b in GRID)
            after+=sum(p['hi'][b]-p['lo'][b] for b in GRID)
        w.writerow([rate,36,flips,360,before,after])
        print(rate,flips,before,after)
print('PASS replay',len(settings)*36,'modified archives. No invariance claim')
