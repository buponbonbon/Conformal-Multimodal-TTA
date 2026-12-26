"""Vector artwork for the audit manuscript. Run from paper/ with matplotlib."""
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch, Circle
plt.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','mathtext.fontset':'dejavusans'})
ink='#16394c'; sea='#066e68'; rust='#a04423'; muted='#527182'
light='#e8f0f4'; mint='#def3ec'; peach='#fceade'
def start(headers,h=310):
    global ax
    fig=plt.figure(figsize=(10,h/72))
    ax=fig.add_axes([0,0,1,1],xlim=(0,720),ylim=(h,0))
    ax.axis('off')
    for x,w,t in headers:
        ax.add_patch(Rectangle((x,2),w,32,fc=ink,ec=ink))
        txt(x+w/2,18,t,14,'white',True)
        ax.add_patch(Rectangle((x,34),w,h-37,fc='#fbfcfd',ec='#9aafbb',ls='--',lw=1))
def txt(x,y,t,s=14,c=ink,b=False):
    ax.text(x,y,t,ha='center',va='center',fontsize=s,color=c,weight='bold' if b else 'normal',zorder=6)
def box(x,y,w,h,t,fc='white',ec=ink,d=0,s=14):
    l,r=x-w/2,x+w/2;a,b=y-h/2,y+h/2
    ax.add_patch(Polygon([(l+d,a),(r-d,a),(r,y),(r-d,b),(l+d,b),(l,y)],fc=fc,ec=ec,lw=1.3,zorder=4))
    txt(x,y,t,s,ec,True)
def arrow(x,y,u,v,c=muted):
    ax.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',mutation_scale=13,lw=1.35,color=c,zorder=3,shrinkA=0,shrinkB=0))
def save(n):
    plt.savefig(n+'.pdf');plt.close()
def network(xs,levels):
    for i in range(len(xs)-1):
        for y in levels[i]:
            for z in levels[i+1]:
                ax.plot(xs[i:i+2],[y,z],color='#8da8b5',lw=.95)
    for i,x in enumerate(xs):
        for y in levels[i]:
            ax.add_patch(Circle((x,y),6,fc=[light,mint,peach][i%3],ec=ink,zorder=4))
start([(2,208,'A   Frozen inputs'),(219,274,'B   Joint robustness'),(502,216,'C   Decision')])
for i,t in enumerate(['Scores  B, A','Read labels','Error cap  r']):
    y=73+i*78
    box(104,y,164,39,t,light)
    arrow(186,y,287,151)
txt(106,279,'Same case order',14,muted)
box(353,151,132,48,'Table  z',mint,sea,16)
for y,t in [(73,'Rank gain'),(229,'Both F endpoints')]:
    box(354,y,187,39,t)
    arrow(355,151+(24 if y>151 else -24),355,y+(20 if y<151 else -20))
    arrow(448,y,469,132 if y<151 else 170)
box(480,151,52,38,'AND',light,ink,10,12)
txt(354,279,'All corrections within r',14,muted)
for y,t,c,f in [(73,'All pass',sea,mint),(151,'Mixed',ink,light),(229,'None pass',rust,peach)]:
    arrow(506,151,539,y,c)
    box(618,y,158,35,t,f,c,12)
    txt(618,y+29,{73:'Certify',151:'Query again',229:'Stop for failure'}[y],14,c)
save('joint-map')
start([(2,215,'A   Case signatures'),(226,228,'B   Count intervals'),(463,255,'C   Query recursion')])
for j,t in enumerate(['I','I','II','I','II']):
    y=65+j*39
    box(46,y,48,28,'$x_'+str(j+1)+'$',light)
    arrow(70,y,122,103 if t=='I' else 204,sea if t=='I' else rust)
for y,t,c,f in [(103,'I   ×3',sea,mint),(204,'II  ×2',rust,peach)]:
    box(164,y,84,45,t,f,c,12)
    arrow(206,y,251,y)
for y,k,c in [(103,3,sea),(204,2,rust)]:
    txt(340,y-36,'Possible positives',14,c)
    ax.plot([261,419],[y,y],color=c,lw=2)
    for i in range(k+1):
        x=261+158*i/k
        ax.add_patch(Circle((x,y),14,fc='white',ec=c,zorder=4))
        txt(x,y,str(i),15,c,True)
txt(110,275,'Rank gap, calls, prior',13,muted)
txt(340,275,'32 tables → 12 pairs',14,ink,True)
box(590,70,182,36,'I   [0, 3]',light,ink,11)
for x,t,k in [(524,'[0, 2]','0'),(656,'[1, 3]','1')]:
    arrow(590,88,x,137)
    txt(x,111,k,14,sea,True)
    box(x,157,96,39,t,mint,sea,10)
    arrow(x,177,590,220)
box(590,240,160,39,'[1, 2]',light,ink,12)
txt(590,282,'01 and 10 merge',14,muted)
save('counts')
start([(2,222,'A   Fix the claim'),(233,236,'B   Conditional plan'),(478,240,'C   Verification')],330)
for y,t in [(69,'Case order'),(145,'Rank contrasts'),(221,'Margin and cap')]:
    box(111,y,178,38,t,light)
    arrow(200,y,266,145)
txt(112,293,'Shared across rivals',14,muted)
box(350,67,194,36,'Historical answers',mint,sea)
arrow(350,85,350,108)
network([272,350,425],[[123,167],[113,145,177],[123,167]])
txt(350,202,'Candidate subsets',14,sea)
arrow(350,215,350,238)
box(350,258,185,38,'Review plan',mint,sea,12)
txt(350,303,'Forecast only',14,muted)
arrow(443,258,489,258)
box(596,258,213,38,'Read selected cases',light)
arrow(596,239,596,193)
box(596,170,186,46,'Adverse labels',peach,rust,14)
for x,t,c,f in [(538,'Pass',sea,mint),(657,'Witness',rust,peach)]:
    arrow(596,147,x,93,c)
    box(x,73,102,40,t,f,c,9)
txt(596,303,'New answers govern',14,muted)
save('verification')
start([(2,454,'A   Nested feasibility tests'),(466,252,'B   Allocation of reviews')],335)
for j,(t,r) in enumerate([('519 eligible','364 fail joint test'),('155 joint plans','74 fail band test'),('81 extendible','54 need more')]):
    y=66+74*j
    box(119,y,196,36,t,light if j<2 else mint,ink if j<2 else sea,12)
    arrow(119,y+18,119,y+56)
    c=rust if j<2 else sea
    arrow(119,y+37,246,y+37,c)
    box(343,y+37,193,33,r,peach if j<2 else mint,c,9)
box(119,288,196,36,'27 sufficient',mint,sea,12)
txt(337,300,'Thresholds  0.3–0.7',14,muted)
txt(593,65,'81 retained plans',16,ink,True)
for j in range(9):
    for i in range(9):
        x,y=516+i*19,94+j*18
        c=sea if j<3 else rust
        ax.add_patch(Rectangle((x-6,y-6),12,12,ec=c,fc=mint if j<3 else peach,hatch=None if j<3 else '//'))
txt(593,263,'27 unchanged',14,sea,True)
txt(593,285,'54 augmented',14,rust,True)
txt(593,310,'573 extra reviews',15,ink,True)
save('cascade')
import csv
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parent
base=(root if (root/'results/E159').exists() else root.parent)/'results'
with (base/'E159/scale.csv').open() as f:
    scale=[r for r in csv.DictReader(f) if int(r['k'])==2*int(r['budget']) and r['q1']=='2']
with (base/'E160/check.csv').open() as f:
    counts=Counter((r['law'],int(r['groups'])) for r in csv.DictReader(f))
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.25))
fig.subplots_adjust(left=.1,bottom=.22,right=.97,top=.81,wspace=.36)
x=list(range(len(scale)))
y=[int(r['states']) for r in scale]
a.semilogy(x,y,'o-',color=sea,lw=2)
a.set_xticks(x,[r['k'] for r in scale])
a.set_xlabel('Unopened cases',fontsize=13)
a.set_ylabel('Planning states',fontsize=13)
a.set_title('A   Two equal groups',color=ink,weight='bold',fontsize=14)
b.set_title('B   Benchmark panels',color=ink,weight='bold',fontsize=14)
for offset,law,c in [(-.19,'fair',sea),(.19,'score',rust)]:
    bars=b.bar([i+offset for i in range(6,9)],[counts[law,i] for i in range(6,9)],.36,label=law.capitalize(),color=c,hatch='//' if offset>0 else None,edgecolor='white')
    b.bar_label(bars,padding=1,fontsize=12)
b.set_ylim(0,145)
b.set_xticks([6,7,8])
b.set_xlabel('Groups among eight cases',fontsize=13)
b.set_ylabel('Panels',fontsize=13)
b.legend(frameon=False,loc='upper left',fontsize=12)
for axis in a,b:
    axis.spines[['right','top']].set_visible(False)
    axis.tick_params(labelsize=12)
    axis.grid(axis='y',alpha=.22)
    axis.set_axisbelow(True)
save('scale')
