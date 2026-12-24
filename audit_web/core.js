"use strict";
// Rows are readers. All columns share one case order.
function audit(data,k,locked={}){
  const {y,A,B,paired}=data
  const fail=s=>{throw Error(s)}
  if(!Array.isArray(y)||!y.length||!y.every(x=>x===0||x===1))fail("Nhãn phải là 0 hoặc 1.")
  const n=y.length, sum=a=>a.reduce((x,z)=>x+z,0)
  if(!sum(y)||sum(y)===n)fail("Cần hai lớp ban đầu.")
  if(k!==null&&(!Number.isInteger(k)||k<0||k>=Math.min(sum(y),n-sum(y))))fail("k phải nhỏ hơn cỡ mỗi lớp.")
  for(const a of [A,B])if(!Array.isArray(a)||a.length<2||!a.every(row=>Array.isArray(row)&&row.length===n&&row.every(Number.isFinite)))fail("Cần ≥2 người mỗi nhóm và đủ điểm số hữu hạn.")
  if(typeof paired!=="boolean"||(paired&&A.length!==B.length))fail("Kiểm tra thiết kế ghép cặp.")
  const labels=y.slice()
  let left=k
  for(const [i,x] of Object.entries(locked)){
    if(!Object.hasOwn(y,i)||!Number.isInteger(+i)||typeof x!=="boolean")fail("Ca không hợp lệ.")
    if(x){labels[i]^=1;if(k!==null)left--}
  }
  if(left<0)fail("Vượt ngân sách lỗi. Dừng chứng nhận.")
  function rank(row){
    const order=row.map((_,i)=>i).sort((i,j)=>row[i]-row[j]),r=[]
    for(let i=0,j;i<n;i=j){
      j=i+1
      while(j<n&&row[order[j]]===row[order[i]])j++
      for(let t=i;t<j;t++)r[order[t]]=(i+1+j)/2
    }
    return r
  }
  const a=A.map(rank),b=B.map(rank)
  function mean(rows,skip){return y.map((_,i)=>sum(rows.map((row,j)=>j===skip?0:row[i]))/(rows.length-(skip>=0)))}
  const panels=[[-1,-1],...a.map((_,i)=>[i,paired?i:-1])]
  if(!paired)b.forEach((_,i)=>panels.push([-1,i]))
  const dot=(r,z)=>sum(r.map((x,i)=>x*z[i]))
  const P=sum(labels),N=n-P
  const free=y.map((_,i)=>i).filter(i=>!Object.hasOwn(locked,i))
  const fixed=labels.map((v,i)=>Object.hasOwn(locked,i)?v:0),q=sum(fixed)
  if(k===null&&(q===n||q+free.length===0))fail("Sau thẩm định không còn đủ hai lớp.")
  function range(r,single){
    if(k===null)return [1,-1].map(dir=>{
      const ids=free.slice().sort((i,j)=>dir*(r[i]-r[j]))
      let best=dir*Infinity,take=0,total=dot(r,fixed)
      for(let s=0;s<=ids.length;s++){
        if(s)total+=r[ids[s-1]]
        const p=q+s
        if(!p||p===n)continue
        const v=(total-(single?p*(p+1)/2:0))/(p*(n-p))
        if(dir*v<dir*best){best=v;take=s}
      }
      return {value:best,flip:ids.filter((i,s)=>Number(s<take)!==y[i])}
    })
    const pool=[[],[]],base=dot(r,labels)
    labels.forEach((v,i)=>{if(!Object.hasOwn(locked,i))pool[v].push(i)})
    return [1,-1].map(dir=>{
      const [up,down]=pool.map((arr,v)=>arr.slice().sort((i,j)=>dir*(1-2*v)*(r[i]-r[j])))
      function prefix(arr){const z=[0];for(const i of arr.slice(0,left))z.push(z.at(-1)+r[i]);return z}
      const u=prefix(up),d=prefix(down)
      let best={value:dir*Infinity}
      for(let i=0;i<u.length;i++)for(let j=0;j<d.length&&i+j<=left;j++){
        const p=P+i-j,value=(base+u[i]-d[j]-(single?p*(p+1)/2:0))/(p*(n-p))
        if(dir*value<dir*best.value)best={value,i,j}
      }
      return {value:best.value,flip:up.slice(0,best.i).concat(down.slice(0,best.j))}
    })
  }
  let sign,full,lo,hi,sepLo=Infinity,sepHi=-Infinity,initial
  panels.forEach(([i,j],panel)=>{
    let x=mean(a,i),z=mean(b,j)
    if(!panel){
      initial=dot(z.map((v,t)=>v-x[t]),y)/(sum(y)*(n-sum(y)))
      sign=initial<0?-1:1
    }
    if(sign<0)[x,z]=[z,x]
    const [l,h]=range(z.map((v,t)=>v-x[t]),false)
    const [xl,xh]=range(x,true),[zl,zh]=range(z,true)
    sepLo=Math.min(sepLo,zl.value-xh.value)
    sepHi=Math.max(sepHi,zh.value-xl.value)
    if(!panel)full=[l.value,h.value]
    if(!lo||l.value<lo.value)lo={...l,panel,omit:[i,j]}
    if(!hi||h.value>hi.value)hi={...h,panel,omit:[i,j]}
  })
  return {initial,sign,full,lo,hi,sepLo,sepHi,left,guaranteed:k!==null||(q>0&&q+free.length<n)}
}
if(typeof module!=="undefined")module.exports=audit

function nextCase(data,k,locked={}){
  if(k===null)throw Error("Đề xuất một bước yêu cầu k hữu hạn.")
  const r=audit(data,k,locked)
  const candidates=[...r.lo.flip,...r.hi.flip].filter(i=>r.lo.flip.includes(i)!==r.hi.flip.includes(i)).sort((a,b)=>a-b)
  const width=r.hi.value-r.lo.value
  let best=width,index=null
  for(const i of candidates){
    const worst=Math.max(...[false,true].map(value=>{
      const branch=audit(data,k,{...locked,[i]:value})
      return branch.hi.value-branch.lo.value
    }))
    if(worst<best-1e-12){best=worst;index=i}
  }
  return {index,width,best,count:candidates.length}
}
if(typeof module!=="undefined")module.exports.nextCase=nextCase
