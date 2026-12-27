import urllib.request as u,hashlib,subprocess,concurrent.futures
def get(k):
 try:
    b=u.urlopen('https://arxiv.org/pdf/'+k,timeout=20).read()
    t=subprocess.run(['pdftotext','-','-'],input=b,capture_output=True,check=True).stdout
    open('/tmp/p'+k,'wb').write(t)
    return k+' '+hashlib.sha256(b).hexdigest()+' '+str(len(t))+' '+' '.join(t.decode().split())[:115]
 except Exception as e:return k+' '+str(e)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 for s in pool.map(get,'2609.18622 1606.01530 1303.0726 2103.05331 2312.15357 1806.10660'.split()):print(s,flush=True)
