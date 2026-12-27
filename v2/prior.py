import json
from urllib.request import urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor

queries = ['label budget certificates model choice AUC',
           'parametric hitting set minimal conflicts explanations',
           'proof logging maximum feasible subsystem',
           'minimal contrastive explanations hitting set classifier']

def lookup(job):
    db, q = job
    try:
        if db == 'crossref':
            url = 'https://api.crossref.org/works?' + urlencode({'query':q,'rows':5,'select':'title,DOI'})
            with urlopen(url, timeout=12) as r:
                return json.load(r)['message']['items']
        url = 'https://api.openalex.org/works?' + urlencode({'search':q,'per_page':5,'select':'title,doi'})
        with urlopen(url, timeout=12) as r:
            return json.load(r)['results']
    except Exception as e:
        return str(e)

def screen():
    jobs = [(db,q) for db in ('crossref','openalex') for q in queries]
    with ThreadPoolExecutor(4) as pool:
        return {str(k):v for k,v in zip(jobs,pool.map(lookup,jobs))}
