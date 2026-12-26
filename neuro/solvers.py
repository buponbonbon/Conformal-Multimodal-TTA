import numpy as np,sys,time,csv
from pystreed.instance_cost_sensitive_classification import STreeDInstanceCostSensitiveClassifier
from gosdt import GOSDTClassifier
import gosdt._classifier as gc
from sklearn.utils.validation import check_array
gc.check_array=lambda X,force_all_finite=True,**kw: check_array(X,ensure_all_finite=force_all_finite,**kw)
d=np.load('/tmp/ext.npz')
X=d['X'].astype(np.int32)
m=sys.argv[2]
with open('results/E'+sys.argv[1]+'/'+m+'.csv','w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow(['panel','opt','covered','unsafe','ms'])
 for i,(t,opt) in enumerate(zip(d['T'].astype(int),d['opt'])):
    start=time.perf_counter()
    if m=='st':
        model=STreeDInstanceCostSensitiveClassifier(max_depth=5,time_limit=4,verbose=False)
        model.fit(X,np.c_[257*t,1-t].astype(float))
    elif m=='go':
        model=GOSDTClassifier(depth_budget=5,time_limit=4,regularization=1e-7,allow_small_reg=True)
        model.fit(X,t,cost_matrix=np.array([[0.,257.],[1.,0.]])/(257*256))
    else:
        from pydl85 import DL85Classifier
        model=DL85Classifier(max_depth=5,time_limit=4)
        model.fit(np.repeat(X,1+256*t,axis=0),np.repeat(t,1+256*t))
    ms=(time.perf_counter()-start)*1000
    stop=np.asarray(model.predict(X)).ravel()==0
    w.writerow([i,opt,stop.sum(),t[stop].sum(),ms])
    file.flush()
    if i==0 and (t[stop].sum() or stop.sum()>opt):raise ValueError('check costs')
