import json,re,subprocess,urllib.request as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
q={'kub':'https://arxiv.org/pdf/2609.18622','auc':'https://arxiv.org/pdf/2612.01729','active':'https://proceedings.mlr.press/v139/kossen21a/kossen21a.pdf','context':'https://proceedings.neurips.cc/paper_files/paper/2024/file/5966e7c5c017d8449d215faeb1db4173-Paper-Conference.pdf','goyal':'https://api.datacite.org/dois/10.5281/zenodo.23812960','guide':'https://www.sciencedirect.com/journal/expert-systems-with-applications/publish/guide-for-authors'}
def get(k):
 try:
    data=u.urlopen(q[k],timeout=14).read()
    if k=='guide':return [len(data),re.findall('<title>.*?</title>',data.decode(errors='ignore'))[:1]]
    text=json.loads(data)['data']['attributes']['descriptions'][0]['description'] if k=='goyal' else subprocess.check_output(['pdftotext','-','-'],input=data).decode()
    Path('/tmp/eswa-'+k).write_text(text)
    return [len(text),{word:text.lower().count(word) for word in ('reuse','incremental','version','certificate','auroc')}]
 except Exception as e:return str(e)
with ThreadPoolExecutor(4) as p:Path('results/E195/sources.json').write_text(json.dumps({q[k]:v for k,v in zip(q,p.map(get,q))},indent=1)+'\n')
