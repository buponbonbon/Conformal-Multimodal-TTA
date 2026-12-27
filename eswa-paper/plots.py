import pandas as pd,numpy as np,matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Polygon
import json
from pathlib import Path
root=Path('../results')
f=pd.read_csv(root/'E245/run.csv')
f['width']=f.hi-f.lo
P='#144d57';A='#c25a33';B='#5d7786';L='#e2edef'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':B,'pdf.fonttype':42,'axes.titleweight':'bold','axes.titlecolor':P})
def save(s):
 plt.savefig(s+'.pdf',bbox_inches='tight',pad_inches=.08);plt.close()
def flow(name,labels):
 fig,ax=plt.subplots(figsize=(10,3.45));ax.axis('off');ax.set(xlim=(0,10),ylim=(0,4))
 for i,(x,y) in enumerate([(1.1,2),(3.7,3),(3.7,1),(6.3,3),(6.3,1),(8.9,2)]):
    col=P if i in [0,5] else (L if i%2 else '#f7ebe2')
    ax.add_patch(Polygon([(x-1.08,y),(x-.88,y+.76),(x+.88,y+.76),(x+1.08,y),(x+.88,y-.76),(x-.88,y-.76)],color=col))
    h,*t=labels[i].split('|')
    ax.text(x,y+.34,h,color='white' if i in [0,5] else P,weight='bold',ha='center',va='center',fontsize=10)
    ax.text(x,y-.17,'\n'.join(t),ha='center',va='center',color='white' if i in [0,5] else '#233741',fontsize=9)
 for y in [1,3]:
    for a,b in [((1.96,2+.5*(y-2)),(2.8,y-.35*(y-2))),((4.75,y),(5.26,y)),((7.2,y-.35*(y-2)),(8.06,2+.5*(y-2)))]:
        ax.annotate('',b,a,arrowprops=dict(arrowstyle='->',lw=1.4,color=B))
 save(name)
flow('pipeline',['Archive|Fixed scores|Full outcomes','Reveal rows|Choose a set|within budget','Exclude groups|Bound losses|under label flips','Lower witness|Check every|hidden count','Upper witness|Check prices|and supersets','Review|Report [L, U]|and open tests'])
flow('engine',['Midranks|Compare pairs|on shared rows','Seed|Sort normalized|loss prefixes','Prices|Reweight rows|by unmet demand','Recovery|Scan candidate|selections','Pruning|Remove redundant|group members','Replay|Check counts|and exclusions'])
order=['recovery','SCIP','highs','CBC','sat']
names=['Proposed','SCIP','HiGHS','CBC','CP-SAT']
fig,axes=plt.subplots(1,2,figsize=(9,3.1),sharey=True)
for m,ax in zip([10,20],axes):
 g=f[f.m==m].groupby('method').width.mean().loc[order]
 ax.barh(names,g,color=[P]+[B]*4,height=.58)
 for j,v in enumerate(g):ax.text(v+.11,j,f'{v:.2f}',va='center')
 ax.set(xlim=(0,8),xlabel='Mean width (decisions)',title=f'{m} comparisons')
axes[0].invert_yaxis();plt.tight_layout();save('width')
a=f[f.method=='recovery'].copy()
fig,axes=plt.subplots(1,2,figsize=(9,5.1),sharey=True)
for m,ax in zip([10,20],axes):
 for s in [0,1]:
    sub=a[(a.m==m)&(a.split==s)].sort_values('source')
    y=np.arange(18)+.16*(2*s-1)
    ax.hlines(y,sub.lo,sub.hi,color=A,lw=3)
    for x in [sub.lo,sub.hi]:ax.scatter(x,y,c=np.where(sub.width>0,A,P),s=15)
 ax.set_yticks(np.arange(18),[k.replace('default-of-credit-card-clients','default credit') for k in sub.source],fontsize=8)
 ax.set_xticks(range(0,m+1,2));ax.grid(axis='x',alpha=.2);ax.set(title=f'{m} comparisons',xlabel='Certified count interval')
axes[0].invert_yaxis();plt.tight_layout();save('pairs')
fig,axes=plt.subplots(1,2,figsize=(9,3.2))
for m,ax in zip([10,20],axes):
 for j,k in enumerate(order):
    t=f[(f.m==m)&(f.method==k)].elapsed.sort_values()
    ax.step(t,np.arange(1,37)/36,label=names[j],lw=2,color=[P,A,B,'#8062a1','#a49034'][j])
 ax.set(title=f'{m} comparisons',xlabel='Elapsed seconds',xlim=(0,2.5),ylim=(0,1.05))
axes[0].set_ylabel('Fraction returned');axes[0].legend(fontsize=8,loc='lower right');plt.tight_layout();save('timing')
a['proofs']=[len(json.loads((root/f'E245/{r.source}_{r.split}_{r.m}.json').read_text())['proof']) for r in a.itertuples()]
fig,axes=plt.subplots(1,2,figsize=(9,3.1))
for m,ax in zip([10,20],axes):
 t=a[a.m==m]
 ax.scatter(t.proofs+1,t.elapsed,c=np.where(t.width>0,A,P),alpha=.8,s=27)
 ax.set(xscale='log',xlabel='Exclusions + 1',title=f'{m} comparisons')
axes[0].set_ylabel('Elapsed seconds');plt.tight_layout();save('cost')
info=pd.read_csv(root/'E244/fit.txt',sep=' ',header=None)
with open('sources.tex','w') as out:
 for k,n,train,d,p,q,_ in info.values:
    print(str(k).replace('_',r'\_'),n,train,d,p,q,sep=' & ',end=' \\\\\n',file=out)

fig,axes=plt.subplots(1,2,figsize=(9,3.0))
for m,ax in zip([10,20],axes):
 t=f[f.m==m].pivot(index=['source','split'],columns='method',values='width')
 v=t.pop('recovery')
 gain=(t.min(axis=1)-v).groupby(level=0).mean().sort_values()
 ax.bar(range(1,19),gain,color=np.where(gain>0,P,A))
 ax.set(title=f'{m} comparisons',xlabel='Source rank within panel size',xticks=[1,5,10,15,18],ylim=(-.3, max(1,gain.max()+.5)))
 ax.axhline(0,lw=1,color=B)
axes[0].set_ylabel('Width reduction (decisions)');plt.tight_layout();save('virtual')
