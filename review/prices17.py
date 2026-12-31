# RUN 443 Inspect published human annotation effort and price sources plus comparator methods.
import urllib.request,sys,hashlib,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def get(key):
    try:
        body=urllib.request.urlopen('https://arxiv.org/pdf/'+key,timeout=18).read()
        data=subprocess.check_output(['pdftotext','-','-'],input=body)
        Path('/tmp/ref17'+key).write_bytes(data)
        return [key,hashlib.sha256(body).hexdigest(),' '.join(data.decode().split())[:100]]
    except Exception as e:return [key,str(e)]
with ThreadPoolExecutor(6) as pool:
    for r in pool.map(get,['1508.05326','1602.08405','1708.00489','1112.5745','1504.04544','1610.08402']):print(*r)
print('Screened six documents. Manual cost compatibility check required.')
