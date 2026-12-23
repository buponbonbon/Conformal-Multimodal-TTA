"""Screen PaperCopilot metadata, including submissions of mixed status.
Download https://raw.githubusercontent.com/papercopilot/paperlists/
c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9/{venue}/{file} (join lines).
"""
import csv
import json
import re
from pathlib import Path
import sys

queries = {
    'auc': [r'\bauc\b|auroc|receiver operating characteristic',r'label noise|mislabel|erroneous label|label error|label corruption|noisy label|label flip|imperfect reference|fragility index|reader stud'],
    'evaluation': [r'model ranking|model comparison|test set|model selection|benchmark ranking',r'active testing|active evaluation|active model selection|label error|label correction|test label noise|relabeling budget'],
    'certificate': [r'sufficient reason|abductive explanation|contrastive explanation|sufficient explanation',r'complexity|hitting set|hardness|perceptron|linear classifier|minimum size|minimum cardinality'],
    'title': [r'fragility index|test label error|test set label|active testing|active model selection|explorable uncertainty|sufficient reason|robustness of model ranking|imperfect reference|multi reader multi case|\bmrmc\b']
}
out = Path('results/E013')
out.mkdir(parents=True,exist_ok=False)
with (out/'sources.csv').open('w',newline='') as fs, (out/'hits.csv').open('w',newline='') as fh:
    source = csv.writer(fs,lineterminator='\n')
    hit = csv.writer(fh,lineterminator='\n')
    source.writerow(['file','with_title','with_abstract'])
    hit.writerow(['file','status','queries','title'])
    for path in sorted(Path(sys.argv[1]).glob('*.json')):
        rows = json.loads(path.read_text())
        nt = na = 0
        for row in rows:
            title = ' '.join((row.get('title') or '').split())
            if not title:
                continue
            nt += 1
            abstract = str(row.get('abstract') or '').strip()
            na += bool(abstract)
            matches = []
            for category,patterns in queries.items():
                text = title if category=='title' else title+' '+abstract
                if all(re.search(p,text.lower().replace('-',' ')) for p in patterns):
                    matches.append(category)
            if matches:
                hit.writerow([path.name,row.get('status'),'+'.join(matches),title])
        source.writerow([path.name,nt,na])
