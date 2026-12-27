from copy import deepcopy
from test_history import *
from frontier import bits
from history import ROOT

k=int(sys.argv[1])
bad=0
with TemporaryDirectory() as tmp:
    path=tmp+'/db'
    with running(path) as call:
        for a in panels(k,6,6,4):
            p=solve(a)
            obj=dict(archive=a,proof=p)
            call('/audits',obj,(201,))
            if k==262:
                for field in ('minimum','flips','frontier','conflicts'):
                    for i,item in enumerate(p[field]):
                        for name in (item.keys() if isinstance(item,dict) else [None]):
                            q=deepcopy(obj)
                            values=q['proof'][field]
                            if name is not None:
                                values=values[i]
                                idx=name
                            else:
                                idx=i
                            if isinstance(values[idx],list):
                                values[idx].append(0)
                            else:
                                values[idx]^=1
                            call('/audits',q,(400,))
                            bad+=1
            if k==263:
                for replacement in [None,True,0.0,-1,2,'0',[],{}]:
                    q=deepcopy(obj)
                    q['archive']['labels'][0]=replacement
                    call('/audits',q,(400,))
                    bad+=1
                for field,value in [('pairs',[]),('labels',[0]*13),('pairs',a['pairs']*3),
                                    ('pairs',[[[2**53]*6,[1]*6]])]:
                    call('/audits',dict(archive=dict(a,**{field:value})),(400,))
                    bad+=1
                for field in ('version','archive','frontier','conflicts','flips','minimum'):
                    call('/audits',dict(obj,proof=dict(p,**{field:None})),(400,))
                    bad+=1
        data=call()
        assert len(data['events'])==6
        if k==264:
            for i in range(6):
                for j in range(4):
                    q=deepcopy(data)
                    q['events'][i][j]=[99,ROOT,'invalid',ROOT][j]
                    try:
                        restore(tmp+'/reject',q,data['head'])
                    except (ValueError,LookupError,sqlite3.IntegrityError):
                        bad+=1
                    else:
                        raise AssertionError
            q=deepcopy(data)
            q['objects'].pop(q['events'].pop()[1])
            q['head']=q['events'][-1][-1]
            try:
                restore(tmp+'/reject',q,data['head'])
            except ValueError:
                bad+=1
            else:
                raise AssertionError
            with closing(sqlite3.connect(path)) as db,db:
                db.execute("UPDATE events SET head='corrupt' WHERE seq=2")
            call(expected=(500,))
            call('/audits',obj,(500,))
            bad+=2
            with closing(sqlite3.connect(tmp+'/reject')) as db:
                assert not export(db)['events']
assert bad
print('PASS invalid rejected',bad,'false accepts 0')
