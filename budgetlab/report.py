from verify import replay,rankdata,np,hashlib,json,Path
import sys
data={}
for run in sys.argv[1:]:
    for f in sorted(Path('results/E'+run).glob('*.json')):
        r=json.loads(f.read_text())
        scores=np.load('/tmp/nat_'+f.stem+'.npy')
        d=np.array([2*(rankdata(a)-rankdata(b)) for a,b in zip(scores[::2],scores[1::2])],dtype=np.int64)
        assert hashlib.sha256(d.tobytes()).hexdigest()==r['hash']
        assert replay(d,r['proof'])==r['result']
        b=max(r['controls']); c=r['result'][-1]
        print(f.stem,*r['result'],*r['controls'],c-b,round(r['seconds'],3))
        assert f.stem not in data
        data[f.stem]=[(c-b)*100/256,b<=102<c,c<=102<b,r['seconds']]
assert len(data)==10
g,new,lost,t=np.array(list(data.values())).T
print('mean CI wins new lost max_s',g.mean(),np.percentile(np.random.default_rng(20201).choice(g,(10000,10)).mean(1),[2.5,97.5]),sum(g>0),sum(new),sum(lost),max(t))
