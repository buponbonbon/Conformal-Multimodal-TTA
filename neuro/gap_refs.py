import urllib.request as u,urllib.parse as p,json,concurrent.futures as cf
queries=['stochastic boolean function evaluation threshold equal costs adaptivity','threshold functions Banzhaf desirability complete simple games','adaptive nonadaptive stochastic score classification unit costs','budgeted function evaluation decision trees boolean certification','stochastic knapsack testing k of n optimal testing strategies']
def search(q):
 try:
    x=json.load(u.urlopen('https://api.openalex.org/works?'+p.urlencode({'search':q,'per_page':12,'select':'title,doi,publication_year'}),timeout=15))
    return x['results']
 except Exception as e:return str(e)
with cf.ThreadPoolExecutor(2) as pool,open('results/E145/prior.json','w') as f:
 json.dump(dict(zip(queries,pool.map(search,queries))),f,indent=2)
 f.write('\n')
