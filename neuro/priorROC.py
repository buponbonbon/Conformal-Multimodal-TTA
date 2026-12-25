import urllib.request as u,urllib.parse as p,json,concurrent.futures as cf
queries=['active evaluation classifier AUC label efficient','adaptive testing area under ROC curve','adaptive model selection label budget','stochastic score classification adaptivity gap']
def search(q):
 try:
    x=json.load(u.urlopen('https://api.openalex.org/works?'+p.urlencode({'search':q,'per_page':12,'select':'title,doi,publication_year'}),timeout=15))
    return x['results']
 except Exception as e:return str(e)
with cf.ThreadPoolExecutor(2) as pool,open('results/E136/prior.json','w') as f:
 json.dump(dict(zip(queries,pool.map(search,queries))),f,indent=2)
 f.write('\n')
