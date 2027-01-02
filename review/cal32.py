# RUN 572 Compare randomized ranks 49 and 50 at identical queue target on all windows.
import pandas as pd
from math import comb
def tail(k):return sum(comb(t-1,k-1)*comb(156-t,50-k) for t in range(k,k+96))/comb(156,50)
a=(.05-tail(50))/(tail(49)-tail(50))
assert 0<a<1
ok=True
for path in ['549/time','549d/time','549d/final']:
 x=pd.read_csv('results/E'+path+'.csv')
 l,h=sorted(x.ratio[:50])[-2:]
 u=x.ratio[50:]
 saving=a*(h-l)/h
 coverage=a*(u<=l).mean()+(1-a)*(u<=h).mean()
 print(path,'prob49',a,'expected saving',saving,'expected coverage',coverage)
 ok &= saving>=.2 and coverage>=.9
print('PASS' if ok else 'HOLD','20% reduction and >=90% coverage throughout')
