const el=id=>document.getElementById(id)
async function audit(save){
  const status=el('status')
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
      status.textContent='Đã kiểm lại '+result.pairs.length+' cặp, ngân sách 0–'+result.budget
    }
  }catch{status.textContent='Không xác nhận được. Kiểm tra quyền truy cập và chứng thư.'}
}
el('save').onclick=()=>audit(true)
el('load').onclick=()=>audit(false)
