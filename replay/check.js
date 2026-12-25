// Fixed RSNA S14 profile. The proof is untrusted. No calls to the search code.
const need=(ok,msg)=>{if(!ok)throw Error(msg)}
const n=26684, ids=()=>Array.from({length:n},(_,i)=>i)
async function parse(files,hashes){
 const tables=[]
 for(const [name,digest] of Object.entries(hashes)){
  const bytes=await files(name)
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('')
  need(actual===digest,'Input mismatch '+name)
  const rows=new TextDecoder().decode(bytes).trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
  const table=new Map(rows.map(([id,v])=>[id,Number(v)]))
  need(table.size===n&&rows.length===n,'IDs')
  tables.push(table)
 }
 const keys=[...tables[0].keys()].sort()
 const [y,...scores]=tables.map(t=>keys.map(k=>t.get(k)))
 need(y.every(x=>x===0||x===1),'labels')
 const ranks=scores.map(s=>{
  need(s.every(Number.isFinite),'scores')
  const a=ids().sort((i,j)=>s[i]-s[j]),r=[]
  for(let i=0,j;i<n;i=j){
   j=i+1
   while(j<n&&s[a[j]]===s[a[i]])j++
   for(let k=i;k<j;k++)r[a[k]]=i+j+1
  }
  return r
 })
 return [y,ranks.slice(1).map(b=>b.map((x,i)=>50*(ranks[0][i]-x)))]
}
// Enumerate removals and additions separately. Minimize free count by binary search.
function worst(c,y,S,r){
 const p=[[],[],[]]
 c.forEach((x,i)=>p[S.has(i)?y[i]:2].push(x))
 const [B,A,F]=p.map(v=>{
  let sum=0
  return [0,...v.sort((a,b)=>a-b).map(x=>sum+=x)]
 })
 let ans=Infinity
 for(let i=Math.max(0,A.length-1-r);i<A.length;i++)
 for(let j=0;j<=r-(A.length-1-i)&&j<B.length;j++){
  let l=0,h=F.length-1
  const value=k=>A[i]+B[j]+F[k]-(i+j+k)*(n-i-j-k)
  while(l<h){
   let m=(l+h)>>1
   if(value(m+1)<value(m))l=m+1
   else h=m
  }
  ans=Math.min(ans,value(l))
 }
 return ans
}
function endpoints(c,y,[l,h],r){
 const t=Math.floor((l+h)/2),a=Math.floor((n-t)/2)
 const pair=[l,h].map(s=>{
  let base=a*(s-n+a)
  const g=Float64Array.from(c,(x,i)=>{
   if(x<=t)base+=x-s
   return Math.max(0,(2*y[i]-1)*(x-s))
  })
  return {base,g}
 })
 if(!r)return pair
 const [x,z]=pair, floor=x.g.map((v,i)=>Math.min(v,z.g[i]))
 const order=Int32Array.from(ids()).sort((i,j)=>floor[j]-floor[i]||i-j)
 let u=x.base,v=z.base,k=n
 while(k>r){
  const i=order[k-1]
  if(u+x.g[i]>=0||v+z.g[i]>=0)break
  u+=x.g[i];v+=z.g[i];k--
 }
 const lambda=u<0&&v<0?floor[order[k-1]]:0
 for(const side of pair){
  side.base-=r*lambda
  for(let i=0;i<r;i++)side.g[order[i]]=lambda
 }
 return pair
}
function replay([y,D],proof,progress=()=>{}){
 need(Array.isArray(proof)&&proof.length>0&&proof.length<=n,'format')
 let next=0,leaves=0
 for(const b of proof){
  need(b.low===next&&Number.isInteger(b.high)&&b.high>=next&&b.high<n,'coverage')
  need(b.r===Math.floor(next*167/10000),'cap')
  next=b.high+1
 }
 need(Math.floor(next*167/10000)>=286,'tail')
 const gain=(c,i)=>Math.max(0,(2*y[i]-1)*(c[i]-(c===D[0]?12100:13600)))
 const score=ids().map(i=>130*gain(D[0],i)+870*gain(D[1],i))
 const order=ids().sort((i,j)=>score[j]-score[i]||i-j)
 const plan=k=>new Set(order.slice(0,k))
 const values=(k,r)=>D.map(c=>worst(c,y,plan(k),r))
 const selected=values(17035,283),full=values(n,286)
 need(Math.min(...selected)>0&&Math.min(...full)<=0,'boundary')
 const frontier=[]
 for(const {low,high,r,tree} of proof){
  let limit=n
  function walk(rect,w){
   if(Array.isArray(w)){
    const [a,b]=rect,i=Number(a[1]-a[0]<b[1]-b[0]),[l,h]=rect[i],m=Math.floor((l+h)/2)
    need(w.length===2&&l<h,'split')
    walk(i?[a,[l,m]]:[[l,m],b],w[0])
    walk(i?[a,[m+1,h]]:[[m+1,h],b],w[1])
    return
   }
   need(Number.isInteger(w)&&w>=0&&w<=10000,'weight')
   leaves++
   const [A,B]=D.map((c,i)=>endpoints(c,y,rect[i],r))
   for(const x of A)for(const z of B){
    const g=x.g.map((v,i)=>w*v+(10000-w)*z.g[i]).sort()
    let sum=w*x.base+(10000-w)*z.base
    need(sum<0,'base')
    for(let k=1;k<=limit;k++){
     sum+=g[n-k]
     if(sum>=0){limit=k-1;break}
    }
    need(limit>=high,'corner')
   }
  }
  walk([[1-n,n-1],[1-n,n-1]],tree)
  frontier.push({low,high,r,limit})
  progress(frontier.length,leaves)
 }
 // Extend each exclusion through its last strictly negative budget.
 // At the next uncovered size the next cap must already be forced.
 let end=-1,ratio=0
 for(const {r,limit} of [...frontier,{r:286,limit:n}]){
  if(limit<=end)continue
  if(r)ratio=Math.max(ratio,r/(end+1))
  end=limit
 }
 return {selected,full,leaves,frontier,upper:ratio,lower:284/17035}
}
