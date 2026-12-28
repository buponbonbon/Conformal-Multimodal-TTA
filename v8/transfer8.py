# RUN 385 Independent-table stress under the frozen blind protocol. No tuning. Require six available tables and report all failures.
import sys,csv,io,hashlib,urllib.request
from concurrent.futures import ThreadPoolExecutor
import blind as b
from stats8 import analyse
from nested import *
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier
from portfolio import contrasts
specs="""
mlbench/Sonar Class -
mlbench/Ionosphere Class -
mlbench/HouseVotes84 Class -
modeldata/cells class case
modeldata/two_class_dat Class -
modeldata/attrition Attrition -
DAAG/Devore7 Sex -
Ecdat/Males union nr,year
Ecdat/RetSchool work -
Ecdat/LaborSupply kids -
Ecdat/Star read1 -
Ecdat/Unemp spell -
AER/PSID1982 union -
AER/CASchools grades district,school,county
AER/SchoolingReturns nearcollege -
MASS/shuttle use -
MASS/bacteria y ID
MASS/UScrime So -
carData/SLID sex -
carData/TitanicSurvival survived name
openintro/email spam -
openintro/loan50 homeownership -
openintro/loans_full_schema application_type -
openintro/heart_transplant survived id
openintro/gpa gender -
openintro/yrbss gender -
wooldridge/smoke restaurn -
wooldridge/crime1 narr86 -
wooldridge/wage1 female -
wooldridge/bwght male -
wooldridge/401ksole male -
wooldridge/loanapp approve action
wooldridge/recid cens durat,ldurat""".strip().splitlines()
def get(spec):
    name,target,drop=spec.split()
    try:
        raw=urllib.request.urlopen('https://vincentarelbundock.github.io/Rdatasets/csv/'+name+'.csv',timeout=12).read()
        df=pd.read_csv(io.BytesIO(raw),index_col=0).dropna(subset=[target])
        y=pd.factorize(df.pop(target),sort=True)[0]
        if drop!='-':df=df.drop(columns=drop.split(','))
        if len(y)<112 or set(y)!={0,1} or min(np.bincount(y))<5:raise ValueError('size/classes')
        tr,te=train_test_split(np.arange(len(y)),test_size=64,stratify=y,random_state=331)
        for col in df.select_dtypes(exclude='number'):
            df[col]=pd.Categorical(df[col],categories=df[col].iloc[tr].dropna().unique()).codes
        x=df.fillna(df.iloc[tr].median()).fillna(0).to_numpy(float)
        scores=[]
        for i in range(4):
            for cls in (RandomForestClassifier,ExtraTreesClassifier):
                m=cls(n_estimators=24,max_depth=5,random_state=331+i,n_jobs=1)
                scores.append(m.fit(x[tr],y[tr]).predict_proba(x[te])[:,1])
        return name,hashlib.sha256(raw).hexdigest(),contrasts(np.array(scores),[(2*i,2*i+1) for i in range(4)]),y[te]
    except Exception as exc:return name,str(exc).replace('\n',' ')[:80].strip()
b.budgets=[0,8,16,32,48,64,96];b.scan=compile_scan()
rows=[];n=0
with ThreadPoolExecutor(6) as pool:
    for result in pool.map(get,specs):
        print(*result[:2])
        if len(result)==2:continue
        name,sha,d,y=result
        for seed in (383,384,385):rows.extend(b.worker((name+'_0_4',d,y,seed),initial=44))
        n+=1
        if n==10:break
out=Path('results/E'+sys.argv[1])
df=pd.DataFrame(rows,columns='panel seed e r budget arm value fee actions reviews'.split())
df.to_csv(out/'blind.csv',index=False)
print('available',n)
if n:analyse(df,out,n*3*6*7)
if n<6:print('HOLD insufficient coverage')
