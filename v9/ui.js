const el=id=>document.getElementById(id)
let input,frontier,cursor=0
const statusText=t=>el('status').textContent=t
function canonical(obj){
  if(Array.isArray(obj))return obj.map(canonical)
  if(obj&&typeof obj==='object')return Object.fromEntries(Object.keys(obj).sort().map(k=>[k,canonical(obj[k])]))
  return obj
}
const encode=obj=>JSON.stringify(canonical(obj))
const packet=()=>({input,frontier})
function install(p,label,b,expected){
  const curve=solve(p)
  if(expected!==undefined&&encode(curve)!==encode(expected))throw Error()
  input=p;frontier=curve
  el('source').textContent=label+' · '+p.labels.length+' HÀNG · '+p.pairs.length+' CẶP'
  el('budget').max=curve.joint.length-1
  el('budget').value=Math.min(b,curve.joint.length-1)
  el('errors').max=p.labels.length;el('errors').value=p.errors
  el('reviewErrors').max=Math.min(p.errors,1)
  el('reviewErrors').value=p.reviewErrors
  el('prices').replaceChildren()
  p.cost.forEach((price,i)=>{
    const row=document.createElement('label'),field=document.createElement('input')
    row.textContent=(i+1)+' · '+(p.known[i]?'Kiểm lại':'Mua')
    Object.assign(field,{type:'number',min:1,max:20,step:1,value:price})
    field.onchange=()=>{
      if(!field.value||!field.checkValidity()){field.value=price;return}
      const cost=[...p.cost];cost[i]=Number(field.value)
      install({...p,cost},'TÙY CHỈNH',Number(el('budget').value))
    }
    row.append(field);el('prices').append(row)
  })
  draw();statusText('')
}
function draw(){
  const b=+el('budget').value,[v,fee,mask]=frontier.joint[b],m=input.pairs.length
  el('money').textContent=b;el('radius').textContent=input.errors
  for(const key of ['buy','review','joint'])el(key).textContent=frontier[key][b][0]+' / '+m
  el('reviewRadius').textContent=input.reviewErrors
  el('blind').hidden=!frontier.fixed
  if(frontier.fixed)el('guarantee').textContent='Cố định '+frontier.fixed[b]+' / '+m+' · Thích nghi '+frontier.adaptive[b]+' / '+m
  const ids=k=>input.known.map((x,i)=>x===k&&(mask>>i&1)?i+1:0).filter(Boolean).join(', ')||'không'
  el('spent').textContent='Chi '+fee+' · Còn '+(b-fee)+' đơn vị'
  el('actions').textContent='Hàng cần mua: '+ids(0)+'. Hàng kiểm lại: '+ids(1)+'.'
  const path=frontier.joint,next=path.findIndex(row=>row[0]>v),limit=path.length-1
  el('threshold').textContent=next<0?'Đã đạt trần '+v+' phán quyết ở mức lỗi này.':'Cần thêm '+(next-b)+' đơn vị để đạt '+path[next][0]+' phán quyết ở ngân sách '+next+'.'
  const x=i=>35+463*i/limit,y=j=>195-170*j/m
  let svg=''
  for(let j=0;j<=m;j++)svg+='<path d="M35 '+y(j)+' H498" stroke="#dee7df"/><text x="14" y="'+(y(j)+5)+'">'+j+'</text>'
  for(const [key,color,dash] of [['joint','#00735e',''],['buy','#b55813','9 5'],['review','#6a50ac','3 5']]){
    const steps=frontier[key].map(([a],i)=>i?'H'+x(i)+'V'+y(a):'M35 '+y(a)).join(' ')
    svg+='<path d="'+steps+'" stroke="'+color+'" fill="none" stroke-width="3" stroke-dasharray="'+dash+'"/>'
  }
  for(let i=0;i<=4;i++){const t=Math.round(i*limit/4);svg+='<text text-anchor="middle" x="'+x(t)+'" y="218">'+t+'</text>'}
  el('chart').innerHTML=svg+'<path d="M'+x(b)+' 12 V195" stroke="#153537" stroke-dasharray="3 4"/><circle cx="'+x(b)+'" cy="'+y(v)+'" r="6" stroke="white" fill="#00735e"/>'
}
const wrap=fn=>async()=>{try{await fn()}catch{statusText('Không xác nhận được. Kiểm tra tệp, mã truy cập hoặc kết nối.')}}
const reset=async()=>install(await (await fetch('/example')).json(),'VÍ DỤ MÔ PHỎNG',21)
el('reset').onclick=wrap(reset)
el('budget').oninput=draw
el('errors').oninput=()=>install({...input,errors:+el('errors').value,reviewErrors:Math.min(input.reviewErrors,+el('errors').value)},'TÙY CHỈNH',+el('budget').value)
el('file').onchange=wrap(async()=>{
  const file=el('file').files[0]
  if(file.size>131072)throw Error()
  const data=JSON.parse(await file.text())
  install(data.input??data,'TỆP NHẬP',21,data.frontier)
})
el('download').onclick=()=>{
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([encode(packet())],{type:'application/json'}))
  a.download='audit-v9.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
async function request(path,body){
  const res=await fetch('/api/v9/'+path,{method:body?'POST':'GET',body,headers:{Authorization:'Bearer '+el('token').value,'Content-Type':'application/json'}})
  if(!res.ok)throw Error()
  return res.json()
}
el('save').onclick=wrap(async()=>{
  const result=await request('plans',encode(packet()))
  el('pin').textContent='Checkpoint '+result.head
  statusText('Đã kiểm tra và lưu.')
})
async function events(after){
  const list=el('events');list.replaceChildren();el('more').hidden=true
  const rows=await request('events?after='+after)
  for(const row of rows){
    const li=document.createElement('li'),button=document.createElement('button')
    button.textContent='Mở #'+row.seq+' · '+row.id.slice(0,12)
    button.onclick=wrap(async()=>{
      const obj=await request('plans/'+row.id)
      const sha=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(encode(obj)))
      if(Array.from(new Uint8Array(sha),x=>x.toString(16).padStart(2,'0')).join('')!==row.id)throw Error()
      install(obj.input,'ĐÃ KIỂM LẠI',+el('budget').value,obj.frontier)
      statusText('Đã kiểm lại toàn bộ ngân sách.')
    })
    li.append(button);list.append(li);cursor=row.seq
  }
  el('more').hidden=rows.length!==100
}
el('history').onclick=wrap(()=>events(0))
el('more').onclick=wrap(()=>events(cursor))
wrap(reset)()
el('reviewErrors').oninput=()=>install({...input,reviewErrors:+el('reviewErrors').value},'TÙY CHỈNH',+el('budget').value)
