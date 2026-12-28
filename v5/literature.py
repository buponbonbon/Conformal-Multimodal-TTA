# RUN 333 Targeted primary-source check for certification, convexification and explanations. Record hashes and availability. Hold priority on missing full text.
import urllib.request as u,hashlib,subprocess,json
from pathlib import Path
for title,url in [
 ('vipr','https://arxiv.org/pdf/1611.08832'),
 ('satoh','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf'),
 ('satoh-index','https://api.openalex.org/works/https://doi.org/10.1007/11811220_30'),
 ('safe','https://optimization-online.org/wp-content/uploads/2003/06/680.pdf'),
 ('mccormick','https://api.crossref.org/works/10.1007/BF01580665'),
 ('convex','https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf')]:
    try:
        raw=u.urlopen(url,timeout=12).read()
        print(title,url,hashlib.sha256(raw).hexdigest())
        if raw.startswith(b'%PDF'):
            txt=subprocess.check_output(['pdftotext','-','-'],input=raw).decode(errors='replace')
            Path('/tmp/v5-'+title+'.txt').write_text(txt)
            print(' '.join(txt.split())[:185].strip())
        elif title=='satoh-index':print(json.loads(raw)['open_access'])
        elif title=='mccormick':print(json.loads(raw)['message']['title'])
        else:print('No PDF')
    except Exception as e:print(title,type(e).__name__,str(e).strip()[:80].strip())
print('HOLD priority pending full text and assessment')
