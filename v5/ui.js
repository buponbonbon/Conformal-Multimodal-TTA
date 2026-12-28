const el=id=>document.getElementById(id)
async function audit(save){
  const status=el('status')
  el('analysis').hidden=true
  status.textContent='Đang kiểm tra'
  try {
    const raw=el('packet').value, key=el('key').value
    if(save)verify(JSON.parse(raw))
    else if(!/^[a-f0-9]{64}$/.test(key))throw Error()
    const response=await fetch('/api/v5/exclusions'+(save?'':'/'+key),{
      method:save?'POST':'GET',body:save?raw:undefined,
      headers:{Authorization:'Bearer '+el('token').value,'Content-Type':'application/json'}})
    if(!response.ok)throw Error()
    const result=await response.json()
    if(save){
      el('key').value=result.id
      status.textContent='Đã lưu. Giữ checkpoint bên ngoài cơ sở dữ liệu '+result.head
    }else{
      verify(result)
      const canonical=JSON.stringify(result,Object.keys(result).sort())
      const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(canonical))
      if(Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')!==key)throw Error()
      el('packet').value=canonical
      explain(result)
      status.textContent='Đã kiểm lại '+result.pairs.length+' cặp, ngân sách 0–'+result.budget
    }
  }catch{status.textContent='Không xác nhận được. Kiểm tra quyền truy cập và chứng thư.'}
}
el('save').onclick=()=>audit(true)
el('load').onclick=()=>audit(false)

function explain(packet){
  verify(packet, data=>{
    el('summary').textContent=data.comparisons+' cặp trên '+data.rows+' hàng. '+data.rounds+
      ' vòng, '+data.cuts+' bất đẳng thức bổ sung. Tổng nhỏ nhất trừ vế phải bằng '+data.gap+
      ' đơn vị nguyên theo hệ số của chứng thư. Đây không phải chênh lệch AUROC.'
    const slider=el('budget')
    slider.max=data.rows
    slider.value=packet.budget
    slider.oninput=()=>{
      el('result').textContent=slider.value+' nhãn. '+(Number(slider.value)<=packet.budget?
        'Không thể xác nhận đồng thời cả nhóm.':'Chứng thư này chưa kết luận được ở mức này.')
    }
    slider.oninput()
    el('analysis').hidden=false
  })
}
el('packet').oninput=()=>{el('analysis').hidden=true;el('status').textContent=''}
el('local').onclick=()=>{
  el('analysis').hidden=true
  try{
    explain(JSON.parse(el('packet').value))
    el('status').textContent='Đã kiểm tại chỗ trên dữ liệu đã phân tích'
  }catch{el('status').textContent='Không xác nhận được'}
}
let cursor=0
async function historyPage(after){
  el('next').hidden=true
  el('list').replaceChildren()
  try{
    const res=await fetch('/api/v5/events?after='+after,{headers:{Authorization:'Bearer '+el('token').value}})
    if(!res.ok)throw Error()
    const events=await res.json()
    for(const row of events){
      const li=document.createElement('li'),button=document.createElement('button')
      button.textContent='#'+row.seq+' · '+row.id.slice(0,12)
      button.onclick=()=>{el('key').value=row.id;audit(false)}
      li.append(button)
      el('list').append(li)
      cursor=row.seq
    }
    el('next').hidden=events.length!==100
    el('status').textContent='Số sự kiện trên trang này '+events.length
  }catch{el('status').textContent='Không đọc được lịch sử'}
}
el('events').onclick=()=>historyPage(0)
el('next').onclick=()=>historyPage(cursor)
