exec(open('neuro/ce_refs.py').read().split('with cf.Thread')[0])
items=['10.1007/s11238-017-9606-z','10.48550/arxiv.0809.0519','10.48550/arxiv.2604.02611','10.1145/2876506','10.3390/math14234479']
def run(d):
 m=get(d)
 try:
    x=json.load(u.urlopen('https://api.openalex.org/works/https://doi.org/'+d,timeout=10))
    a=x.get('abstract_inverted_index') or {}
    s=' '.join(w for _,w in sorted((j,w) for w,js in a.items() for j in js))
    if s:Path('/tmp/g148-'+d.split('/')[-1]).write_text(s)
 except Exception:pass
 return m
with cf.ThreadPoolExecutor(3) as pool:Path('results/E148/meta.json').write_text(json.dumps(dict(zip(items,pool.map(run,items))),indent=2)+'\n')
