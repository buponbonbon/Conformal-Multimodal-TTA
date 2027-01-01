# RUN 548 Check nearest works and time-calibration publication records concurrently.
import urllib.request as u,urllib.parse as q,json,concurrent.futures as cf,re,sys
from pathlib import Path
titles="""Who Should Verify? Reviewer Selection with Partial Information and Outcome Audits
How Many Labels Does Model Choice Need? Certificates and Budgets for Selective Prediction
Certifying Remaining AUC with Selective Verification
When Disagreement Labels Do Not Identify F1 Rankings
How Many Rounds Does a Macro-F1 Comparison Need?
When Can Randomization and Time Forecasts Help Exact Model Comparison?
ActiveLab: Active Learning with Re-Labeling by Multiple Annotators""".splitlines()
ids='2611.26770 2609.18622 2612.01729 2611.01712 2612.24360 2612.28508 2301.11856'.split()
def query(z):
 i,url=z
 try:
    s=u.urlopen(url,timeout=14).read()
    if i.endswith('dc'):v=json.loads(s)['data']['attributes'];return (i,v['titles'],v['relatedIdentifiers'])
    if i.endswith('cr'):return (i,[(w.get('title'),w.get('DOI')) for w in json.loads(s)['message']['items']][:2])
    if i.endswith('oa'):return (i,[(w['title'],w['doi']) for w in json.loads(s)['results']][:2])
    if i.endswith('ar'):return (i,re.findall('(?:citation_(?:title|journal_title|doi)|journal-ref|class="jref")[^\n]{0,180}',s.decode())[:6])
    return (i,json.loads(s)['message']['title'])
 except Exception as e:return (i,str(e))
urls=[]
for j,t in enumerate(titles):
 for k,url in [('dc','https://api.datacite.org/dois/10.48550/arXiv.'+ids[j]),('cr','https://api.crossref.org/works?rows=3&query.title='+q.quote(t)),('oa','https://api.openalex.org/works?per_page=3&search='+q.quote(t)),('ar','https://arxiv.org/abs/'+ids[j])]:urls.append((str(j)+k,url))
urls.append(('split','https://api.crossref.org/works/10.1080/01621459.2017.1307116'))
with cf.ThreadPoolExecutor(12) as ex:
 for v in ex.map(query,urls):print(v)
print('Seven title checks logged. Failures and missing journal links are inconclusive.')
