"use strict";
// One fixed prospective answer vector. Costs do not certify actual responses.
function joint(ds,y,r,bp=100){
  const n=y.length
  if(ds.length!==2||ds.some(d=>d.length!==n)||n>30000||!Number.isInteger(r)||r<0||r>5||
     !Number.isInteger(bp)||bp<0||bp>10000||!y.every(v=>v===0||v===1))throw Error('Invalid joint input')
  const ids=y.map((_,i)=>i),empty=ids.map(()=>null)
  const rows=ds.map(d=>frontier(d,empty,r,bp,y))
  const single=rows.map(x=>x.cost)
  if(single.includes(null))return {single,possible:false}
  const union=[...new Set(rows.flatMap(x=>x.zero.concat(x.one)))]
  const sorted=ds.map(d=>ids.slice().sort((i,j)=>d[i]-d[j]))
  // Exact sign check for a mask; independent slow check via assess before return.
  function passes(mask){
    for(let j=0;j<2;j++){
      const d=ds[j],order=sorted[j]
      const f=[0],u=[0],v=[0]
      let p=0,base=0
      for(const i of order){
        if(!mask[i])f.push(f.at(-1)+d[i])
        else if(y[i]){p++;base+=d[i]}
        else if(u.length<=r)u.push(u.at(-1)+d[i])
      }
      if(p<=r||n-p-f.length+1<=r)return false
      for(let a=n-1;a>=0&&v.length<=r;a--){
        const i=order[a]
        if(mask[i]&&y[i])v.push(v.at(-1)+d[i])
      }
      for(let a=0;a<u.length;a++)for(let b=0;b<v.length&&a+b<=r;b++){
        const q=p+a-b
        let l=0,h=f.length-1
        while(l<h){
          const s=(l+h)>>1
          if(10000*(f[s+1]-f[s])>=2*bp*(n-2*(q+s)-1))h=s
          else l=s+1
        }
        const k=q+l
        if(10000*(base+u[a]-v[b]+f[l])<=2*bp*k*(n-k))return false
      }
    }
    return true
  }
  const cuts=ds.map(d=>{
    const w=assess(d,empty,r,bp).best
    const gain=slope=>ids.map(i=>Math.max(0,(y[i]-w.z[i])*(10000*d[i]+slope)))
    const g=gain(2*bp*(2*w.p-n))
    const skip=ids.slice().sort((a,b)=>g[b]-g[a]).slice(0,r)
    const arms=[gain(2*bp*(w.p-n)),gain(2*bp*w.p)]
    for(const arm of arms)for(const i of skip)arm[i]=0
    return {need:1-w.margin,arms,g}
  })
  const grid=Array.from({length:11},(_,i)=>i)
  let cutLower=Infinity
  for(const a of cuts[0].arms)for(const b of cuts[1].arms){
    let lb=0
    for(const w of grid){
      const scores=ids.map(i=>w*a[i]+(10-w)*b[i]).sort((x,y)=>y-x)
      let deficit=w*cuts[0].need+(10-w)*cuts[1].need
      let k=0
      while(k<n&&deficit>0)deficit-=scores[k++]
      lb=Math.max(lb,deficit>0?Infinity:k)
    }
    cutLower=Math.min(cutLower,lb)
  }
  const lower=Math.max(...single,cutLower)
  const mask=new Uint8Array(n)
  function prune(list){
    const risk=i=>Math.max(...cuts.map(c=>c.g[i]/c.need))
    const ordered=list.slice().sort((a,b)=>risk(a)-risk(b)||a-b)
    mask.fill(0)
    for(const i of ordered)mask[i]=1
    const block=Math.max(1,Math.ceil(list.length/128))
    for(let k=0;k<ordered.length;k+=block){
      const chunk=ordered.slice(k,k+block)
      for(const i of chunk)mask[i]=0
      if(!passes(mask))for(const i of chunk)mask[i]=1
    }
    if(!passes(mask))throw Error('Unsafe plan')
    return ordered.filter(i=>mask[i])
  }
  const control=prune(union)
  let best=control
  for(const w of grid){
    const score=ids.map(i=>w*cuts[0].g[i]/cuts[0].need+(10-w)*cuts[1].g[i]/cuts[1].need)
    const order=ids.slice().sort((a,b)=>score[b]-score[a]||a-b)
    const test=k=>{
      mask.fill(0)
      for(let i=0;i<k;i++)mask[order[i]]=1
      return passes(mask)
    }
    if(best.length<=lower||!test(best.length-1))continue
    let l=lower,h=best.length-1
    while(l<h){
      const k=(l+h)>>1
      if(test(k))h=k
      else l=k+1
    }
    best=order.slice(0,l)
  }
  if(best!==control)best=prune(best)
  const reviewed=empty.slice()
  for(const i of best)reviewed[i]=y[i]
  if(best.length<lower||ds.some(d=>assess(d,reviewed,r,bp).blocker))throw Error('Invalid interval')
  return {possible:true,single,union:union.length,control:control.length,cutLower,lower,upper:best.length,ids:best}
}
if(typeof module!=='undefined')module.exports=joint
