# RUN 441 Plan exact two-sided source power for 70 percent alternative before new outcomes.
from scipy.stats import binom
from pathlib import Path
import csv,sys
def power(n):
    k=int(binom.isf(.025,n,.5))+1
    assert binom.sf(k-1,n,.5)<=.025
    return k,binom.sf(k-1,n,.7)+binom.cdf(n-k,n,.7)
with (Path('results/E'+sys.argv[1])/'power.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['n','critical','power'])
    for n in range(1,151):w.writerow([n,*power(n)])
print('First n with power >=.80',min(i for i in range(1,151) if power(i)[1]>=.8),'last below',max(i for i in range(1,151) if power(i)[1]<.8))
