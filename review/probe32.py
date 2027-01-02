# RUN 553 Parallel check of overlap records and public worker-time archives.
import urllib.request as u,concurrent.futures as cf,json,re
urls=['https://api.crossref.org/works/'+k for k in ['10.1007/978-1-4684-2001-2_9','10.1016/0743-1066(84)90014-1','10.1145/322234.322238']]+['https://api.datacite.org/dois/10.48550/arXiv.'+k for k in '2611.26770 2609.18622 2611.01712 2612.28508'.split()]+['https://api.github.com/repos/'+p+'/git/trees/'+b+'?recursive=1' for p,b in [('nyu-mll/chaosNLI','master'),('glample/fastText','master'),('google-research-datasets/upperbound-annotations','main'),('Gorilla-Lab-SCUT/ViT-Crowd','main'),('Toloka/crowd-kit','main'),('jhessel/NYCC_Caption_Contest','main'),('kara-trimble/Beyond-the-Forms','main'),('epfl-dlab/wiki_ai','master'),('ucbdrive/bdd100k','master'),('allenai/real-toxicity-prompts','master'),('josephrocca/annotator','main'),('google-research-datasets/uncertainty-baselines','main')][:1]+[('Toloka/crowd-kit','main'),('google-research-datasets/GoEmotions','master'),('epfl-dlab/wiki_ai','master'),('AmazonScience/Mechanical-Turk-Data','main'),('computationalpsychology/jaegerlab','master')]]
def check(url):
 try:
    r=json.load(u.urlopen(url,timeout=12))
    if 'tree' in r:return url,[x['path'] for x in r['tree'] if 'dataset' in x['path']][:14]
    if 'message' in r:return url,r['message']['title']
    a=r['data']['attributes'];return a['titles'],a['relatedIdentifiers']
 except Exception as e:return url,str(e)
with cf.ThreadPoolExecutor(8) as ex:
 for row in ex.map(check,urls):print(row)
print('Registry results are partial. No time or fee inferred from dataset names.')
