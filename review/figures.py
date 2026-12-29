# RUN 409b Improve spacing and connect the server validation path. Same empirical inputs.
# RUN 409 Two single-panel vector diagrams and two new empirical figures. Reconcile baseline with zero-budget records.
from pathlib import Path
import sys,numpy as np,pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle,Circle,Ellipse,FancyArrowPatch
out=Path('results/E'+sys.argv[1])
ink='#142E3B';teal='#006C68';sky='#E1EFF5';pale='#DDF2EC';rust='#94441F';sand='#FAEADA'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':ink,'pdf.fonttype':42})
def canvas():
    global fig,ax
    fig,ax=plt.subplots(figsize=(12,7.6));fig.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,12),ylim=(7.6,0));ax.axis('off')
def txt(x,y,s,size=12,color=ink,bold=False):
    ax.text(x,y,s,ha='center',va='center',color=color,fontsize=size,weight='bold' if bold else 'normal',zorder=6)
def box(x,y,w,h,title,sub='',fill=sky,edge=ink,style=1):
    l=x-w/2;r=x+w/2;t=y-h/2;b=y+h/2;a=min(.21,h/3)*style
    ax.add_patch(Polygon([(l,y),(l+a,t),(r-a,t),(r,y),(r-a,b),(l+a,b)],fc=fill,ec=edge,lw=1.35,zorder=3))
    txt(x,y-.13 if sub else y,title,12,edge,True)
    if sub:txt(x,y+.15,sub,11)
def link(*pts,c=ink,arrow=True,dash=False):
    for a,b in zip(pts,pts[1:]):
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>' if b==pts[-1] and arrow else '-',mutation_scale=14,lw=1.4,ls='--' if dash else '-',shrinkA=0,shrinkB=0,color=c,zorder=2))
def bar(y,s):
    ax.add_patch(Rectangle((.08,y-.2),11.84,.4,fc=ink))
    txt(6,y,s,12,'white',True)
def save(name):
    fig.savefig(out/(name+'.pdf'));fig.savefig('/tmp/'+name+'.png',dpi=82);plt.close()
canvas()
bar(.27,'Evidence available to the auditor')
for x,t,u in [(1.56,'Paired ranks','ties get midranks'),(4.52,'Visible labels','initial set O'),(7.48,'Action prices','buy or review'),(10.44,'Error limits','total e, reviewed r')]:
    box(x,1.08,2.78,.77,t,u,style=0)
    link((x,1.465),(x,1.73),(6,1.73),arrow=False)
link((6,1.73),(6,1.99))
box(6,2.39,4.1,.8,'Choose an information regime','What is known at selection time?',pale,teal)
for x,t,u in [(2.14,'Before acquisition','visible labels and prices'),(9.86,'Archive analysis','all recorded outcomes')]:
    link((6,2.79),(6,2.99),(x,2.99),(x,3.22))
    box(x,3.61,3.95,.78,t,u)
for x,t,u in [(1.16,'Fixed plan','one choice'),(3.62,'Adaptive tree','branch on reply'),(8.38,'Feasible plan','lower bound L'),(10.84,'Loss reserve','upper bound U')]:
    link((2.14 if x<6 else 9.86,4),(x,4.48))
    box(x,4.86,2.26,.76,t,u,pale if x<6 else sand,teal if x<6 else rust)
    link((x,5.24),(x,5.49),(2.4 if x<6 else 9.6,5.49),arrow=False)
for x,t,u in [(2.4,'Worst-case guarantee','minimum over recorded replies'),(9.6,'Optimality interval','compare L, U and ceiling C')]:
    link((x,5.49),(x,5.75));box(x,6.15,4.38,.80,t,u)
box(6,4.86,2.19,1.25,'AUROC test','min F, max F','white',ink)
link((4.87,4.86),(4.77,4.86),c=teal)
link((7.13,4.86),(7.23,4.86),c=rust)
for x in [2.4,9.6]:link((x,6.55),(x,6.88))
box(6,7.2,11.64,.64,'Report the guarantee before purchase and the attainable count after disclosure',fill=pale,edge=teal)
save('pipeline')
canvas()
bar(.27,'01     Local browser     /     direct pair counting')
for x,t,u in [(1.83,'Input packet','scores, prices, caps'),(6,'Enumerate outcomes','positive vs negative pairs'),(10.17,'Display and export','curves and action masks')]:
    box(x,1.11,3.32,.82,t,u,pale,teal)
link((3.49,1.11),(4.34,1.11));link((7.66,1.11),(8.51,1.11))
link((10.17,1.52),(10.17,1.91),(6,1.91),(6,2.17))
txt(8,1.72,'POST plan',10)
box(6,2.54,4.34,.74,'Local REST service','token and schema checks')
box(1.83,2.54,3.32,.74,'History or plan','GET by cursor or ID')
link((3.49,2.54),(3.83,2.54));link((1.83,2.17),(1.83,1.52),c=teal)
box(10.17,2.54,3.32,.74,'Reject request','invalid access or data',sand,rust)
link((8.17,2.54),(8.51,2.54),c=rust)
link((6,2.91),(6,3.34),(1.83,3.34),(1.83,3.74))
txt(8.97,3.34,'02    Server verification by rank sums',11,ink,True)
for x,t,u in [(1.83,'Rank differences','integer margin F'),(6,'Reversal masks','minimal difference sets'),(10.17,'Rebuild curves','all budgets and ties')]:
    box(x,4.13,3.32,.78,t,u)
link((3.49,4.13),(4.34,4.13));link((7.66,4.13),(8.51,4.13))
link((10.17,4.52),(10.17,4.99),(7.6,4.99))
ax.add_patch(Polygon([(4.4,4.99),(6,4.59),(7.6,4.99),(6,5.45)],fc='white',ec=ink,lw=1.4,zorder=4))
txt(6,4.99,'Exact match?',12,ink,True)
link((4.4,4.99),(3.48,4.99),c=rust);box(1.83,4.99,3.3,.59,'Mismatch • no write',fill=sand,edge=rust)
link((6,5.45),(6,5.91),c=teal)
box(6,6.27,3.4,.72,'Atomic write','packet and signed event',pale,teal)
for y in [6.02,6.53]:ax.add_patch(Ellipse((1.83,y),3.15,.38,ec=ink,fc=sky))
ax.add_patch(Rectangle((.255,6.02),3.15,.51,fc=sky,ec=ink))
ax.add_patch(Ellipse((1.83,6.02),3.15,.38,ec=ink,fc='white'))
txt(1.83,6.39,'Encrypted SQLite payload',11,ink,True)
link((4.3,6.27),(3.41,6.27))
box(10.17,6.27,3.32,.78,'External checkpoint','retain latest event head',pale,teal)
link((7.7,6.27),(8.51,6.27),c=teal)
link((10.17,6.66),(10.17,7.2),(1.83,7.2),(1.83,6.73),dash=True)
txt(6,7,'Verify history on restore and access',11)
save('system')
x=pd.read_csv('results/E392b/bounds.csv')
assert (x.value==x.ceiling).sum()==1301 and ((x.budget==0)&(x.value==x.ceiling)).sum()==2
g=pd.read_csv('results/E408/budget.csv')
assert g.plain.sum()==1299
fig,ax=plt.subplots(figsize=(10,4))
i=np.arange(6);s=np.zeros(6)
for v,t,c in [(g.zero,'Exact zero','#9ab1c3'),(g.exact-g.zero,'Exact positive',teal),(648-g.exact,'Open','#f1ceae')]:
    ax.bar(i,v,bottom=s,width=.72,color=c,label=t)
    for j,n in enumerate(v):
        if n>=40:ax.text(j,s[j]+n/2,str(n),ha='center',va='center',color='white' if c==teal else ink)
    s+=v
ax.set(xticks=i,xticklabels=g.budget,xlabel='Additional budget',ylabel='Cases',ylim=(0,650))
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1),frameon=False)
ax.spines[['right','top']].set_visible(False);fig.tight_layout();save('outcomes')
a=pd.read_csv('results/E408/source.csv').sort_values('exact')
fig,ax=plt.subplots(figsize=(10,6.6))
for i,row in enumerate(a.itertuples()):
    ax.plot([row.base,row.exact],[i,i],c='#b8c7ca',lw=3)
ax.scatter(a.base,range(len(a)),color=rust,marker='s',label='Split bound + blind plans')
ax.scatter(a.exact,range(len(a)),color=teal,label='Reserve bound + offline search')
ax.set(yticks=range(len(a)),yticklabels=a.source,xlabel='Exact cases out of 216 per source',xlim=(0,216))
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False,fontsize=10)
ax.spines[['right','top']].set_visible(False);fig.tight_layout();save('sources')
print('PASS four vector figures. 1301 ceiling matches include two zero-budget matches, leaving 1299.')
