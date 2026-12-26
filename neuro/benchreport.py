import csv,statistics as st,sys
from collections import Counter
p='results/E'+sys.argv[1]+'/'
t=list(csv.DictReader(open(p+'cases.csv')))
print(Counter(x['status'] for x in csv.DictReader(open(p+'panels.csv'))))
for law in ['fair','score']:
 for method in ['screenDP','fixed','mean','minimax','EC2','IG','ASR','EFF']:
    g=[x for x in t if x['law']==law and x['method']==method and x['budget']=='5']
    print(law,method,len(g),round(st.mean(float(x['prob']) for x in g)*100,4),sum(int(x['stop']) for x in g),sum(int(x['labels']) for x in g))
    if method=='screenDP':print('ordered',sum(int(x['ordered']) for x in g),[(k,st.median(float(x[k]) for x in g))for k in ['fastMS','dpMS','fastStates','dpStates']],st.median(float(x['dpMS'])/float(x['fastMS']) for x in g))
