// Counts and fees for partial archives are supplied by the direct-pair verifier.
function coverCosts({N,O,Y,n,cost,values},B,loss){
  const worlds=[]
  for(let x=0;x<N;x++)if((x&O)===(Y&O))worlds.push(x)
  const fees=Array(N).fill(0)
  for(let a=1;a<N;a++)for(let i=0;i<n;i++)if(a>>i&1)fees[a]+=cost[i]
  const need=worlds.map(x=>{
    let v=0
    for(let a=0;a<N;a++)if(fees[a]<=B)v=Math.max(v,values.get(a*N+(x&(O|a))))
    return v-loss
  })
  let fixed=Infinity
  for(let a=0;a<N;a++)if(fees[a]<fixed&&worlds.every((x,j)=>values.get(a*N+(x&(O|a)))>=need[j]))fixed=fees[a]
  const memo=new Map()
  function visit(a,x){
    const key=a*N+x
    if(memo.has(key))return memo.get(key)
    const v=values.get(key)
    if(worlds.every((w,j)=>(w&(O|a))!==x||v>=need[j]))return fees[a]
    let best=Infinity
    for(let i=0;i<n;i++){
      const bit=1<<i
      if(a&bit)continue
      const lo=visit(a|bit,x)
      if(lo<best)best=Math.min(best,bit&O?lo:Math.max(lo,visit(a|bit,x|bit)))
    }
    memo.set(key,best)
    return best
  }
  return [visit(0,Y&O),fixed]
}
if(typeof module!=='undefined')module.exports=coverCosts
