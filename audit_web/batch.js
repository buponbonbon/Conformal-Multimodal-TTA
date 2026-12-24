const audit=require('./core.js')
const [d,rank,brute]=JSON.parse(require('fs').readFileSync(0,'utf8'))
const n=d.y.length,cache=new Map()
function evaluate(ids){
  const key=ids.slice().sort((a,b)=>a-b).join(',')
  if(cache.has(key))return cache.get(key)
  let worst=-1,split
  for(let mask=0;mask<2**ids.length;mask++){
    const lock=Object.fromEntries(ids.map((i,j)=>[i,Boolean(mask&(1<<j))]))
    const {lo,hi}=audit(d,2,lock)
    if(hi.value-lo.value>worst){
      worst=hi.value-lo.value
      split=[...lo.flip,...hi.flip].filter(i=>lo.flip.includes(i)!==hi.flip.includes(i))
    }
  }
  cache.set(key,{worst,split})
  return {worst,split}
}
const start=evaluate([]).worst
let best=start
function search(ids){
  const {worst,split}=evaluate(ids)
  best=Math.min(worst,best)
  if(ids.length<2)for(const i of split)search(ids.concat(i))
}
search([])
const nodes=cache.size
const greedy=[]
for(let j=0;j<2;j++){
  let score=Infinity,chosen
  for(let i=0;i<n;i++)if(!greedy.includes(i)){
    const val=evaluate(greedy.concat(i)).worst
    if(val<score-1e-12){score=val;chosen=i}
  }
  greedy.push(chosen)
}
let err=null
if(brute){
  let exact=Infinity
  for(let i=0;i<n;i++)for(let j=0;j<i;j++)exact=Math.min(exact,evaluate([i,j]).worst)
  err=Math.abs(exact-best)
}
const g=evaluate(greedy).worst,r=evaluate(rank).worst
console.log(JSON.stringify([start,best,r,g,(Math.min(g,r)-best)/start,nodes,err]))
