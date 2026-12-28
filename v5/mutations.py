# RUN 329 Cross-implementation verification of real E317/E321 chains, 100000 false arithmetic exclusions on fully observed panels and structural negatives.
from packet import *
from scipy.stats import rankdata
import subprocess,copy
def real():
    packets=json.loads(Path('results/E312/proofs.json').read_text())
    for m in [10,20]:
        for name,s,y,d,o in panels(m):
            ranks=(2*rankdata(s,axis=1)).astype(int)
            pairs=[[ranks[i].tolist(),ranks[(i+1)%20].tolist()] for i in range(0,20,20//m)]
            for J,proof in packets.get(name,[]):
                yield dict(labels=y.tolist(),pairs=[pairs[j] for j in J],budget=716,proof=proof)
            if m==10:
                for line in Path('results/E321/proofs.jsonl').read_text().splitlines():
                    key,b,J,p=json.loads(line)
                    if name==key and J!='rows':yield dict(labels=y.tolist(),pairs=[pairs[j] for j in J],budget=b,proof=p)
if __name__=='__main__':
    js="""const verify=require('./v5/check.js');let n=0
    require('readline').createInterface({input:process.stdin}).on('line',line=>{
      const [p,expected]=JSON.parse(line);let ok=false
      try{ok=verify(p)}catch(e){}
      if(ok!==expected)throw Error(String(n))
      n++
    }).on('close',()=>console.log(n))"""
    child=subprocess.Popen(['node','-e',js],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def test(p,expected):
        try:ok=verify(p)
        except ValueError:ok=False
        assert ok==expected
        child.stdin.write(json.dumps([p,expected],separators=(',',':'))+'\n')
    count=0
    for p in real():
        test(p,True)
        for bad in [[],[[0,0]],[[0,-1]],[[500,1]],[[0,1],[0,1]]]:
            test(dict(p,proof=[p['proof'][0],bad]),False)
        count+=1
    assert count==284
    rng=np.random.default_rng(329)
    for i in range(100000):
        # With all labels visible any joint exclusion is false, irrespective of input ranks.
        test(dict(labels=rng.integers(2,size=6).tolist(),pairs=rng.integers(5,size=(2,2,6)).tolist(),budget=6,proof=[[],[[0,i+1],[1,100000-i]]]),False)
    child.stdin.close()
    assert int(child.stdout.read())==100000+6*count and child.wait()==0
    print('PASS both checkers 284 valid, 1420 malformed, 100000 false fully observed')
