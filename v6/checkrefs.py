# RUN 362 Verify Zenodo package metadata and attempt open manuscript read. Parallel conflict and robustness summaries. No claim from unavailable text.
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import urllib.parse,urllib.request as u,json,hashlib,csv,sys,io,zipfile,subprocess
def check(url):
    try:
        raw=u.urlopen(url,timeout=12).read()
        data=json.loads(raw)
        r=[url,hashlib.sha256(raw).hexdigest()]
        if 'data' in data:
            r.append(data['data']['attributes']['descriptions'][0]['description'])
        else:
            entries=data.get("files",data)
            if isinstance(entries,dict):entries=list(entries['entries'].values())
            for obj in entries:
                key=obj['key']
                r.append(key)
                if not key.lower().endswith(('.pdf','.zip')) or obj.get('size',0)>50000000:continue
                src='https://zenodo.org/api/records/23812960/files/'+urllib.parse.quote(key)+'/content'
                try:
                    body=u.urlopen(src,timeout=15).read()
                    if key.lower().endswith('.zip'):
                        z=zipfile.ZipFile(io.BytesIO(body))
                        pdfs=[z.read(f) for f in z.infolist() if f.filename.endswith('.pdf') and f.file_size<10000000][:5]
                    else:pdfs=[body]
                    for pdf in pdfs:
                        digest=hashlib.sha256(pdf).hexdigest()
                        text=subprocess.check_output(['pdftotext','-','-'],input=pdf)
                        Path('/tmp/goyal6'+digest).write_bytes(text)
                        r.append(digest)
                except Exception as e:r.append(str(e)[:100])
        return r
    except Exception as e:return [url,str(e)[:100]]
with ThreadPoolExecutor(3) as pool:
    jobs=[pool.submit(check,url) for url in ['https://zenodo.org/api/records/23812960','https://api.datacite.org/dois/10.5281/zenodo.23812960','https://zenodo.org/api/records/23812960/files']]
    with open('results/E356/conflicts.csv') as f:
        lengths=[int(r['joint'])-int(r['minimal_start']) for r in csv.DictReader(f)]
        assert min(lengths)>0 and len(lengths)==36
        print('interval sizes min max total',min(lengths),max(lengths),sum(lengths))
    with open('results/E347/curve.csv') as f:
        rows=list(csv.DictReader(f))
        for m in [10,20]:
            gaps=[int(r['hi'])-int(r['lo']) for r in rows if r['name'].endswith('_'+str(m))]
            print(m,len(gaps),gaps.count(0),sum(gaps))
    data=[j.result() for j in jobs]
    Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(data,indent=2))
    print('DONE source status',*[str(v[1])[:36] for v in data])
