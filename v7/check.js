'use strict';
// Independent enumeration of all true-versus-false score pairs, no midranks.
function solve(p) {
  function require(x){ if(!x)throw Error('Dữ liệu không hợp lệ') }
  require(p&&Object.keys(p).sort().join()==='cost,errors,known,labels,pairs')
  const {labels:y,known,cost,errors:e,pairs}=p
  const n=y.length
  const valid=(x,l,h)=>Number.isSafeInteger(x)&&x>=l&&x<=h
  const vec=(a,l,h)=>Array.isArray(a)&&a.length===n&&a.every(x=>valid(x,l,h))
  require(valid(n,2,12)&&vec(y,0,1)&&vec(known,0,1)&&vec(cost,1,20)&&valid(e,0,n))
  require(Array.isArray(pairs)&&valid(pairs.length,1,10)&&pairs.every(a=>Array.isArray(a)&&a.length===2&&a.every(b=>vec(b,-1e6,1e6))))
  const encode=a=>a.reduce((s,t,i)=>s+(t<<i),0)
  const O=encode(known),Y=encode(y),N=1<<n,total=cost.reduce((s,x)=>s+x,0)
  const pop=new Uint16Array(Math.max(N,1<<pairs.length))
  for(let i=1;i<pop.length;i++)pop[i]=pop[i>>1]+(i&1)
  const flags=new Uint16Array(N)
  for(let z=0;z<N;z++){
    const wins=a=>{
      let w=0
      for(let i=0;i<n;i++)if(z>>i&1)
        for(let j=0;j<n;j++)if(!(z>>j&1))w+=(a[i]>a[j])+(a[i]>=a[j])
      return w
    }
    pairs.forEach(([a,b],i)=>{if(50*(wins(a)-wins(b))>pop[z]*(n-pop[z]))flags[z]|=1<<i})
  }
  const res={buy:[],review:[],joint:[]}
  for(let action=0;action<N;action++){
    const R=action&O,B=action&~O
    let failed=0,fee=0
    for(let i=0;i<n;i++)if(action>>i&1)fee+=cost[i]
    for(let z=0;z<N;z++){
      const changed=Y^z
      if(!(changed&R)&&pop[changed&(O|B)]<=e)failed|=flags[Y]^flags[z]
    }
    const count=pairs.length-pop[failed]
    for(const arm of ['buy','review','joint']){
      if((arm==='buy'&&R)||(arm==='review'&&B))continue
      const old=res[arm][fee]
      if(!old||count>old[0])res[arm][fee]=[count,fee,action]
    }
  }
  for(const a of Object.values(res))for(let b=1;b<=total;b++)
    if(!a[b]||a[b-1][0]>=a[b][0])a[b]=a[b-1]
  return res
}
if(typeof module!=='undefined')module.exports=solve
