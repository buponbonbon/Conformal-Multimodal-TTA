exec(open('neuro/ce_refs.py').read().split('with cf.Thread')[0])
more=['10.1109/smc63593.2026.11788414','10.46298/dmtcs.15917','10.1016/j.dam.2017.10.022','10.1016/j.disc.2024.113954','10.48550/arxiv.1003.3967','10.5281/zenodo.25139963','10.48550/arxiv.2004.06298']
def abstract(d):
 try:
    x=json.load(u.urlopen('https://api.openalex.org/works/https://doi.org/'+d,timeout=12))
    a=x.get('abstract_inverted_index') or {}
    s=' '.join(w for _,w in sorted((j,w) for w,js in a.items() for j in js))
    if s:Path('/tmp/ce-'+d.split('/')[-1]).write_text(s)
    return [x.get('title'),len(s)]
 except Exception as e:return str(e)
with cf.ThreadPoolExecutor(3) as pool:
 path=Path('results/E140')
 (path/'meta.json').write_text(json.dumps(dict(zip(more,pool.map(get,more))),indent=1)+'\n')
 (path/'coverage.json').write_text(json.dumps(dict(zip(more+ids,pool.map(abstract,more+ids))),indent=1)+'\n')
