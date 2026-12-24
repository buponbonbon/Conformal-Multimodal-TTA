import csv,json,urllib.request as req,urllib.parse as enc,time,concurrent.futures as cf
from pathlib import Path
def get(base,**kw):
    url=base+('?'+enc.urlencode(kw) if kw else '')
    for i in range(3):
        try:return json.load(req.urlopen(url,timeout=16))
        except Exception as e:
            if i==2:raise
            time.sleep(2+i)
def audit():
    with open('results/E058/registry.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['key','doi','title','venue','year','pages','author'])
        for r in csv.DictReader(open('paper/doi-audit.csv')):
            try:
                url='https://api.crossref.org/works'
                if r['DOI']:items=[get(url+'/'+r['DOI'])['message']]
                else:items=get(url,**{'query.title':r['title'],'rows':3})['message']['items']
                for a in items:
                    w.writerow([r['key'],a['DOI'],' '.join(a.get('title',[])+a.get('subtitle',[])),a.get('container-title',[''])[0],a['published']['date-parts'][0][0],a.get('page',''),a.get('author',[{}])[0].get('family','')])
            except Exception as e:print('registry',r['key'],e,flush=True)
            f.flush()
            time.sleep(.4)
def search():
    qs=['"AUC" "label flipping" robustness','"area under the ROC curve" misclassification bounds imperfect reference','"AUROC" "label errors" robustness evaluation','"AUC" "active testing" model evaluation','"AUC" "verification bias" partial identification','"adversarial" "AUC" label corruption bounds','"sufficient reasons" "robust" explanations cardinality','"minimum" "certificate complexity" partial assignments','"AUC" "active evaluation" classifier comparison','"fragility index" ROC classification','"AUC" label noise partial identification','test set label errors model ranking stability','adversarial relabeling ROC curve','AUC robustness label poisoning ranking','"active model comparison" labeling budget','"AUC" confidence sequences active sampling']
    with open('results/E059/openalex.tsv','w') as f:
        for q in qs:
            try:
                data=get('https://api.openalex.org/works',search=q,select='title,doi,publication_year,id',**{'per_page':20})
                for a in data['results']:print(q,a['publication_year'],a['title'],a['doi'] or a['id'],sep='\t',file=f)
            except Exception as e:print('OA',q,e,flush=True)
            f.flush()
            time.sleep(.5)
def med():
    for journal in ['','IEEE J Biomed Health Inform','J Biomed Inform','Stat Med']:
        qs=['TITLE_ABS:("label noise" OR "imperfect reference" OR "label errors" OR "noisy labels" OR "verification bias")','TITLE_ABS:("AUROC" OR "AUC") AND TITLE_ABS:("bias" OR "model evaluation" OR "misclassification" OR "robustness")'] if journal else ['TITLE_ABS:("ROC" OR "AUC") AND TITLE_ABS:("imperfect reference standard" OR "label noise" OR "label flips" OR "active testing" OR "noisy labels")','TITLE_ABS:("fragility index" OR "label error") AND TITLE_ABS:("AUC" OR "AUROC" OR "model comparison")']
        with open(('results/E061/'+journal if journal else 'results/E059/europepmc')+'.tsv','w') as f:
            for q in qs:
                if journal:q+=' AND JOURNAL:"'+journal+'" AND FIRST_PDATE:[2019-01-01 TO 2026-12-24]'
                try:
                    data=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search',query=q,format='json',pageSize=70)
                    for a in data['resultList']['result']:print(a.get('pubYear'),a.get('title'),a.get('doi'),a.get('journalTitle'),sep='\t',file=f)
                except Exception as e: print(e,flush=True)
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(lambda x:x(),[audit,search,med]))

# Supplementary title search
queries=['AUC label noise','ROC imperfect gold standard','ROC imperfect reference','AUC label corruption','label efficient model comparison','active testing evaluation','partial identification ROC','label errors model evaluation','AUC noisy labels','bounds AUC missing','active evaluation classifiers','verification bias ROC','adversarial label flips AUC','minimal sufficient explanations robust','robust sufficient reasons','partial labels performance bounds','AUC selective verification','estimating AUC noisy','ROC misclassified','certifying model rankings','AUC with missing labels']
with open('results/E060/title.tsv','w') as f:
 for q in queries:
    try:
        data=get('https://api.openalex.org/works',filter='title.search:'+q,select='title,doi,publication_year,id',**{'per_page':12})
        for a in data['results']:print(q,a['publication_year'],a['title'],a['doi'] or a['id'],sep='\t',file=f)
    except Exception as e:print(q,e)
    f.flush()
    time.sleep(.4)
