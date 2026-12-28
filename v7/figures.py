# RUN 377 Draw exact price frontier, graphical abstract and matched controls. Verify all source keys and displayed counts.
from pathlib import Path
import sys,json
import pandas as pd
import matplotlib.pyplot as plt
out=Path('results/E'+sys.argv[1])
grid=json.loads(Path('results/E376/grid.json').read_text())
c=['#00756a','#b64c16','#495686'];ink='#15363b'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#aac0c1','text.color':ink,'axes.labelcolor':ink,'font.size':10,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(12,4.6))
fig.subplots_adjust(left=.54,bottom=.21,right=.96,top=.72)
def t(x,y,s,size,col=ink):fig.text(x,y,s,fontsize=size,color=col,weight='bold')
t(.04,.86,'When should an auditor buy labels and verify existing ones?',20)
t(.04,.74,'8 archived rows    /    4 AUROC comparisons    /    1 allowed error',12,c[0])
t(.04,.58,'At 21 cost units',15)
for i,(s,k) in enumerate(zip(['Buy only','Verify only','Buy 4 and verify 3'],grid['1-1'].values())):
    t(.04,.47-i*.1,s,13)
    t(.32,.47-i*.1,str(k[21][0])+' of 4',14,c[0] if i==2 else c[1])
assert [x[21][0] for x in grid['1-1'].values()]==[0,0,2]
for f,col,name in zip(grid.values(),c,['Base prices','Buying costs double','Verification costs double']):
    ax.step(range(37),[f['joint'][min(i,len(f['joint'])-1)][0] for i in range(37)],where='post',color=col,lw=2.4,label=name)
ax.set(xticks=[0,6,12,17,21,30,33,36],yticks=[0,1,2],xlabel='Additional budget',ylabel='Certified verdicts',ylim=(-.1,2.3))
ax.legend(frameon=False,loc='upper left',fontsize=9)
t(.04,.065,'Exact retrospective example   /   Verification fixes an archived label. A newly purchased label can still be wrong.',10)
fig.savefig(out/'graphical-abstract.pdf')
a=pd.read_csv('results/E370/curve.csv')
b=pd.read_csv('results/E371/sensitivity.csv').rename(columns={'e':'errors'})
x=a.merge(b,on=['panel','errors','budget','joint'],validate='1:1')
assert len(x)==756
fig,axes=plt.subplots(1,3,figsize=(10,3.5),sharey=True)
for ax,(e,h) in zip(axes,x.groupby('errors')):
    g=h.groupby('budget').mean(numeric_only=True)
    for col,key,l,m in zip(c,['joint','pure','uncertain'],['Joint bank','Pure bank','Joint + review error'],['o','x','^']):
        ax.plot(range(7),g[key],color=col,marker=m,label=l,ls='-' if key=='joint' else '--',ms=6)
    ax.set(xticks=range(7),xticklabels=g.index,title=f'e = {e}',ylim=(0,8.5))
    ax.grid(axis='y',alpha=.2)
axes[0].set_ylabel('Mean certified out of ten')
axes[1].set_xlabel('Additional budget (discrete levels)')
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False)
fig.tight_layout(rect=(0,0,1,.91))
fig.savefig(out/'controls.pdf')
print('PASS 756 aligned observations and exact example')
