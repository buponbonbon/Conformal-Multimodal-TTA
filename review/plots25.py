import pandas as pd,numpy as np,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'pdf.fonttype':42,'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def make(d):
    a=pd.read_csv('results/E430/comparison.csv')
    assert (a.lower9<=a.hybrid).all()
    c=['#26435c','#149082','#c26832','#879bb1']
    g=a.assign(zero=a.hybrid==0,positive=(a.lower9==a.hybrid)&(a.hybrid>0),open=a.lower9<a.hybrid).groupby('budget')[['zero','positive','open']].sum()
    assert list(g.sum())==[543,1632,1713]
    fig,ax=plt.subplots(figsize=(9,3.55),layout='constrained')
    y=np.arange(6)
    left=0
    for j,k in enumerate(g):
        ax.barh(y,g[k],left=left,color=c[j],height=.65)
        left=left+g[k]
    ax.set(yticks=y,yticklabels=g.index,ylabel='Budget',xlabel='Cases per budget',xlim=(0,650))
    ax.invert_yaxis()
    for j,k in enumerate(['Zero','Positive','Open']):
        pos=1.10+.145*j
        ax.text(pos,1.03,k,transform=ax.transAxes,color=c[j],ha='right',weight='bold')
        for i,v in enumerate(g.iloc[:,j]):ax.text(pos,i,str(v),ha='right',va='center',transform=ax.get_yaxis_transform())
    fig.savefig(d/'outcomes.pdf')
    h=a.assign(source=a.panel.str.rsplit('_',n=2).str[0],initial=a.value==a.upper,reserve=a.value==a.upper9,search=a.lower9==a.upper9,joint=a.lower9==a.hybrid).groupby('source')[['initial','reserve','search','joint']].sum().sort_values('joint')
    assert h.shape==(18,4) and list(h.sum())==[1800,1830,2089,2175]
    fig,ax=plt.subplots(figsize=(10,5.7),layout='constrained')
    left=0
    for j,k in enumerate(h):
        ax.barh(h.index,h[k]-left,left=left,color=c[j],label=['Initial','Add reserve','Add search','Add joint test'][j])
        left=h[k]
    for i,v in enumerate(left):ax.text(v+2,i,str(v),va='center',fontsize=9)
    ax.set(xlim=(0,235),xlabel='Proven optima per source (216 cases)')
    ax.legend(ncol=4,loc='lower center',bbox_to_anchor=(.5,1),frameon=False)
    fig.savefig(d/'sources.pdf')
    fig,ax=plt.subplots(figsize=(10,3.15),layout='constrained')
    for i,(key,b,p,name) in enumerate([('460','test','ref','Confirmation (39)'),('470','base','pf','New split (37)'),('481b','bp','pf','PMLB (37)')]):
        x=pd.read_csv('results/E'+key+'/cells.csv')
        v=x[b]-x[p]
        assert min(v)>=0
        ratio=x[b+'_ms']/x[p+'_ms']
        print(key,len(x),sum(v>0),sum(v),ratio.median())
        ax.barh(i,100*(v>0).mean(),height=.5,color=c[1])
        ax.text(-.2,i,name,ha='right',va='center')
        for j,t in enumerate([f'{sum(v>0)} / {sum(v==0)} / 0',f'+{sum(v)}',f'{ratio.median():.2f}×']):
            ax.text(1.24+.4*j,i,t,transform=ax.get_yaxis_transform(),ha='center',va='center')
    for j,t in enumerate(['Win / Tie / Loss','Net gain','Time ratio']):ax.text(1.24+.4*j,1.03,t,transform=ax.transAxes,ha='center',weight='bold')
    ax.set(xlabel='Cases improved by B+ (%)',yticks=[],ylim=(2.6,-.6))
    fig.savefig(d/'switch.pdf',bbox_inches='tight')
