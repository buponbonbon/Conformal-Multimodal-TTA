from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'pdf.fonttype':42,'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
def draw(root):
 x=pd.read_csv('results/E541/paired.csv')
 g=x.groupby('budget')
 z=g.lo.apply(lambda v:(v==0).sum())*0+g.apply(lambda a:((a.lo==0)&(a.hi==0)).sum())
 exact=g.apply(lambda a:(a.lo==a.hi).sum())
 u=g.hi.sum()-g.lo.sum();h=g.hybrid.sum()-g.lower9.sum()
 f,a=plt.subplots(figsize=(9.6,3.3))
 a.set(xlim=(-110,1350),ylim=(5.85,-1.35));a.axis('off')
 y=np.arange(6)
 for j in y:
    a.text(-22,j,str(z.index[j]),ha='right',va='center')
    if j==2:a.axhspan(1.57,2.43,color='.91')
 for val,left,col in [(z,0,'#272727'),(exact-z,z,'#868686'),(648-exact,exact,'#dedede')]:
    a.barh(y,val,left=left,color=col,height=.60,edgecolor='.28',lw=.5)
 for t,x0 in zip(['Budget','Status of 648 cases','Zero','Positive','Open','Old gap','New gap'],[-53,324,726,850,967,1110,1280]):
    a.text(x0,-.95,t,ha='center',weight='bold',fontsize=9)
 for data,x0 in zip([z,exact-z,648-exact,h/648,u/648],[726,850,967,1110,1280]):
    for j,v in enumerate(data):
        a.text(x0,j,str(int(v)) if x0<1000 else f'{v:.2f}',ha='center',va='center',weight='bold' if j==2 else 'normal')
 a.hlines([-.62,5.55],-110,1350,color='.3',lw=.7)
 f.savefig(root/'outcomes.pdf',bbox_inches='tight',pad_inches=.08);plt.close(f)
 b=pd.read_csv('results/E544c/field.csv')
 f,a=plt.subplots(figsize=(8.7,3.2))
 for typ,marker,col in [('ordered','o','0.15'),('unit','s','0.48')]:
    s=b[(b.weights==typ)&(b.margin==10)].groupby('penalty')
    for k,ls,title in [('strict_fixed','-','fixed batch'),('strict_uniform','--','common limit')]:
        v=s[k].sum()/92.16
        a.plot(v.index,v,marker=marker,color=col,ls=ls,lw=1.6,ms=6,label=('Ordered' if typ=='ordered' else 'Equal')+' weights vs. '+title)
 a.set(xticks=[1,2,4],ylim=(-3,80),xlabel='Penalty per unit of lost decision weight',ylabel='Strict improvement (%)')
 a.grid(axis='y',color='.87');a.legend(loc='center left',bbox_to_anchor=(1.02,.5),frameon=False,fontsize=9)
 f.savefig(root/'risk.pdf',bbox_inches='tight',pad_inches=.1);plt.close(f)
if __name__=='__main__':draw(Path('.'))
