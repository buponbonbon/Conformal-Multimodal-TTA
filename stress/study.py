from core import *
from itertools import product
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
import scipy,sklearn

def groups(d,y,g):
    # dp[k,p] minimum rank sum at p positives using exactly k unlocked groups.
    n=len(y)
    inf=10**12
    limit=1
    while True:
        dp=np.full((limit+1,n+1),inf,dtype=np.int64)
        dp[0,0]=0
        for i in np.unique(g):
            b=g==i
            p=int(y[b].sum())
            new=np.full_like(dp,inf)
            new[:,p:]=dp[:,:n+1-p]+d[b]@y[b]
            for j,c in enumerate(prefix(d[b])):
                new[1:,j:]=np.minimum(new[1:,j:],dp[:-1,:n+1-j]+c)
            dp=new
        p=np.arange(n+1)
        bad=np.flatnonzero((100*dp<=10*p*(n-p)).any(1))
        if len(bad):return int(bad[0])
        limit*=2

def active(y,z,d):
    # Estimate moments of finite table with inverse probability residual correction.
    rng=np.random.default_rng(4901)
    n=len(y)
    h=d/(10*n)
    rows=[]
    for policy in ['uniform','targeted']:
        prob=np.ones(n)/n
        if policy=='targeted':prob=.2*prob+.8*abs(h)/abs(h).sum()
        for m in [100,300,600,810]:
            idx=rng.choice(n,(500,m),replace=True,p=prob)
            v=(z[idx]-y[idx])/(n*prob[idx])
            p=y.mean()+v.mean(1)
            num=h@y/n+(h[idx]*v).mean(1)
            valid=(0<p)&(p<1)
            est=np.divide(num,p*(1-p),where=valid,out=np.zeros_like(p))
            truth=(h@z/n)/(z.mean()*(1-z.mean()))
            rows.append(dict(method=policy,draws=m,distinct=np.mean([len(set(x)) for x in idx]),
                invalid=sum(~valid),truth=truth,rmse_valid=np.sqrt(np.mean((est[valid]-truth)**2)),
                positive_at_01=np.mean(valid&(est>.01)),positive_at_10=np.mean(valid&(est>.10))))
    for m in [100,300,600,644,810]:
        mask=np.zeros(n,bool)
        mask[np.argsort(-abs(d),kind='stable')[:m]]=True
        rows.append(dict(method='rank certificate',distinct=m,
            positive_at_01=passes(d,z,mask,1,100,5),positive_at_10=passes(d,z,mask,1,1000,5)))
    return rows

def operating(y,b,a):
    # First failure of strict positive difference, including class disappearance
    ans=[]
    for k in [1,0]:
        c=(2*k-1)*((b>=.5).astype(int)-(a>=.5).astype(int))
        u=(y==k).astype(int)
        base=c@u
        cost=np.flatnonzero(base+prefix(c*(1-2*u))<=0)[0]
        if len(y)<=8:
            Z=np.array(list(product([0,1],repeat=len(y))))
            assert cost==np.abs(Z[Z@c<=0]-u).sum(1).min()
        ans.append(dict(endpoint='sensitivity' if k else 'specificity',delta=base/u.sum(),first_failure=cost))
    return ans

def main():
    curves=[]
    rates={}
    for name,y,s,D in cxr():
        curves.append(curve(name,y,D))
        plan=check.run([[*([y.tolist()]+s.tolist()),1]])[0]
        mask=np.zeros(len(y),bool)
        mask[plan['ids']]=True
        assert mask.sum()=={'Kermany':303,'RSNA':12916}[name]
        rates[name]={}
        for scope,m in [('plan',mask),('full',np.ones_like(mask))]:
            first=min(fail(d,y,100,1,m) for d in D)
            assert first>1
            rates[name][scope]=dict(size=m.sum(),first_failure=first,
                survives_bp={rate:(rate*m.sum()//10000<first) for rate in [1,10,50,100,200,500]})
    y,z,D,g=nih()
    d=D.sum(0)
    curves.append(curve('NIH',z,[d],5))
    save(46,curves)
    rank=np.argsort(-abs(d),kind='stable')
    order=list(dict.fromkeys(g[rank]))
    stats={}
    for level in ['image','patient']:
        def mask(k):
            if level=='patient':return np.isin(g,order[:k])
            return np.isin(np.arange(len(z)),rank[:k])
        l,h=0,len(order) if level=='patient' else len(z)
        while h-l>1:
            mid=(l+h)//2
            if passes(d,z,mask(mid),1,100,5):h=mid
            else:l=mid
        assert passes(d,z,mask(h),1,100,5)
        stats[level]=dict(images=mask(h).sum(),patients=len(set(g[mask(h)])))
    rates['NIH']=dict(patients=len(order),patient_first_failure=groups(d,z,g),
        image_first_failure=fail(d,z,100,5),rank_at_one_image_error=stats)
    save(48,rates)
    save(49,active(y,z,d))
    X,Y=load_breast_cancer(return_X_y=True)
    X,T,y,z=train_test_split(X,1-Y,test_size=.4,random_state=5001,stratify=Y)
    models=[HistGradientBoostingClassifier(random_state=5001),make_pipeline(StandardScaler(),LogisticRegression()),
            DecisionTreeClassifier(max_depth=3,random_state=5001)]
    s=np.array([m.fit(X,y).predict_proba(T)[:,1] for m in models])
    R=(2*rankdata(s,axis=1)).astype(int)
    out=curve('Wisconsin',z,R[0]-R[1:])
    out.update(numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,positive=z.sum())
    save(50,out)
    rng=np.random.default_rng(5101)
    for i in range(50):operating(rng.permutation([0,1]*4),*rng.random((2,8)))
    save(51,dict(toy_checks=100,logistic=operating(z,s[0],s[1]),tree=operating(z,s[0],s[2])))

if __name__=='__main__':main()
