from pathlib import Path
import urllib.request,hashlib,subprocess,json,numpy as np,sys
def fresh(sources):
 for name,paths,sep,start,c in [
 ('ecoli',['ecoli/ecoli.data'],None,1,-1),('yeast',['yeast/yeast.data'],None,1,-1),
 ('balance',['balance-scale/balance-scale.data'],',',0,0),
 ('segment',['image/segmentation.data'],',',0,0),
 ('vehicle',['statlog/vehicle/xa'+i+'.dat' for i in 'abcdefghi'],None,0,-1),
 ('wave',['waveform/waveform.data.Z'],',',0,-1)]:
  try:
   rows=[]
   for path in paths:
    raw=urllib.request.urlopen('https://archive.ics.uci.edu/ml/machine-learning-databases/'+path,timeout=18).read()
    sources[path]=hashlib.sha256(raw).hexdigest()
    if path.endswith('.Z'):raw=subprocess.check_output(['gzip','-dc'],input=raw)
    rows.extend(s.split(sep) for s in raw.decode().splitlines() if s.strip() and not s.startswith(';') and not s.startswith('REGION-'))
   v=np.array(rows)
   X=(v[:,start:-1] if c==-1 else v[:,1:]).astype(float)
   assert len(X)==dict(ecoli=336,yeast=1484,balance=625,segment=210,vehicle=846,wave=5000)[name]
  except Exception as e:sources[name]=str(e);continue
  for j in np.unique(v[:,c]):
   y=(v[:,c]==j).astype(int)
   if min(y.sum(),len(y)-y.sum())>=20:yield name,j,X,y
def summary(rows):
 R=[r for r in rows if r['limit']<r['n']]
 M=[r for r in R if r['strong']]
 assert all(r['plan'] and r['plan']<=r['strong'] for r in M)
 for d in ['ALL']+sorted(set(r['dataset'] for r in R)):
  t=[r for r in R if d=='ALL' or r['dataset']==d]
  m=[r for r in M if d=='ALL' or r['dataset']==d]
  print(d,len(t),'plans,abs,equal,strong',*[sum(bool(r[k]) for r in t) for k in ['plan','absolute','equal','strong']],'costs',sum(r['plan'] for r in m),sum(r['strong'] for r in m),'errors',sum(r['plan']*r['bp']>=10000 for r in m),'unknown',sum(r['status']=='unknown' for r in t),flush=True)
src=Path('transfer/test.py').read_text()
src=src.replace("[('old',tables()),('extension',extra())]","[('fresh',fresh(sources))]").replace("['old','extension']","['fresh']")
src=src.replace(' tests=0',""" ctrl=Path('gate/planner.js').read_text().replace('function audit(', 'function control(').replace('[50,25,75,10,90,0,100,35,65,45,55,30,70]', '[50]')
 p.add_script_tag(content=ctrl)
 tests=0""")
src=src.replace('    r["simple_exclusion"]=False','''    r['strong']=p.evaluate('([x,b,k])=>control(x,b,k).adaptive',[data,r['bp'],r['limit']])
    if r['baseline']=='excluded':assert not all(passes(d.astype(int),z,np.ones(len(z),bool),0) for d in D)
    r["simple_exclusion"]=False''')
exec(src)
summary(rows)
