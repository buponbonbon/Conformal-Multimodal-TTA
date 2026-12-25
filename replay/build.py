import json,pathlib
P=pathlib.Path
hashes={s.split()[1]:s.split()[0] for s in P('claims/inputs.sha256').read_text().splitlines() if s.split()[1].startswith('rsna')}
code=P('replay/check.js').read_text()+'\nconst hashes='+json.dumps(hashes)+',original='+P('results/E075/certificate.json').read_text()
P('replay/index.html').write_text(P('replay/template.html').read_text().replace('/*CODE*/',code))
