// Strict 0.01, doubled midranks. Return first excluded cap for every size.
function frontier(input){
 const {y,B,A,C}=input,n=y.length
 if(n<2||n>3000||![y,B,A,C].every(v=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite))||!y.every(x=>x===0||x===1))throw Error('Expected y binary, B,A,C finite, length 2..3000')
 const b=ranks(B)
 return [A,C].map(s=>{
  const d=ranks(s).map((x,i)=>50*(b[i]-x))
  const inc=d.filter((_,i)=>y[i]).sort((a,b)=>b-a)
  const dec=d.filter((_,i)=>!y[i]).sort((a,b)=>a-b)
  const cap=new Int32Array(n+1),P=new Float64Array(n+1)
  for(let t=1-n;t<n;t++){
   const p=Math.floor((n-t)/2)
   let base=p*(t-n+p),i=0,j=0
   for(const x of d)base+=Math.min(0,x-t)
   for(let k=1;k<=n;k++){
    const a=i<inc.length?inc[i]-t:-Infinity,z=j<dec.length?t-dec[j]:-Infinity
    P[k]=P[k-1]+Math.max(0,a,z)
    if(a>=z)i++;else j++
   }
   let r=0
   for(let k=0;k<=n;k++){
    while(r<=k&&base+P[k]-P[r]>=0)r++
    cap[k]=Math.max(cap[k],r)
   }
  }
  return Array.from(cap)
 })
}
function decide(x,F,bp,limit){
 if(!Number.isInteger(bp)||bp<0||bp>10000||!Number.isInteger(limit)||limit<0||limit>x.y.length)throw Error('Bad limits')
 const a=audit(x,bp,limit)
 let k=1
 while(k<=limit&&F.some(f=>f[k]<=Math.floor(k*bp/10000)))k++
 if(a.adaptive&&k>a.adaptive)throw Error('Inconsistent bounds')
 return {bp,limit,lower:k,plan:a.adaptive??null,baseline:a.status,status:a.adaptive?'feasible':a.status==='excluded'||k>limit?'excluded':'unknown',cases:a.cases||[],equal:a.equal,absolute:a.absolute,full:a.full}
}
function batch(x){
 const F=frontier(x)
 return [.75,1].flatMap(v=>[0,50,100,200,500].map(bp=>decide(x,F,bp,Math.floor(v*x.y.length))))
}
