import csv,sys
t=list(csv.DictReader(open('results/E'+sys.argv[1]+'/cells.csv')))
for k in ['C','E','stress']:
 s=[x for x in t if x['type']==k and int(x['open'])]
 print(k,len(s),{c:sum(int(v[c]) for v in s) for c in list(t[0])[6:]})
 print({d:sum(int(v['replay'])-int(v['fixed']) for v in s if v['data']==d) for d in sorted(set(v['data'] for v in t))})
