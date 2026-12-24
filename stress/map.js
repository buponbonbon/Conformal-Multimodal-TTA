// For each number of added positives, the loss margin is convex in removals.
function firstFailure(d,y,bp){
  let base=0
  const U=[],V=[]
  for(let i=0;i<y.length;i++){
    if(y[i]){base+=d[i];V.push(-d[i])}
    else U.push(d[i])
  }
  const n=y.length,p=V.length
  function prefix(a){
    const out=[0]
    for(const v of a.sort((a,b)=>a-b))out.push(out.at(-1)+v)
    return out
  }
  const u=prefix(U),v=prefix(V)
  let best=Math.min(p,n-p)
  for(let a=0;a<best;a++){
    const f=b=>10000*(base+u[a]+v[b])-2*bp*(p+a-b)*(n-p-a+b)
    let l=0,h=Math.min(p,best-a)
    while(l<h){
      const m=(l+h)>>1
      if(f(m+1)<f(m))l=m+1
      else h=m
    }
    if(f(l)>0)continue
    h=l;l=0
    while(l<h){
      const m=(l+h)>>1
      if(f(m)>0)l=m+1
      else h=m
    }
    best=a+l
  }
  return best
}
let census=null
function renderMap(){
  const r=document.getElementById('radius').valueAsNumber
  const area=document.getElementById('curve')
  area.replaceChildren()
  if(!census)return
  if(!Number.isInteger(r)||r<0||r>census.n){
    area.textContent='Chọn số lỗi nguyên từ 0 đến '+census.n
    return
  }
  for(const [bp,pair] of Object.entries(census.first_failure_bp)){
    const k=Math.min(...pair)
    const row=document.createElement('p')
    row.textContent='Δ > '+(+bp/10000).toFixed(3)+'  ·  '+(r<k?'Đạt':'Không đạt')+'  ·  Lỗi đầu tiên B−A / B−C: '+pair.join(' / ')
    row.style.borderLeft='6px solid '+(r<k?'#00836b':'#bd463d')
    row.style.paddingLeft='12px'
    area.append(row)
  }
}
