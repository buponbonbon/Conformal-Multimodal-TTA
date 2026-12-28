# RUN 318b Diagnose parser failures before evaluating any external outcomes.
from newdata import *
for i in (0,2,3):
    src,slug,file=sources[i]
    raw=urllib.request.urlopen(f'https://archive.ics.uci.edu/static/public/{src}/{slug}.zip',timeout=18).read()
    z=zipfile.ZipFile(io.BytesIO(raw))
    print(src,z.namelist()[:10])
    for f in z.namelist():
        if f.lower().endswith('.arff'):print(z.read(f)[:80])
print('Archive layout only')
