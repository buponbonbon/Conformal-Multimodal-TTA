import csv,sys
for n in sys.argv[1:]:
 rows=list(csv.DictReader(open('results/E'+n+'/cells.csv')))
 for tag in ['primary','random','score']+sorted(set(x['data'] for x in rows))+['mlp','STOP','CERTIFY']:
    g=[x for x in rows if tag==x['order'] or (x['order']=='primary' and tag in x.values())]
    print(n,tag,len(g),*[sum(int(x[t]) for x in g) for t in ['n','joint','separate']],sum(int(x['joint'])<int(x['separate']) for x in g))
