from portfolio import *
import itertools
def read(path):
    return list(csv.reader(open('results/'+path+'.csv')))[1:]
rows=read('E225/out')+[[k,b,a,l,h] for k,b,a,_,_,_,_,_,_,l,h,*rest in read('E227/test')]
with open('results/E228/residual.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['task','budget',*names,'best','L','H'])
    for key,block in itertools.groupby(rows,key=lambda row:row[0]):
        path=Path('/tmp/trajectories194/'+key+'.npz')
        if path.exists():
            data=np.load(path);S=data['S'][-1,:10,:256];y=data['z'][:256]
        elif key.startswith('held_'):
            data=np.load('/tmp/'+key+'.npz');S=data['S'];y=data['y']
        else:S=np.load('/tmp/nat_'+key+'.npy');y=np.load('/tmp/truth_'+key+'.npy')
        d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
        for _,b,a,l,h in block:
            scores=[run(d,y,S.mean(0),int(b),method) for method in names]
            assert scores[3]==int(a) and max(scores)<=int(h)
            w.writerow([key,b,*scores,max(scores),max(max(scores),int(l)),h])
