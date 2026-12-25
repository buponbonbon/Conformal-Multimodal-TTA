from pathlib import Path
import urllib.request as u,json,concurrent.futures,sys
urls=['https://api.crossref.org/works/'+x for x in ['10.1002/bimj.201800240','10.1093/mnrasl/slac120','10.1016/j.orl.2026.107586','10.1007/978-3-319-59250-3_13','10.1016/j.eswa.2024.124799']]
urls+=['https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1002/bimj.201800240&resultType=core&format=json','https://proceedings.mlr.press/v108/fathony20a/fathony20a.bib','https://www.jmlr.org/papers/v15/waegeman14a.bib']
def get(t):
 i,url=t
 try:
  data=u.urlopen(url,timeout=20).read()
  Path('/tmp/dcref'+str(i)).write_bytes(data)
  if i<5:
   a=json.loads(data)['message']
   print(i,[a.get(k) for k in ('title','container-title','volume','issue','page','published-print','DOI')],[x.get('family') for x in a['author']],flush=True)
   return url+'\t'+a['title'][0]
  return url+'\tOK'
 except Exception as e:return url+'\t'+str(e)
with concurrent.futures.ThreadPoolExecutor(3) as p:(Path('results')/sys.argv[1]/'refs.tsv').write_text('\n'.join(p.map(get,enumerate(urls)))+'\n')
