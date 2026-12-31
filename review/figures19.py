import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import pandas as pd,numpy as np
plt.rcParams.update({'pdf.fonttype':42,'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
ink='#163340'; teal='#00786d'; rust='#a84215'; pale='#def1ed'; blue='#e2eef5'
def draw(out):
    f,a=plt.subplots(figsize=(8,3.55))
    a.set(xlim=(0,100),ylim=(0,43));a.axis('off')
    def txt(x,y,s,col=ink,bold=False,size=10):
        a.text(x,y,s,color=col,ha='center',va='center',weight='bold' if bold else 'normal',fontsize=size)
    def node(x,y,w,label,bg):
        u=w/2
        a.add_patch(Polygon([(x-u,y),(x-u+1.6,y+3),(x+u-1.6,y+3),(x+u,y),(x+u-1.6,y-3),(x-u+1.6,y-3)],fc=bg,ec=ink,lw=1))
        txt(x,y,label,bold=True)
    def arrow(x,y,u,v,style='-',c=ink):
        a.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.25,color=c,ls=style,shrinkA=0,shrinkB=1))
    txt(21,40,'Reference policy',ink,True,12);txt(78,40,'Candidate policy',teal,True,12)
    node(7,24,13,'Ask x',blue);node(22,18,13,'Ask y',blue)
    node(92,24,14,'Ask y',pale)
    for y,l in [(33,'0∗   |   1'),(23,'10   |   2'),(12,'11   |   3')]:node(39,y,16,l,blue)
    for y,l in [(30,'∗0   |   2'),(16,'∗1   |   3')]:node(70,y,16,l,pale)
    for x,y,u,v,r in [(10,27,31,33,0),(11,21,16,19,1),(28,19,31,23,0),(28,16,31,12,1),(86,26,78,30,0),(86,22,78,16,1)]:
        arrow(x,y,u,v);txt((x+u)/2,(y+v)/2+1.65,str(r),size=9)
    for y,v in [(33,30),(33,16),(23,30),(12,16)]:arrow(47,y,62,v,'--',teal)
    txt(50,5.6,'Leaf label = replies (x, y)  |  certified count       ∗ = unqueried reply',ink,False,10)
    txt(50,1.6,'Dashed links join compatible leaves. The count increases for 00 and 01.',teal,True,10)
    f.subplots_adjust(0,0,1,1);f.savefig(out/'compat.pdf');plt.close(f)
    x=pd.read_csv('results/E466/cells.csv')
    x['gain']=x.tree-x.base
    fig,ax=plt.subplots(figsize=(7.6,2.55))
    g=x.groupby(['price','budget']).gain.sum().unstack().loc[['cheap','mix','expensive']]
    ax.imshow(g,cmap='GnBu',aspect='auto',vmin=0,vmax=max(1,g.max().max()))
    ax.set_xticks(range(4),g.columns);ax.set_yticks(range(3),['4 / 1','Mixed','1 / 4'])
    ax.set_xlabel('Budget');ax.set_ylabel('Buy / review')
    for (i,j),v in np.ndenumerate(g.values):ax.text(j,i,str(v),ha='center',va='center',weight='bold',color='white' if v>g.max().max()*.55 else ink)
    fig.tight_layout();fig.savefig(out/'grid.pdf');plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.6,3.1))
    for name,c,marker in [('cheap',teal,'o'),('mix',ink,'s'),('expensive',rust,'^')]:
        g=(x.tree_ms/x.base_ms)[x.price==name].sort_values()
        ax.step(g,np.arange(1,len(g)+1)/len(g),color=c,label={'cheap':'4 / 1','mix':'Mixed','expensive':'1 / 4'}[name],marker=marker,markevery=95,ms=4)
    ax.axvline(2,color='gray',ls='--');ax.legend(frameon=False,title='Buy / review',loc='lower right')
    ax.set(xscale='log',xlabel='Decision time relative to B+ (log scale)',ylabel='Cumulative fraction')
    ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(out/'timing.pdf');plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.6,4.3))
    g=x.groupby([x.source.str.split('/').str[0],'seed']).gain.mean().unstack()
    g=g.loc[g.mean(axis=1).sort_values().index]
    for i,(k,c,m) in enumerate([(1901,teal,'o'),(1902,rust,'^')]):
        ax.scatter(np.arange(len(g))+i*.22-.11,g[k],color=c,marker=m,label=str(k),s=27)
    ax.set_xticks(range(len(g)),g.index,rotation=60,ha='right',fontsize=9)
    ax.set_ylabel('Mean additional decisions');ax.legend(frameon=False,title='Seed');ax.grid(axis='y',alpha=.2)
    fig.tight_layout();fig.savefig(out/'packages.pdf');plt.close(fig)
