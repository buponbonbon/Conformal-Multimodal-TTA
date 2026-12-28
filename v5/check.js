'use strict';
// Double midranks, integer-only inequalities. The verifier receives parsed JSON.
function verify(p, report) {
  const check = ok => { if (!ok) throw Error('invalid certificate') }
  const list = (a,max,min=0) => check(Array.isArray(a)&&a.length>=min&&a.length<=max)
  const num = (x,max=Number.MAX_SAFE_INTEGER) => check(Number.isSafeInteger(x)&&x>=0&&x<=max)
  check(p && Object.keys(p).sort().join() === 'budget,labels,pairs,proof')
  const {labels:y,pairs,budget:b,proof}=p
  list(y,1024,2); list(pairs,20,1); list(proof,2,2)
  const n=y.length,m=pairs.length
  num(b,n); y.forEach(t=>num(t,1))
  const r=n-b, pos=y.reduce((a,x)=>a+x,0), A=[], R=[], slack=[], Q=[], pass=[]
  function ranks(a) {
    list(a,n,n); a.forEach(v=>num(v))
    const idx=a.map((_,i)=>i).sort((i,j)=>a[i]-a[j])
    const v=[]
    for(let i=0,j;i<n;i=j){
      j=i+1
      while(j<n&&a[idx[i]]===a[idx[j]]) j++
      for(let k=i;k<j;k++) v[idx[k]]=i+j+1
    }
    return v
  }
  for(const pair of pairs){
    list(pair,2,2)
    const l=ranks(pair[0]),u=ranks(pair[1]), d=l.map((v,i)=>v-u[i])
    const z=50*d.reduce((s,v,i)=>s+y[i]*v,0)-pos*(n-pos)
    const h=z>0?z-1:-z
    const g=d.map((v,i)=>Math.max(0,(z>0?1:-1)*(2*y[i]-1)*(50*v+2*pos-n)))
    let k=0
    if(z>0) for(const t of [0,1]){
      let sum=0
      g.filter((v,i)=>v>0&&y[i]===t).sort((a,b)=>a-b).slice(0,r).forEach((v,i)=>{
        sum+=v
        if(sum-(i+1)**2<=h) k=Math.max(k,i+1)
      })
    }
    pass.push(z>0); A.push(g.map(BigInt)); R.push(BigInt(h+k*k)); slack.push(BigInt(h))
    Q.push(g.map((v,i)=>v?BigInt(2*y[i]-1):0n))
  }
  const unit=1000000000n
  function min(w,q,sign){
    list(w,A.length)
    let prev=-1, total=0n
    const cost=q?q.map(v=>sign*v*unit):Array(n).fill(0n)
    for(const row of w){
      list(row,2,2)
      const [j,v]=row
      num(j,A.length-1);num(v);check(j>prev&&v>0);prev=j
      total-=BigInt(v)*R[j]
      A[j].forEach((c,i)=>cost[i]+=BigInt(v)*c)
    }
    cost.sort((a,b)=>a<b?-1:a>b?1:0)
    for(let i=0;i<r;i++)total+=cost[i]
    return total
  }
  const ceil=x=>x<=0n?x/unit:(x+unit-1n)/unit
  list(proof[0],4)
  for(const batch of proof[0]){
    list(batch,m)
    const seen=new Set(), next=[]
    for(const item of batch){
      list(item,3,3)
      const [j,a,c]=item
      num(j,m-1);check(pass[j]&&!seen.has(j));seen.add(j)
      const lo=ceil(min(c,Q[j],1n)), hi=-ceil(min(a,Q[j],-1n))
      check(lo<=hi)
      next.push([A[j].map((v,i)=>v-(lo+hi)*Q[j][i]),slack[j]-lo*hi])
    }
    for(const [a,h] of next){A.push(a);R.push(h)}
  }
  const gap=min(proof[1])
  check(gap>0n)
  if(report)report({gap:String(gap),rows:n,comparisons:m,cuts:A.length-m,rounds:proof[0].length})
  return true
}
if(typeof module!=='undefined') module.exports=verify
