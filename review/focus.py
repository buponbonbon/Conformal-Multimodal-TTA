import urllib.parse as p,urllib.request as u,json,csv,time
queries=['AUC label flipping','AUC partial labels','AUC label noise','ROC misclassified','area under curve imperfect reference','separable convex resource allocation distance','model ranking label errors','AUC incomplete labels','submodular resource allocation cardinality','model evaluation label budgets','jump system separable convex','robust optimization uncertainty budget']
with open('review/titles.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 for q in queries:
    try:
        url='https://api.openalex.org/works?'+p.urlencode(dict(filter='title.search:'+q,select='doi,title,publication_year,id',per_page=12))
        for a in json.load(u.urlopen(url,timeout=10))['results']:
            w.writerow([q,a['publication_year'],' '.join((a['title'] or '').split()),a['doi'] or a['id']])
    except Exception as e:print(q,e)
    f.flush()
    time.sleep(.5)
