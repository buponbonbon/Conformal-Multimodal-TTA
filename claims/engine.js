"use strict";
// Integer margins in units of 1 / (2 * basis * P * N).
function twiceRanks(scores) {
  const ids=scores.map((_,i)=>i).sort((i,j)=>scores[i]-scores[j]), ranks=[]
  for(let i=0,j;i<ids.length;i=j){
    j=i+1
    while(j<ids.length && scores[ids[j]]===scores[ids[i]])j++
    for(let s=i;s<j;s++)ranks[ids[s]]=i+j+1
  }
  return ranks
}
function contrast(data){
  const {A,B,y}=data
  if(!Array.isArray(y)||y.length<2||y.length>100000||!y.includes(0)||!y.includes(1)||!y.every(x=>x===0||x===1))
    throw Error('Cần 2 đến 100.000 ca, có cả hai lớp 0 và 1.')
  for(const s of [A,B])if(!Array.isArray(s)||s.length!==y.length||!s.every(Number.isFinite))
    throw Error('A và B phải có một điểm hữu hạn cho mỗi nhãn.')
  const a=twiceRanks(A)
  return twiceRanks(B).map((v,i)=>v-a[i])
}
// d: twice the rank difference, or the sum for several paired readers.
function assess(d,labels,r,bp=100,readers=1){
  const n=d.length, free=[],neg=[],pos=[]
  if(!Number.isInteger(r)||r<0||r>n||!Number.isInteger(bp)||bp<0||bp>10000||
     labels.length!==n||!labels.every(v=>v===null||v===0||v===1))throw Error('Ngân sách hoặc nhãn không hợp lệ.')
  if(50000*readers*n*n>Number.MAX_SAFE_INTEGER)throw Error('Vượt miền số nguyên chính xác.')
  labels.forEach((v,i)=>(v===null?free:v===1?pos:neg).push(i))
  free.sort((i,j)=>d[i]-d[j])
  neg.sort((i,j)=>d[i]-d[j])
  pos.sort((i,j)=>d[j]-d[i])
  function prefix(arr){
    const z=[0]
    for(const i of arr)z.push(z.at(-1)+d[i])
    return z
  }
  const F=prefix(free),U=prefix(neg),V=prefix(pos)
  const scale=2*readers*bp
  let best=null,first=null
  for(let u=0;u<=Math.min(neg.length,r);u++){
    for(let v=0;v<=Math.min(pos.length,r-u);v++){
      const q=pos.length+u-v
      let l=0,h=free.length
      while(l<h){
        const s=(l+h)>>1
        if(10000*d[free[s]]-scale*(n-2*(q+s)-1)>=0)h=s
        else l=s+1
      }
      const p=q+l
      const margin=10000*(V.at(-1)+U[u]-V[v]+F[l])-scale*p*(n-p)
      const w={u,v,s:l,p,margin}
      if(!best||margin<best.margin)best=w
      if(margin<=0&&(!first||u+v<first.u+first.v))first=w
    }
  }
  function materialize(w){
    const z=labels.slice()
    free.forEach((i,j)=>z[i]=Number(j<w.s))
    for(const i of neg.slice(0,w.u))z[i]=1
    for(const i of pos.slice(0,w.v))z[i]=0
    return {...w,z}
  }
  return {best:materialize(best),blocker:first?materialize(first):null,
    guaranteedClasses:Math.min(pos.length,neg.length)>r,
    minChecks:first?r-first.u-first.v+1:0,
    remaining:free.length}
}
if(typeof module!=='undefined')module.exports={contrast,assess}
