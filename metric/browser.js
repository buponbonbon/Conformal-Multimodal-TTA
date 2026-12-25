// Independent prefix implementation. Integer inputs to the two margin checks
// are bounded by n <= 3000. AUROC uses the corrected price identity from S13.
function common(x,r,limit=30000){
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
 const top=G.map(g=>g.length),all=check(top)
 if(!all)return {status:'impossible',n,r,calls:1}
 const sorted=y.map((_,i)=>i).sort((i,j)=>rb[i]-ra[i]-rb[j]+ra[j])
 const d=rb.map((v,i)=>50*(v-ra[i]))
 const label=G.map(g=>y[g[0]]),kind=G.map(g=>cat[g[0]])
 const fOrder=[0,1].map(s=>G.map((_,j)=>j).filter(j=>label[j]===s)
  .sort((i,j)=>(1-2*s)*(order.indexOf(kind[i])-order.indexOf(kind[j]))))
 const group=new Int32Array(n),index=new Int32Array(n)
 G.forEach((g,j)=>g.forEach((i,k)=>{group[i]=j;index[i]=k}))
 const stop=Symbol()
 let nodes=0,witness=top,goal=[0,0]
 function aucOK(t){
  const pos=[],neg=[],free=[]
  let base=0
  for(const i of sorted){
   if(index[i]>=t[group[i]])free.push(d[i])
   else if(y[i]){pos.push(d[i]);base+=d[i]}
   else neg.push(d[i])
  }
  for(let i=0;i<=Math.min(pos.length,r);i++){
   if(i)base-=pos[pos.length-i]
   let b=base
   for(let j=0;j<=Math.min(neg.length,r-i);j++){
    if(j)b+=neg[j-1]
    let p=pos.length-i+j,z=b-p*(n-p)
    for(const v of free){
     const inc=v+2*p+1-n
     if(inc>=0)break
     z+=inc;p++
    }
    if(z<=0)return false
   }
  }
  return true
 }
 function fOK(t){
  const g=Array.from({length:3},()=>[0,0,0,0])
  t.forEach((q,j)=>{g[label[j]][kind[j]]=q;g[2][kind[j]]+=top[j]-q})
  for(let i=0;i<=Math.min(goal[1],r);i++)for(let j=0;j<=Math.min(goal[0],r-i);j++){
   let p=goal[1]-i+j,x=0,z=0
   for(const s of [0,1]){
    let q=s?goal[1]-i:j
    for(const v of order){
     const w=Math.min(g[s][v],q);q-=w
     x+=w*(v>>1);z+=w*(v%2)
    }
   }
   function ok(){
    return 500*(x*(p+4*a)-z*(p+4*b))>(p+4*a)*(p+4*b)&&
     500*(x*(4*p+a)-z*(4*p+b))>(4*p+a)*(4*p+b)
   }
   if(!ok())return false
   for(const v of order)for(let w=0;w<g[2][v];w++){
    p++;x+=v>>1;z+=v%2
    if(!ok())return false
   }
  }
  return true
 }
 function visit(l,h){
  if(++nodes>limit)throw stop
  const f=l.slice(),u=l.slice()
  for(const s of [0,1]){
   let q=goal[s]
   for(const j of fOrder[s])q-=l[j]
   if(q<0)return false
   for(const j of fOrder[s]){
    const w=Math.min(q,h[j]-l[j]);f[j]+=w;q-=w
   }
   if(q)return false
  }
  if(!fOK(f))return false
  for(const s of [0,1]){
   let q=goal[s]
   for(const j of fOrder[s])q-=l[j]
   while(q-->0){
    let best=-1,w=-Infinity
    for(const j of fOrder[s])if(u[j]<h[j]){
     const v=priority(G[j][u[j]])
     if(v>w){best=j;w=v}
    }
    u[best]++
   }
  }
  if(!aucOK(u))return false
  if(fOK(u)){witness=u;return true}
  if(aucOK(f)){witness=f;return true}
  const gaps=f.map((v,i)=>Math.abs(v-u[i])),j=gaps.indexOf(Math.max(...gaps))
  if(!gaps[j])throw Error('Inconsistent bound')
  const m=(f[j]+u[j])>>1,L=l.slice(),H=h.slice()
  L[j]=m+1;H[j]=m
  return visit(l,H)||visit(L,h)
 }
 const total=sum(y)
 function feasible(k){
  for(let p=Math.max(0,k+total-n);p<=Math.min(total,k);p++){
   goal=[k-p,p]
   if(visit(top.map(()=>0),top))return true
  }
  return false
 }
 let lower=0,size=n
 try{
  while(lower<size){
   const mid=(lower+size)>>1
   if(feasible(mid))size=mid;else lower=mid+1
  }
 }catch(e){if(e!==stop)throw e}
 const scaled=check(witness)
 if(!scaled||sum(witness)!==size)throw Error('Independent check failed')
 return {n,r,status:lower===size?'optimal':'bounded',lower,size,cases:ids(witness).map(i=>i+1),scaled,calls:Math.min(nodes,limit)}
}
onmessage=e=>{try{postMessage(common(...e.data))}catch(err){postMessage({error:err.message})}}
