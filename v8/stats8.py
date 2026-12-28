# RUN 384 Source-paired familywise intervals, win/tie/loss, sensitivity and hindsight envelope.
import pandas as pd,numpy as np,sys
from pathlib import Path
def analyse(x,out,expected):
    idx=['panel','seed','e','r','budget']
    p=x.pivot(index=idx,columns='arm',values='value')
    assert len(p)==expected and not p.isna().any().any() and len(p.columns)==8
    p['envelope']=p.drop(columns='adaptive').max(axis=1)
    p.reset_index().groupby(['e','r','budget'])[list(p)].mean().to_csv(out/'means.csv',float_format='%.6f')
    p=p.reset_index()
    p['source']=p.panel.str.rsplit('_',n=2).str[0]
    g=p.groupby(['e','r','source','panel','seed']).sum(numeric_only=True).drop(columns='budget').groupby(level=[0,1,2]).mean()
    g.to_csv(out/'by_source.csv',float_format='%.6f')
    rows=[]
    for (e,r),block in g.groupby(level=[0,1]):
        draws=np.random.default_rng(384).integers(len(block),size=(20000,len(block)))
        print(e,r,'mean',block.mean().round(3).to_dict())
        for arm in block:
            if arm=='adaptive':continue
            diff=(block.adaptive-block[arm]).to_numpy()
            a=.025/(42 if arm!='envelope' else 1)
            lo,hi=np.quantile(diff[draws].mean(1),[a,1-a])
            rows.append([e,r,arm,diff.mean(),lo,hi,(diff>0).sum(),(diff==0).sum(),(diff<0).sum()])
    df=pd.DataFrame(rows,columns='e r comparator delta low high win tie loss'.split())
    df.to_csv(out/'paired.csv',index=False,float_format='%.7f')
    assert len(df)==48
    passed=sum(df[df.comparator!='envelope'].low>0)
    print('PASS' if passed==42 else 'HOLD',passed,'of 42 lower bounds positive')
if __name__=='__main__':
    analyse(pd.read_csv('results/E383/blind.csv'),Path('results/E'+sys.argv[1]),4536)
