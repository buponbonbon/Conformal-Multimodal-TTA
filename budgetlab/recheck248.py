import json,urllib.request as u,concurrent.futures as cf
a=json.load(open('results/E247/records.json'))
def get(pair):
 k,d=pair
 for url in ['https://api.openalex.org/works/https://doi.org/','https://api.datacite.org/dois/','https://api.crossref.org/works/']:
    try:
        j=json.load(u.urlopen(url+d,timeout=10))
        if j.get('title'):return j['title']
        if 'data' in j:return j['data']['attributes']['titles'][0]['title']
        return j['message']['title'][0]
    except Exception as e:err=str(e)
 return err
q=[(k,a[k][0]) for k in ['saito','li','goyal','kub']]
with cf.ThreadPoolExecutor(4) as p:json.dump(dict(zip([i for i,d in q],p.map(get,q))),open('results/E248/retry.json','w'),indent=1)
