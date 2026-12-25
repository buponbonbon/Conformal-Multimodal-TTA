// Independent prefix implementation. Integer inputs to the two margin checks
// are bounded by n <= 3000. AUROC uses the corrected price identity from S13.
function common(x,r,limit=2500){
 const {B,A,y}=x,n=y.length
 if(n<2||n>3000||![B,A,y].every(a=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite))||
 !y.every(a=>a===0||a===1)||!Number.isInteger(r)||r<0||r>5)throw Error('Expected equal arrays B, A and binary y. Use 2–3000 rows and 0–5 errors.')
 const rb=ranks(B),ra=ranks(A),cat=B.map((v,i)=>2*Number(v>=.5)+Number(A[i]>=.5))
 const b=cat.filter(v=>v>=2).length,a=cat.filter(v=>v%2).length
 if(!b||!a)throw Error('Both classifiers must predict at least one positive at 0.5.')
 const bins=Array.from({length:8},()=>[])
 const priority=i=>(2*y[i]-1)*(rb[i]-ra[i])
 cat.forEach((v,i)=>bins[2*v+y[i]].push(i))
 const G=bins.filter(t=>t.length).map(t=>t.sort((i,j)=>priority(j)-priority(i)||i-j))
 const ids=t=>G.flatMap((g,i)=>g.slice(0,t[i])).sort((i,j)=>i-j)
 const sum=t=>t.reduce((v,w)=>v+w,0)
 const order=a<b?[1,3,0,2]:[1,0,3,2]
 function check(t){
  const mask=new Uint8Array(n)
  for(const i of ids(t))mask[i]=1
  const auc=audit({B,A,C:A,y},0,n,{mask,r,exact:true})[0].minimum
  if(auc<=0)return null
  const count=Array.from({length:3},()=>[0,0,0,0])
  cat.forEach((v,i)=>count[mask[i]?y[i]:2][v]++)
  const P=sum(count[1]),N=sum(count[0]),F=sum(count[2])
  // Prefix true-positive counts in each group, sorted by the fixed cost order.
  const T=count.map(g=>{
   let i=0,j=0,arr=[[0,0]]
   for(const v of order)for(let k=0;k<g[v];k++)arr.push([i+=Number(v>=2),j+=v%2])
   return arr
  })
  let lo=Infinity,hi=Infinity
  for(let d=0;d<=Math.min(P,r);d++)for(let e=0;e<=Math.min(N,r-d);e++){
   const X=T[1][P-d],Y=T[0][e]
   for(let f=0;f<=F;f++){
    const p=P-d+e+f,i=X[0]+Y[0]+T[2][f][0],j=X[1]+Y[1]+T[2][f][1]
    const slack=(U,V)=>500*(i*V-j*U)-U*V
    lo=Math.min(lo,slack(p+4*b,p+4*a))
    hi=Math.min(hi,slack(4*p+b,4*p+a))
    if(lo<=0||hi<=0)return null
   }
  }
  return {auc,lo,hi}
 }
 const top=G.map(g=>g.length),cache=new Map()
 const stop=Symbol()
 function ok(t){
  const k=t.join(',')
  if(!cache.has(k)){
   if(cache.size>=limit)throw stop
   cache.set(k,check(t))
  }
  return cache.get(k)
 }
 if(!ok(top))return {status:'impossible',n,r,calls:1}
 let best=top,lb=0,status='optimal'
 function change(v,i,z){const w=v.slice();w[i]=z;return w}
 function minAt(u,l,i){
  let a=l[i],b=u[i]
  while(a<b){
   const m=(a+b)>>1
   if(ok(change(u,i,m)))b=m;else a=m+1
  }
  return a
 }
 function visit(l,u,root){
  if(sum(l)>=sum(best)||!ok(u))return
  if(sum(u)<sum(best))best=u
  l=l.map((_,j)=>minAt(u,l,j))
  if(root)lb=sum(l)
  if(sum(l)>=sum(best))return
  if(ok(l)){best=l;return}
  if(root)for(const order of [G.map((_,j)=>j),G.map((_,j)=>j).reverse()]){
   let v=u
   for(const j of order){v=change(v,j,minAt(v,l,j));if(sum(v)<sum(best))best=v}
  }
  if(sum(l)>=sum(best))return
  u=u.map((v,j)=>Math.min(v,l[j]+sum(best)-1-sum(l)))
  if(!ok(u))return
  const gap=u.map((v,j)=>v-l[j]),j=gap.indexOf(Math.max(...gap))
  if(!gap[j])return
  const m=(u[j]+l[j])>>1
  visit(l,change(u,j,m),false)
  visit(change(l,j,m+1),u,false)
 }
 try{visit(top.map(()=>0),top,true);lb=sum(best)}
 catch(e){if(e!==stop)throw e;status='bounded'}
 return {n,r,status,lower:lb,size:sum(best),cases:ids(best).map(i=>i+1),scaled:check(best),calls:cache.size}
}
onmessage=e=>{try{postMessage(common(...e.data))}catch(err){postMessage({error:err.message})}}
