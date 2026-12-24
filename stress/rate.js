// Fixed historical answers only. Coefficients c=50*d, penalty p(n-p).
// n<=30000, all integer sums bounded by 10*100*n^2 plus penalty terms.
function proportionalAudit(ds,y,bp,fullFail,priorLower){
  const n=y.length
  if(!Number.isInteger(bp)||bp<0||bp>10000||n>30000)throw Error('Tỷ lệ cần số nguyên từ 0 đến 10000 bp.')
  const ids=y.map((_,i)=>i)
  const tables=ds.map(d=>{
    const c=d.map(v=>50*v)
    const sort=ids.slice().sort((i,j)=>c[i]-c[j]||i-j)
    let total=0,base=0,p=0
    for(let j=1;j<=n;j++){
      total+=c[sort[j-1]]
      if(total-j*(n-j)<base){base=total-j*(n-j);p=j}
    }
    const gain=t=>c.map((v,i)=>Math.max(0,(2*y[i]-1)*(v-t)))
    const g=gain(n-2*p)
    const attack=ids.slice().sort((i,j)=>g[j]-g[i]||i-j)
    const intercept=c.reduce((s,v)=>s+Math.min(v,0),0)-Math.floor(n*n/4)
    const slope=Math.floor(n/2)-c.filter(v=>v<0).length
    const corners=[1-n,n-1].map(t=>({value:intercept+t*slope,gain:gain(t)}))
    return {c,sort,g,attack,corners}
  })
  function lower(r){
    const drop=tables.map(t=>new Set(t.attack.slice(0,r)))
    let answer=0
    for(const w of [5,4,6,3,7,2,8,1,9,0,10]){
      let possible=n+1
      for(const a of tables[0].corners)for(const b of tables[1].corners){
        let need=10-w*a.value-(10-w)*b.value
        const g=ids.map(i=>(drop[0].has(i)?0:w*a.gain[i])+(drop[1].has(i)?0:(10-w)*b.gain[i])).sort((a,b)=>b-a)
        let k=0
        while(k<n&&need>0)need-=g[k++]
        possible=Math.min(possible,need>0?n+1:k)
      }
      answer=Math.max(answer,possible)
      if(Math.floor(answer*bp/10000)>=fullFail)break
    }
    return answer
  }
  let L=0
  const trace=[]
  for(let j=0;j<8;j++){
    const r=Math.floor(L*bp/10000)
    trace.push({L,r})
    if(r>=fullFail||L>n)return {bp,trace,status:'excluded'}
    const next=Math.max(r>=1?priorLower:0,lower(r))
    if(next<=L)break
    L=next
  }
  // Recheck equal-weight rank-gain prefix without trusting the forecast.
  const score=ids.map(i=>tables[0].g[i]+tables[1].g[i])
  const order=ids.slice().sort((i,j)=>score[j]-score[i]||i-j)
  function ok(k,r){
    const sel=new Uint8Array(n)
    for(let i=0;i<k;i++)sel[order[i]]=1
    for(const {sort,c} of tables){
      const f=[0],u=[0],v=[0]
      let p=0,base=0
      for(const i of sort){
        if(!sel[i])f.push(f.at(-1)+c[i])
        else if(y[i]){p++;base+=c[i]}
        else if(u.length<=r)u.push(u.at(-1)+c[i])
      }
      if(p<=r||k-p<=r)return false
      for(let i=n-1;i>=0&&v.length<=r;i--){
        const j=sort[i]
        if(sel[j]&&y[j])v.push(v.at(-1)-c[j])
      }
      for(let a=0;a<=r;a++)for(let b=0;b<=r-a;b++){
        let l=0,h=f.length-1
        const q=p+a-b
        while(l<h){
          const j=(l+h)>>1
          if(f[j+1]-f[j]>=n-2*(q+j)-1)h=j
          else l=j+1
        }
        if(base+u[a]+v[b]+f[l]<=(q+l)*(n-q-l))return false
      }
    }
    return true
  }
  let r=Math.floor(L*bp/10000)
  for(let j=0;j<20&&r<fullFail&&r<=350;j++){
    let l=L,h=n
    while(l<h){
      const k=(l+h)>>1
      if(ok(k,r))h=k
      else l=k+1
    }
    const actual=Math.floor(bp*l/10000)
    if(actual===r&&ok(l,r))return {bp,trace,status:'feasible',lower:L,images:l,r,cases:order.slice(0,l).map(i=>i+1)}
    r=actual
  }
  if(Math.floor(bp*n/10000)<fullFail)
    return {bp,trace,status:'feasible',lower:L,images:n,r:Math.floor(bp*n/10000),cases:ids.map(i=>i+1)}
  return {bp,trace,status:'unresolved',lower:L}
}
