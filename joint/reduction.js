"use strict"
const fs=require('fs'),{assess,contrast}=require('../claims/engine.js')
function twiceWins(s,z){
  let total=0
  for(let i=0;i<s.length;i++)if(z[i])
    for(let j=0;j<s.length;j++)if(!z[j])total+=2*Number(s[i]>s[j])+Number(s[i]===s[j])
  return total
}
const summary=[]
for(const r of [0,1,2]){
  const L=3+r+1,n=20*L,B=Array.from({length:n},(_,i)=>i)
  const anchors=Array.from({length:L+r},(_,i)=>i<L?i:2*L+i-L)
  let checks=0,successes=0
  for(let row=1;row<8;row++){
    const A=B.slice(),base=B.map(()=>null)
    function swap(i,j){[A[i],A[j]]=[A[j],A[i]]}
    for(const i of anchors){
      swap(i,i+L)
      base[i]=0
      base[i+L]=1
    }
    for(let j=0;j<3;j++){
      const v=4*L+2*j
      base[v]=0
      if(row&(1<<j))swap(v,v+1)
    }
    const d=contrast({A,B,y:base.map(v=>v??0)})
    for(let mask=0;mask<8;mask++){
      const labels=base.slice()
      for(let j=0;j<3;j++)if(mask&(1<<j))labels[4*L+2*j+1]=1
      const w=assess(d,labels,r,100)
      const z=labels.map(v=>v??0)
      for(const i of anchors.slice(0,r))z[i+L]=0
      let need=n/2-z.reduce((s,v)=>s+v,0)
      for(let i=4*L+6;need>0&&i<n;i++,need--)z[i]=1
      const t=(row&mask).toString(2).split('1').length-1
      const value=10000*(twiceWins(B,z)-twiceWins(A,z))-200*(n/2)**2
      if(need!==0||value!==20000*t||w.best.margin!==value)throw Error('bad construction')
    }
  }
  // Any nonempty row incidence is allowed, independently for all three competitors.
  for(let a=1;a<=7;a++)for(let b=1;b<=7;b++)for(let c=1;c<=7;c++)for(let mask=0;mask<8;mask++){
    checks++
    const covered=[a,b,c].every(row=>(row&mask)!==0)
    const sets=[0,1,2].map(i=>[a,b,c].flatMap((row,j)=>row&(1<<i)?[j]:[]))
    const union=new Set(sets.flatMap((s,i)=>mask&(1<<i)?s:[]))
    if(covered!==(union.size===3))throw Error('bad cover')
    if(covered)successes++
  }
  summary.push({r,unique_row_checks:56,combinations:checks,successes})
}
fs.mkdirSync('results/E045')
fs.writeFileSync('results/E045/checks.json',JSON.stringify(summary,null,2)+'\n')
console.log(summary)
