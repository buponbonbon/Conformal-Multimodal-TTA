import sys,csv
for n in sys.argv[1:]:
 t=list(csv.DictReader(open('results/E'+n+'/cells.csv')))
 for tag in ['all']+sorted({x['name'] for x in t}):
    g=[x for x in t if tag in ['all',x['name']]]
    print(tag,len(g),sum(float(x['expected'])>0 for x in g),*[sum(float(x[k]) for x in g) for k in list(t[0])[3:]])
