// Try one plan or prove exclusion for each remaining constant-cap interval.
function refine(x,F,row){
 if(row.status!=='unknown')return row
 const {y,B,A,C}=x,n=y.length,b=ranks(B),ids=()=>y.map((_,i)=>i)
 const D=[A,C].map(s=>ranks(s).map((v,i)=>50*(b[i]-v)))
 const rate=k=>Math.floor(k*row.bp/10000)
 const trace=[]
 let fuel=1200
 function bounds(c,[l,h],r){
  const t=Math.floor((l+h)/2),a=Math.floor((n-t)/2)
  const pair=[l,h].map(s=>{
   let base=a*(s-n+a)
   const g=c.map((v,i)=>{
    if(v<=t)base+=v-s
    return Math.max(0,(2*y[i]-1)*(v-s))
   })
   return {base,g}
  })
  if(!r)return pair
  const [u,v]=pair,G=u.g.map((z,i)=>Math.min(z,v.g[i]))
  const ord=ids().sort((i,j)=>G[j]-G[i]||i-j)
  let p=u.base,q=v.base,m=n
  while(m>r){
   const i=ord[m-1]
   if(p+u.g[i]>=0||q+v.g[i]>=0)break
   p+=u.g[i];q+=v.g[i];m--
  }
  const lam=p<0&&q<0?G[ord[m-1]]:0
  for(const z of pair){
   z.base-=r*lam
   for(let i=0;i<r;i++)z.g[ord[i]]=lam
  }
  return pair
 }
 let plan=null
 function prove(rect,r,k){
  if(--fuel<0)return null
  const [U,V]=D.map((c,i)=>bounds(c,rect[i],r))
  let l=0,h=10000
  while(l<=h){
   const w=(l+h)>>1
   let ok=true
   outer:for(const u of U)for(const v of V){
    const g=u.g.map((z,i)=>w*z+(10000-w)*v.g[i])
    const pick=ids().sort((i,j)=>g[j]-g[i]||i-j).slice(0,k)
    const s=pick.reduce((a,i)=>a+u.g[i],u.base),t=pick.reduce((a,i)=>a+v.g[i],v.base)
    if(w*s+(10000-w)*t>=0){
     ok=false
     if(s>=0&&t>=0){
      if(D.every((c,j)=>{
       const price=Math.floor((rect[j][0]+rect[j][1])/2),p=Math.floor((n-price)/2)
       const gains=pick.map(i=>Math.max(0,(2*y[i]-1)*(c[i]-price))).sort((a,b)=>b-a)
       return p*(price-n+p)+c.reduce((a,z)=>a+Math.min(0,z-price),0)+gains.slice(r).reduce((a,z)=>a+z,0)>0
      })){plan=pick.map(i=>i+1);return null}
     }
     if(s<t)l=w+1;else h=w-1
     break outer
    }
   }
   if(ok)return w
  }
  const [a,b]=rect,i=Number(a[1]-a[0]<b[1]-b[0]),[lo,hi]=rect[i],m=Math.floor((lo+hi)/2)
  if(lo===hi)return null
  const left=prove(i?[a,[lo,m]]:[[lo,m],b],r,k)
  if(left===null)return null
  const right=prove(i?[a,[m+1,hi]]:[[m+1,hi],b],r,k)
  return right===null?null:[left,right]
 }
 let unknown=false
 for(let k=row.lower;k<=row.limit;k++){
  if(F.some(f=>f[k]<=rate(k)))continue
  const r=rate(k)
  while(k<row.limit&&rate(k+1)===r)k++
  const tree=prove([[1-n,n-1],[1-n,n-1]],r,k)
  if(plan)return {...row,status:'feasible',plan:k,cases:plan}
  if(tree===null)unknown=true
  else trace.push({k,r,tree})
 }
 return {...row,status:unknown?'unknown':'excluded',trace}
}
