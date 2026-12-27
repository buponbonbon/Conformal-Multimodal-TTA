function verify({scores,y,m,packet}) {
 const n=1024,b=716,ok=x=>{if(!x) throw Error("Invalid input or unsupported certificate")};
 const sum=a=>a.reduce((x,y)=>x+y,0),id=(i,n)=>Number.isInteger(i)&&i>=0&&i<n;
 ok([10,20].includes(m)&&scores.length===20&&y.length===n&&y.every(t=>id(t,2)));
 const ranks=scores.map(a=>{
  ok(a.length===n&&a.every(Number.isFinite));
  let I=a.map((_,i)=>i).sort((i,j)=>a[i]-a[j]),r=[];
  for(let i=0,j;i<n;i=j){j=i+1;while(j<n&&a[I[i]]===a[I[j]])j++;
   for(let l=i;l<j;l++)r[I[l]]=i+j+1}
  return r
 });
 const {rows,proof,lo,hi}=packet,seen=new Set(rows);
 ok(rows.length===b&&seen.size===b&&rows.every(i=>id(i,n))&&proof.length<=20000);
 let p=sum(y),a=sum(rows.map(i=>y[i])),G=[],H=[],labels=[];
 for(let j=0;j<m;j++){
  let l=j*20/m,d=ranks[l].map((v,i)=>v-ranks[(l+1)%20][i]);
  let f=50*sum(d.map((v,i)=>v*y[i]))-p*(n-p),s=f>0?1:-1;
  let g=d.map((v,i)=>Math.max(0,s*(50*v+2*p-n)*(2*y[i]-1)));
  let h=Math.abs(f)-(s>0?1:0),u=0;
  if(s>0)for(let t of [0,1]){
   let z=0;
   g.filter((v,i)=>v>0&&y[i]===t).sort((x,y)=>x-y).slice(0,n-b).forEach((v,i)=>{
    z+=v;if(z<=h+(i+1)**2)u=Math.max(u,i+1)
   })
  }
  G.push(g);H.push(h+u*u);
  let free=d.filter((_,i)=>!seen.has(i)).sort((x,y)=>x-y);
  let min=sum(rows.map(i=>d[i]*y[i])),max=min,pass=true,fail=true;
  for(let k=0;k<=free.length;k++){
    let threshold=(a+k)*(n-a-k);
    if(50*min<=threshold)pass=false;
    if(50*max>threshold)fail=false;
    if(k<free.length){min+=free[k];max+=free[free.length-1-k]}
  }
  labels.push(pass?'PASS':fail?'FAIL':'OPEN')
 }
 ok(labels.filter(x=>x!=='OPEN').length===lo&&id(hi,m+1)&&hi>=lo);
 let blocked=new Uint8Array(1<<m);
 for(let [J,w] of proof){
  ok(J.length===w.length&&J.length===new Set(J).size&&J.every(i=>id(i,m))&&w.every(v=>id(v,1000001)));
  let price=new Float64Array(n),cap=0,mask=0;
  J.forEach((j,k)=>{mask|=1<<j;cap+=H[j]*w[k];for(let i=0;i<n;i++)price[i]+=G[j][i]*w[k]});
  ok(sum(price.sort().slice(0,n-b))>cap);blocked[mask]=1
 }
 let counts=new Uint8Array(1<<m);
 for(let i=1;i<blocked.length;i*=2)for(let j=0;j<blocked.length;j+=2*i)
  for(let k=j;k<j+i;k++)blocked[k+i]|=blocked[k];
 for(let i=1;i<blocked.length;i++){counts[i]=counts[i>>1]+(i&1);ok(blocked[i]||counts[i]<=hi)}
 return {lo,hi,labels,proofs:proof.length};
}
