from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import math
for k,s in [('R',''),('B','-Bold')]:fm.registerFont(TTFont(k,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+s+'.ttf'))
ink='#17324A';blue='#275F98';teal='#00766C';gold='#A6551A';grey='#52687C';white='#FFFFFF'
ice='#EAF3FC';mint='#E0F4EE';sand='#FFF0DB'
def start(d,n,h):
 global c,H
 H=h;c=Canvas(str(d/(n+'.pdf')),pagesize=(760,h),invariant=1,initialFontName='R');c.setTitle(n.capitalize());c.setAuthor('');c.setLineJoin(1)
def pen(k,w=1.35,f=white):
 c.setStrokeColor(k);c.setFillColor(f);c.setLineWidth(w)
def txt(x,y,s,size=13,k=ink,b=False):
 c.setFont('B' if b else 'R',size);c.setFillColor(k);c.drawCentredString(x,H-y-size*.34,s)
def poly(P,k=ink,f=white):
 pen(k,1.45,f);p=c.beginPath();p.moveTo(P[0][0],H-P[0][1])
 for x,y in P[1:]:p.lineTo(x,H-y)
 p.close();c.drawPath(p,fill=1)
def line(P,k=grey,arrow=True,w=1.45):
 pen(k,w)
 for (x,y),(u,v) in zip(P,P[1:]):c.line(x,H-y,u,H-v)
 if arrow:
  a=math.atan2(y-v,x-u);poly([(u,v)]+[(u+7*math.cos(a+t),v+7*math.sin(a+t)) for t in [-.42,.42]],k,k)
def dot(x,y,k=ink,f=white,r=5):
 pen(k,1.6,f);c.circle(x,H-y,r,fill=1)
def box(x,y,w,h,title,sub='',k=ink,f=white,cut=10):
 l=x-w/2;r=x+w/2;t=y-h/2;b=y+h/2
 poly([(l,t+cut),(l+cut,t),(r-cut,t),(r,t+cut),(r,b-cut),(r-cut,b),(l+cut,b),(l,b-cut)],k,f)
 txt(x,y-10 if sub else y,title,13,k,True)
 if sub:txt(x,y+11,sub,12)
def diamond(x,y,w,h,t,s):
 poly([(x-w,y),(x,y-h),(x+w,y),(x,y+h)],gold,sand);txt(x,y-8,t,13,gold,True);txt(x,y+9,s,12)
def sheet(x,y):
 for j in [8,4,0]:
  poly([(x-20+j,y-22-j),(x+9+j,y-22-j),(x+20+j,y-11-j),(x+20+j,y+22-j),(x-20+j,y+22-j)],blue,ice if j else white)
 for i in range(4):
  dot(x-11,y-10+8*i,teal,teal,1.6);line([(x-5,y-10+8*i),(x+12,y-10+8*i)],grey,False,1)
def db(x,y):
 pen(teal,1.6,mint);c.ellipse(x-32,H-y-25,x+32,H-y-9,fill=1)
 c.rect(x-32,H-y-17,64,36,stroke=0,fill=1)
 for j in [-32,32]:line([(x+j,y-19),(x+j,y+17)],teal,False)
 for j in [-19,-7,5,17]:
  pen(teal);c.arc(x-32,H-y-j-8,x+32,H-y-j+8,180,180)
 c.ellipse(x-32,H-y+11,x+32,H-y+27,fill=1)
def make(d):
 start(d,'pipeline',430)
 for x,s in [(110,'Paired rankings'),(380,'Label status'),(650,'Audit constraints')]:
  txt(x,15,s,14,ink,True)
 for i,j in enumerate([2,0,4,1,3]):
  k=[teal,blue,gold,grey,ink][i];line([(64+23*i,36),(64+23*j,73)],k,False,1.6)
  for u,v in [(64+23*i,36),(64+23*j,73)]:dot(u,v,k,k,4)
 for i,s in enumerate(['1','0','?','1','?','0']):
  x=295+34*i;box(x,53,28,30,s,k=gold if s=='?' else teal,f=sand if s=='?' else mint,cut=4)
 for j,s in enumerate(['Budget B','Errors e, r']):
  txt(602,39+j*28,s,12)
  line([(645,39+j*28),(727,39+j*28)],grey,False)
  dot(704-27*j,39+j*28,blue,ice,6)
 for x,y in [(110,84),(380,76),(650,84)]:line([(x,y),(x,100),(max(245,min(515,x)),100),(max(245,min(515,x)),121)])
 box(380,150,382,58,'Test each paired AUROC margin','All feasible labels agree  →  one certified verdict',ink,ice)
 for x,k in [(175,blue),(585,teal)]:
  line([(380,179),(380,198),(x,198),(x,219)],k)
 box(175,246,300,54,'Before purchase   •   B+','Use only answers already disclosed',blue,ice)
 box(585,246,300,54,'Completed archive','Use the archived labels to bound the count',teal,mint)
 line([(175,273),(175,288)],blue);diamond(175,326,119,38,'Review covers','all reply paths?')
 for x,k,t,u in [(88,blue,'Buy next row','Update evidence'),(264,teal,'Verify bundle','Preserve count')]:
  line([(175,364),(175,373),(x,373),(x,382)],k);box(x,404,158,44,t,u,k,ice if k==blue else mint,6)
 txt(88,360,'No',12,blue,True);txt(264,360,'Yes',12,teal,True)
 for x,t,u in [(485,'Feasible plan','Lower bound L'),(663,'Shared budget','Upper bound U')]:
  line([(585,273),(585,286),(x,286),(x,302)],teal);box(x,328,162,52,t,u,teal,white)
  line([(x,354),(x,365),(585,365)],teal,False)
 line([(585,365),(585,382)],teal);box(585,404,315,44,'L = U   →   optimum','Otherwise report the interval [L, U]',teal,mint)
 c.save()
 start(d,'system',401)
 sheet(51,57);txt(53,99,'Packet',12,ink,True)
 box(232,53,186,60,'Browser verifier','Direct pair counts',blue,ice)
 box(528,53,200,60,'Service verifier','Doubled midranks',teal,mint)
 line([(84,53),(139,53)],blue);line([(104,53),(104,7),(528,7),(528,23)],teal)
 for x,k in [(232,blue),(528,teal)]:
  line([(x,83),(x,104)],k)
  for j in range(4):
   for h in range(3):
    u=x-48+j*32;v=107+h*10
    if x==232:
     dot(u,v,k,k if j>h else white,3.2)
    else:line([(u,v),(u+6+5*((j+h)%4),v)],k,False,3)
  line([(x,136),(x,150),(380,150)],k,False)
 line([(380,150),(380,162)])
 diamond(380,205,126,43,'Curves agree','at every budget?')
 line([(254,205),(184,205)],gold);txt(220,190,'No',12,gold,True)
 box(98,205,172,56,'Reject packet','No history change',gold,sand)
 line([(506,205),(578,205)],teal);txt(542,190,'Yes',12,teal,True)
 box(661,205,166,56,'Commit event','One transaction',teal,mint)
 line([(661,233),(661,276)],teal);db(661,305);txt(661,347,'SQLite',13,teal,True);txt(661,366,'Encrypted packet',12)
 line([(629,304),(533,304)],teal,False)
 for j,x in enumerate([329,415,501]):
  if j:line([(x-54,304),(x-33,304)],ink)
  poly([(x-32,304),(x-19,281),(x+19,281),(x+32,304),(x+19,327),(x-19,327)],ink,ice)
  txt(x,304,['i − 2','i − 1','i'][j],13,ink,True)
 txt(415,349,'Signed event history',13,ink,True);txt(415,368,'Each event binds its predecessor',12)
 line([(501,281),(501,262),(121,262),(121,281)],blue)
 box(121,310,215,58,'External checkpoint','Retain latest event head',blue,ice)
 txt(121,361,'Check on reopening',12,blue,True);txt(121,380,'Detect rollback',12)
 c.save()
