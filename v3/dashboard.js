'use strict'
const el=id=>document.getElementById(id),range=n=>Array.from({length:n},(_,i)=>i)
const canonical=x=>JSON.stringify(x,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)
 ? Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v).replace(/[\x7f-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))
const hex=s=>new Uint8Array(s.match(/../g).map(x=>parseInt(x,16)))
async function hash(x){
 const bytes=new TextEncoder().encode(canonical(x))
 return [...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('')
}
function check(v){if(!v)throw Error('Kiểm chứng không đạt')}
const sum=a=>a.reduce((x,y)=>x+y,0),asc=(x,y)=>x-y
function ranks(row){
 const ids=range(row.length).sort((i,j)=>row[i]-row[j]),r=[]
 for(let l=0;l<ids.length;){
  let h=l+1
  while(h<ids.length&&row[ids[h]]===row[ids[l]])h++
  for(let i=l;i<h;i++)r[ids[i]]=l+h+1
  l=h
 }
 return r
}
function schema(x,keys){check(x&&canonical(Object.keys(x).sort())===canonical(keys.split(' ').sort()))}
function replay(packet){
 schema(packet,'dataset model archive proof')
 for(const key of ['dataset','model'])check(typeof packet[key]==='string'&&[...packet[key]].length>=1&&[...packet[key]].length<=128)
 schema(packet.archive,'labels pairs')
 schema(packet.proof,'version degree rows cuts lo hi')
 const {archive:a,proof:p}=packet,y=a.labels,m=a.pairs.length,n=y.length
 check([y,a.pairs,p.rows,p.cuts,p.lo,p.hi].every(Array.isArray))
 check(Number.isInteger(p.degree)&&p.degree>=1&&p.degree<=m&&p.rows.every(Array.isArray))
 check(p.cuts.every(c=>Array.isArray(c)&&c.length===2))
 check(n>=2&&n<=1024&&m>=1&&m<=20&&y.every(t=>t===0||t===1))
 check(p.version===3&&p.rows.length===m&&p.cuts.length<=4096&&p.lo.length===n+1&&p.hi.length===n+1)
 const d=a.pairs.map(pair=>{
  check(Array.isArray(pair)&&pair.length===2&&pair.every(r=>Array.isArray(r)&&r.length===n&&r.every(Number.isSafeInteger)))
  const [l,r]=pair.map(ranks)
  return l.map((v,i)=>v-r[i])
 })
 const lo=Array(n+1).fill(0)
 p.rows.forEach((rows,k)=>{
  const fixed=new Set(rows)
  check(rows.length===fixed.size&&rows.every(i=>Number.isInteger(i)&&i>=0&&i<n))
  const positives=sum(rows.map(i=>y[i]))
  const verified=d.filter(row=>{
   let lower=sum(rows.map(i=>row[i]*y[i])),upper=lower,pass=true,fail=true
   const a=row.filter((_,i)=>!fixed.has(i)).sort(asc)
   for(let t=0;t<=a.length;t++){
    if(t){lower+=a[t-1];upper+=a[a.length-t]}
    const h=(positives+t)*(n-positives-t)
    if(50*lower<=h)pass=false
    if(50*upper>h)fail=false
   }
   return pass||fail
  }).length
  check(verified>=k+1)
  lo.fill(k+1,rows.length)
 })
 const pos=sum(y),limits=[]
 const g=d.map(row=>{
  const score=50*sum(row.map((v,i)=>v*y[i]))-pos*(n-pos)
  const h=Math.abs(score)-(score>0?1:0)
  const costs=row.map((v,i)=>Math.max(0,(50*v+2*pos-n)*(2*y[i]-1)*(score>0?1:-1)))
  const bound=new Int32Array(n+1)
  if(score>0)for(const t of [0,1]){
   let acc=0
   costs.filter((v,i)=>y[i]===t&&v>0).sort(asc).forEach((v,i)=>{
    acc+=v
    if(acc<=h+(i+1)**2)bound[i+1]=i+1
   })
  }
  let max=0
  limits.push(Array.from(bound,v=>{max=Math.max(max,v);return h+max*max}))
  return costs
 })
 const scale=g.map(row=>Math.max(1,sum(row))),dead=new Int32Array(1<<m).fill(-1)
 for(const [mask,b] of p.cuts){
  check(Number.isInteger(mask)&&mask>0&&mask<1<<m&&dead[mask]===-1&&Number.isInteger(b)&&b>=0&&b<n)
  const J=range(m).filter(j=>mask>>j&1),min=Math.min(...J.map(j=>scale[j]))
  check(J.length<=p.degree)
  const prices=new Float64Array(n)
  let limit=0
  for(const j of J){
   const x=1e6*min/scale[j],q=Math.floor(x)
   const w=Math.max(1,x-q===0.5?q+(q%2):Math.round(x))
   for(let i=0;i<n;i++)prices[i]+=w*g[j][i]
   limit+=w*limits[j][n-b]
  }
  check(sum(prices.sort().subarray(0,n-b))>limit)
  dead[mask]=b
 }
 const size=new Uint8Array(1<<m),ends=Array(m+1).fill(n)
 for(let step=1;step<dead.length;step*=2){
  for(let i=0;i<step;i++)size[step+i]=size[i]+1
  for(let x=0;x<dead.length;x+=2*step)for(let i=x;i<x+step;i++)dead[i+step]=Math.max(dead[i+step],dead[i])
 }
 for(let i=0;i<dead.length;i++)ends[size[i]]=Math.min(ends[size[i]],dead[i])
 for(let b=0;b<=n;b++)check(p.lo[b]===lo[b]&&p.hi[b]===ends.filter(e=>e<b).length-1&&lo[b]<=p.hi[b])
}
async function request(path,data,nonce){
 const r=await fetch('/api/v3/'+path,{method:data?'POST':'GET',headers:{...(nonce?{'X-Audit-Nonce':nonce}:{}),Authorization:'Bearer '+el('token').value,'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined})
 if(!r.ok)throw Error('HTTP '+r.status)
 return r.json()
}
function draw(packet,b){
 const p=packet.proof,n=p.lo.length-1,m=p.rows.length,active=p.cuts.filter(c=>c[1]>=b)
 for(const [id,value] of Object.entries({low:p.lo[b]+' / '+m,high:p.hi[b]+' / '+m,count:active.length,amount:b,rows:p.lo[b]?p.rows[p.lo[b]-1].map(i=>i+1).join(', '):'∅'}))el(id).textContent=value
 el('cuts').replaceChildren(...active.map(([mask,end])=>{
  const li=document.createElement('li')
  li.textContent='Cặp '+range(m).filter(i=>mask>>i&1).map(i=>i+1).join(', ')+' · hiệu lực đến '+end
  return li
 }))
 const ctx=el('plot').getContext('2d'),x=i=>20+940*i/n,y=v=>247-225*v/m
 ctx.clearRect(0,0,980,270)
 ctx.beginPath()
 for(let i=0;i<=n;i++)ctx.lineTo(x(i),y(p.lo[i]))
 for(let i=n;i>=0;i--)ctx.lineTo(x(i),y(p.hi[i]))
 ctx.closePath();ctx.fillStyle='#b9e5d7';ctx.fill()
 ctx.strokeStyle='#0e7256';ctx.lineWidth=3;ctx.stroke()
 ctx.beginPath();ctx.moveTo(x(b),8);ctx.lineTo(x(b),260);ctx.strokeStyle='#a6471a';ctx.stroke()
}
function download(name,content){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([content]));a.download=name;a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
async function validateReceipt(packet,id,receipt,ctx){
 const {identity,data,nonce,job,pin}=ctx
 check(receipt.event.length===6&&receipt.id===id&&await hash(packet)===id)
 check(receipt.event[1]===identity.project&&receipt.event[3]===identity.actor)
 check(receipt.event[5]===('proof' in data?'import':'create'))
 for(const key of Object.keys(data))check(canonical(packet[key])===canonical(data[key]))
 check(/^[a-f0-9]{64}$/.test(pin)&&receipt.event[2]===id&&await hash([receipt.previous,...receipt.event])===receipt.head)
 const pk=await crypto.subtle.importKey('raw',hex(pin),'Ed25519',false,['verify'])
 check(await crypto.subtle.verify('Ed25519',pk,hex(receipt.signature),hex(receipt.head)))
 const binding=await hash(['frontier-job-v3',nonce,job,receipt.head])
 check(await crypto.subtle.verify('Ed25519',pk,hex(receipt.binding),hex(binding)))
}
async function show(id,receipt,ctx){
 const packet=await request('audits/'+id)
 check(await hash(packet)===id)
 if(receipt)await validateReceipt(packet,id,receipt,ctx)
 replay(packet)
 const p=packet.proof,n=p.lo.length-1,slider=el('budget')
 el('verified').textContent=receipt?'Đã kiểm chữ ký, mã gói và hai cận':'Đã kiểm mã gói và hai cận. Chưa đối chiếu chữ ký lịch sử.'
 el('id').textContent=id+(receipt?' · Mốc '+receipt.head:'')
 el('name').textContent=packet.dataset+' · '+packet.model
 slider.max=n;slider.value=Math.floor(n*.7)
 slider.oninput=()=>draw(packet,Number(slider.value))
 el('plot').onclick=e=>{slider.value=Math.round((e.offsetX/el('plot').clientWidth*980-20)*n/940);slider.oninput()}
 slider.oninput()
 el('csv').onclick=()=>download('curve.csv','budget,lo,hi\n'+p.lo.map((l,i)=>[i,l,p.hi[i]].join(',')).join('\n'))
 el('json').onclick=()=>download('audit.json',canonical(packet))
 el('print').onclick=()=>window.print()
 el('result').hidden=false
}
async function run(mode){
 el('result').hidden=true
 el('state').textContent='Đang kiểm tra…'
 const inputs=document.querySelectorAll('#controls input,#controls button,#controls select')
 inputs.forEach(n=>n.disabled=true)
 try{
  if(mode==='history'){
   const entries=await request('events?limit=100')
   el('past').replaceChildren(new Option('Chọn gói',''),...entries.map(x=>new Option(x.seq+' · '+x.id.slice(0,16),x.id)))
   el('picker').hidden=false
  }else if(mode==='past'){
   await show(el('past').value)
  }else{
   const identity=await request('identity')
   check(identity.key===el('pin').value.trim())
   const data=mode==='demo'?{dataset:'Ví dụ',model:'Cặp A',archive:{labels:[0,1,1,0],pairs:[[[1,2,4,3],[4,2,1,3]],[[2,3,1,4],[3,1,4,2]]]}}:JSON.parse(await el('file').files[0].text())
   const nonce=crypto.randomUUID().replaceAll('-','')
   const {job}=await request('jobs',data,nonce)
   for(let tries=0;tries<600;tries++){
    const res=await request('jobs/'+job)
    el('state').textContent=res.status
    check(res.status!=='rejected')
    if(res.status==='done'){await show(res.receipt.id,res.receipt,{identity,data,nonce,job,pin:el('pin').value.trim()});break}
    await new Promise(r=>setTimeout(r,100))
   }
   check(!el('result').hidden)
  }
  el('state').textContent='Hoàn tất'
 }catch(e){el('state').textContent='Từ chối · '+e.message}
 finally{inputs.forEach(n=>n.disabled=false)}
}
for(const id of ['demo','submit','history'])el(id).onclick=()=>run(id)
el('past').onchange=()=>run('past')
for(const id of ['token','pin','file'])el(id).oninput=()=>{el('result').hidden=true;el('picker').hidden=true;el('state').textContent='Chưa kiểm tra'}
