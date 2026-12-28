# RUN 356 Independent replay of all A-D claims. Net shifts vs completion oracle, group multicover certificates, adverse witnesses and exact 36 conflict lifetimes.
from live import *
from net import bounds
from split import finish
from tiny import cases,direct
from audit import validate
from fixed import bundle
from scipy.stats import rankdata
def tiny_check():
    packets=iter(json.loads(Path('results/E343/packets.json').read_text()))
    sets=np.arange(128)[:,None]>>np.arange(7)&1
    strict=0
    for s,y,c in cases():
        F=direct(s,sets)
        r=(2*rankdata(s,axis=-1)).astype(int)
        D=r[:,0]-r[:,1]
        original=int(y@(1<<np.arange(7)))
        for e in [0,1,2]:
            p=next(packets)
            for S in sets:
                sub=F[((sets!=y)@S)<=e]
                a,b=bounds(D,y,S.astype(bool),e)
                assert np.array_equal(a,sub.min(0)) and np.array_equal(b,sub.max(0))
            for group,edges in enumerate(p['edges']):
                live=np.ones(128,bool)
                J=np.flatnonzero(group>>np.arange(4)&1)
                for edge in edges:
                    assert np.any((F[original,J]>0)!=(F[original^edge,J]>0))
                    excluded=sets@sets[edge]<=e
                    assert np.any(live&excluded)
                    live&=~excluded
                    strict+=1
                cost=p['costs'][group]
                assert not np.any(live&(sets@c<cost))
                w=p['witness'][group]
                if w is None:assert cost==1+c.sum()
                else:
                    assert int(sets[w]@c)==cost
                    assert np.all((F[((sets!=y)@sets[w])<=e][:,J]>0)==(F[original,J]>0))
    print('strict master reductions',strict)
def load(id):
    return [json.loads(l) for l in open('results/E'+id+'/proof.jsonl')]
def main():
    tiny_check()
    updated={x[0]:x[1:] for x in load('355')}
    conflict={x[0]:x[1:] for x in load('353')}
    frontier=read('347');base=read('344')
    additional=defaultdict(list)
    for name,b,J,how,S in load('347'):additional[name].append((b,J,S))
    robust={(name,e):(v,S) for name,e,v,S in map(json.loads,open('results/E348/rows.jsonl'))}
    expected={(r['name'],int(r['errors'])):(int(r['baseline']),int(r['selected'])) for r in csv.DictReader(open('results/E348/paired.csv'))}
    anchors=bundle()
    out=Path('results/E'+sys.argv[1])
    full=0;closed=0
    with open(out/'conflicts.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['name','single_0','single_1','joint','minimal_start','minimal_end'])
        for m in (10,20):
            for name,s,y,d,o in panels(m):
                if m==10:
                    left,last,override,pack=conflict.pop(name)
                    thresholds=[]
                    for j,(l,h,cut,S) in enumerate(pack):
                        D=d[[j]] if j<2 else d[:2]
                        validate(D,y,h,'rows',S)
                        if name in updated and j==2:
                            b,how,obj=updated.pop(name)
                            assert b+1==h and how=='exchange' and all(sum(v)<10**9 for t,U,v in obj)
                            assert finish(D,y,b,obj)[0]=='exchange'
                        elif j==override:
                            from partition import allowed,forms
                            assert len(D)==1 and not list(allowed(forms(D,y),h-1))
                        else:
                            assert l==h
                            validate(D,y,h-1,'cut',cut)
                        thresholds.append(h)
                    a,b,g=thresholds
                    assert max(a,b)<g
                    w.writerow([name,a,b,g,max(a,b),g-1])
                    full+=1
                def count(S,e):
                    assert len(S)==len(set(S))<=716 and all(0<=j<1024 for j in S)
                    mask=np.zeros(1024,bool);mask[S]=True
                    l,h=bounds(d,y,mask,e)
                    return int(np.sum((l>0)|(h<=0)))
                rows=anchors[name]['anchor']['rows'] if name in anchors else o['rows']
                for e in [1,2,5,10]:
                    a,b=expected.pop((name,e))
                    assert count(rows,e)==a
                    if b>a:
                        v,S=robust.pop((name,e))
                        assert b==v==count(S,e)
                L=np.zeros(1025,int)
                for b,J,S in additional.pop(name,[]):
                    assert len(S)==b and len(J)==len(set(J))
                    mask=np.zeros(1024,bool);mask[S]=True
                    l,h=bounds(d[J],y,mask,0)
                    assert all((l>0)|(h<=0))
                    L[b:]=np.maximum(L[b:],len(J))
                for b in GRID:
                    l,h=frontier.pop((name,b));a,u=base[name,b]
                    assert l==max(a,L[b]) and h==u and l<=h
                    closed+=int(l==h)
    assert not (expected or robust or updated or conflict or additional or frontier)
    print('PASS exact cells',closed,'complete intervals',full,'net shifts 15360 subsets and 288 paired records')
if __name__=='__main__':main()
