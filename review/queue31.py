# RUN 549b Test exact finite queue reserve on a disjoint response window after the original time gates failed.
from math import comb
from itertools import combinations
from pathlib import Path
import sys,numpy as np
def failure(m,n,k,h):
 # k-th calibration item must precede at least h+1 test items
 return sum(comb(k+h,j)*comb(m+n-k-h,m-j) for j in range(k,m+1))/comb(m+n,m)
def reserve(m,n):
 return next((k for k in range(1,m+1) if failure(m,n,k,n//10)<=.05),None)
def window():
 src=Path('review/time31.py').read_text().split("if __name__")[0]
 src=src.replace('>=24','>=46').replace('head(24)','head(46)').replace('//24','//46').replace('reshape(-1,24)[ids]','reshape(-1,46)[ids,24:46]').replace('rng(549)','rng(5492)').replace('[:,22]','[:,20]').replace('[:,23]','[:,21]').replace('[sl,23]','[sl,21]')
 g={};exec(src,g);return g
if __name__=='__main__':
 checks=0
 for m in range(1,7):
    for n in range(1,8):
        for k in range(1,m+1):
            for h in range(n):
                misses=sum(s[k-1]+1<=k+n-h-1 for s in combinations(range(m+n),m))
                assert abs(misses/comb(m+n,m)-failure(m,n,k,n-h-1))<1e-12
                checks+=1
 print('verified splits',checks)
 g=window();x=g['run'](g['graph'],g['plans'])
 x.to_csv('results/E'+sys.argv[1]+'/time.csv',index=False)
 u=x.iloc[50:];n=len(u);k=reserve(50,n)
 if k is None:print('ABSTAIN')
 else:
    for r in sorted({46,k-1,k}):
        q=sorted(x.ratio[:50])[r-1]
        print(r,failure(50,n,r,n//10),q,sum(u.ratio<=q),np.median(q*u.fixedPred-u.fixedTime),np.median(q*u.adaptivePred-u.worstTime))
    print('queue gate',k,sum(u.ratio<=q),n,(u.ratio<=q).mean()>=.9)
