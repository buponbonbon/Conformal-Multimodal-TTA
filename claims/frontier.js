"use strict";
// plan=null permits any future answers. Otherwise plan is a binary response table.
// This optimizer is a bound, not an instruction to reviewers.
function frontier(d,labels,r,bp,plan=null,readers=1){
  const n=d.length,scale=2*bp*readers
  if(labels.length!==n||!labels.every(x=>x===null||x===0||x===1)||
     !Number.isInteger(r)||r<0||r>n||!Number.isInteger(bp)||bp<0||bp>10000||
     (plan!==null&&(plan.length!==n||!plan.every(x=>x===0||x===1)))||
     50000*readers*n*n>Number.MAX_SAFE_INTEGER)throw Error("Invalid frontier input")
  const free=[],old0=[],old1=[]
  labels.forEach((v,i)=>(v===null?free:v===0?old0:old1).push(i))
  free.sort((i,j)=>d[i]-d[j])
  old0.sort((i,j)=>d[i]-d[j])
  old1.sort((i,j)=>d[j]-d[i])
  const m=free.length,low=[],high=[],lc=[0],hc=[0]
  for(const i of free){
    if(!plan||plan[i]===0)low.push(i)
    if(!plan||plan[i]===1)high.push(i)
    lc.push(low.length);hc.push(high.length)
  }
  high.reverse()
  function prefix(ids){
    const s=[0]
    for(const i of ids)s.push(s.at(-1)+d[i])
    return s
  }
  const L=prefix(low),H=prefix(high),F=prefix(free),base=prefix(old1).at(-1)
  function merge(old,add,size,sign){
    const sums=[0]
    let i=0,j=0
    while(sums.length<=r&&(i<old.length||j<size)){
      const fromOld=j===size||(i<old.length&&sign*d[old[i]]<=sign*d[add[j]])
      sums.push(sums.at(-1)+d[fromOld?old[i++]:add[j++]])
    }
    return sums
  }
  let nodes=0
  function passes(x,y){
    nodes++
    if(old0.length+x<=r||old1.length+y<=r)return false
    const U=merge(old0,low,x,1),V=merge(old1,high,y,-1)
    for(let u=0;u<U.length;u++)for(let v=0;v<V.length&&u+v<=r;v++){
      const q=old1.length+y+u-v
      // Binary search over original sorted indices, including removed elements.
      // The derivative extended across removed positions stays nondecreasing.
      let l=0,h=m
      while(l<h){
        const k=(l+h)>>1
        const s=k-Math.min(lc[k],x)-Math.max(0,hc[k]-high.length+y)
        if(10000*d[free[k]]-scale*(n-2*(q+s)-1)>=0)h=k
        else l=k+1
      }
      const left=Math.min(lc[l],x),right=Math.max(0,hc[l]-high.length+y)
      const p=q+l-left-right
      const sum=base+H[y-right]+U[u]-V[v]+F[l]-L[left]
      if(10000*sum<=scale*p*(n-p))return false
    }
    return true
  }
  let best=null,y=high.length
  for(let x=0;x<=low.length;x++){
    y=Math.min(y,m-x)
    if(!passes(x,y))continue
    while(y>0&&passes(x,y-1))y--
    if(!best||x+y<best.cost)best={cost:x+y,x,y}
    if(y===0)break
  }
  if(!best)return {cost:null,nodes}
  return {...best,nodes,zero:low.slice(0,best.x),one:high.slice(0,best.y)}
}
if(typeof module!=='undefined')module.exports=frontier
