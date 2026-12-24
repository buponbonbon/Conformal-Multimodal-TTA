import urllib.parse as p,urllib.request as u,json,csv,time
queries=['parity separable convex integer optimization Graver basis','discrete infimal convolution convex sequences','jump systems separable convex minimization','robust model selection classifier label errors certificate','AUC label flipping attack robustness ranking','robust ROC evaluation imperfect labels bounds','AUC test label corruption worst case','selective verification AUC bounds','label complexity model comparison certificates selective prediction','budgeted uncertainty price of robustness','label efficient model selection active evaluation','AUROC rank sum misclassification bounds','certified model ranking label errors']
with open('review/search.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['query','year','title','identifier'])
 for q in queries:
    try:
        url='https://api.openalex.org/works?'+p.urlencode(dict(search=q,select='doi,title,publication_year,id',per_page=15))
        for a in json.load(u.urlopen(url,timeout=12))['results']:
            w.writerow([q,a['publication_year'],' '.join((a['title'] or '').split()),a['doi'] or a['id']])
    except Exception as e:print(q,e)
    f.flush()
    time.sleep(.5)
