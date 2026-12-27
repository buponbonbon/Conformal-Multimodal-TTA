import urllib.request as u,json,concurrent.futures as cf
refs={'iis':'10.1007/s10107-002-0363-5','proof':'10.1609/aaai.v35i5.16494','highs':'10.1007/s12532-017-0130-5','rf':'10.1023/A:1010933404324','extra':'10.1007/s10994-006-6226-1','adaptive':'10.1287/opre.2019.1889','stoch':'10.1007/978-3-031-18367-6_10','cert':'10.1016/S0304-3975(01)00144-X','mip':'10.1007/s12532-017-0129-y','scip':'10.1007/s12532-023-00243-9'}
def get(k):
 try:
    j=json.load(u.urlopen('https://api.crossref.org/works/'+refs[k],timeout=15))['message']
    return {p:j.get(p) for p in ['title','author','container-title','DOI','published','volume','page']}
 except Exception as e:return str(e)
with cf.ThreadPoolExecutor(3) as pool:json.dump(dict(zip(refs,pool.map(get,refs))),open('results/E244/meta.json','w'),indent=1)
