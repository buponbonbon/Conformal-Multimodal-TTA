from policy import *
src=Path('neuro/policy.py').read_text()
src=src[src.index('def tables'):src.index('header=')].replace('yield name,scores,Z,y[hidden],orders','yield name,len(Y),idx,idx[hidden]').replace('x,t,z,y=train_test_split(X,Y,','x,t,z,y,_,idx=train_test_split(X,Y,np.arange(len(Y)),')
panels=list(csv.DictReader(open('results/E154/panels.csv')))
tot={}
for seed in range(15301,15307):
    exec(src.replace('seed=13001',f'seed={seed}'))
    for name,n,test,hidden in tables(False):
        a=tot.setdefault(name,[n,set(),set(),set(),0,0])
        a[1].update(test);a[2].update(hidden)
        num=sum(r['name']==name and r['status']=='open' and int(r['seed'])==seed for r in panels)
        if num:
            a[3].update(hidden);a[4]+=1;a[5]+=num
with open(out/'samples.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['name','raw','test','hidden','open_hidden','open_splits','panels'])
 for k,(n,t,h,o,s,p) in tot.items():w.writerow([k,n,len(t),len(h),len(o),s,p])
