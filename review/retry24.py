# RUN 505b Retry unresolved works via alternate metadata and check publication versions.
import json,sys,time,urllib.request as u,re
from pathlib import Path
x=json.load(open('results/E505/metadata.json'))
res={}
for i,(url,s) in enumerate(x.items(),1):
    if i==18:url='https://arxiv.org/abs/1003.3967'
    elif i==20:url=list(x)[42]
    elif i==42:url='https://www.elsevier.com/journals/expert-systems-with-applications/0957-4174/guide-for-authors'
    elif not str(s).startswith('HTTP'):continue
    doi=url.split('doi.org/')[-1]
    for link in ([url] if i in (18,20,42) else ['https://api.openalex.org/works/'+url,'https://api.crossref.org/works/'+doi]):
        try:
            raw=u.urlopen(link,timeout=10).read().decode()
            if i in (18,42):v=re.findall('<title[^>]*>(.*?)</title>',raw,re.S|re.I)[0]
            elif i==20:v=json.loads(raw)['data']['attributes']['titles']
            else:
                a=json.loads(raw);a=a.get('message',a)
                v={k:a.get(k) for k in ('title','biblio','publication_year','volume','page','abstract')}
            res[i]=v;break
        except Exception as e:res[i]=str(e)
    print(i,str(res[i])[:128].strip())
Path('results/E'+sys.argv[1]+'/retry.json').write_text(json.dumps(res,indent=2))
print('Reviewed',len(res),'follow-up records')
