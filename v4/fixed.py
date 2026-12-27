# RUN 317 Rebuild portable fixed-budget bundle from tracked artifacts, no E277 scratch. All 72 proofs and forged secant tests.
from base import *
from checker import replay
from certificates import review
from copy import deepcopy
def bundle():
    b=json.loads((ROOT/'results/E314/bundle.json').read_text())
    b['house_16H_1_20']['anchor']=dict(lo=20,hi=20,proof=[],rows=json.loads((ROOT/'results/E316b/rows.json').read_text()))
    return b
if __name__=='__main__':
    obj=bundle()
    invalid=0
    for m in (10,20):
        for name,s,y,d,old in panels(m,True):
            for J,proof in obj[name]['secants']:
                for bad in ([proof[0],[]],[proof[0],[[0,-1]]],[[],[[10000,1]]]):
                    try:replay(d[J],y,716,bad)
                    except ValueError:invalid+=1
                    else:raise AssertionError
    assert invalid==33
    print('Invalid rejected',invalid)
    review(obj)
