const el=id=>document.getElementById(id)
const names=x=>bits(x).map(i=>i+1).join(', ')||'∅'
function draw(p){
    const slider=el('budget')
    slider.max=p.frontier.length-1
    slider.value=Math.floor(slider.max/2)
    function update(){
        const b=Number(slider.value),f=p.frontier[b]
        el('amount').textContent=b
        el('result').textContent=f.count+' / '+p.flips.length+' phán quyết được chứng nhận'
        el('rows').textContent='Hàng đã chọn · '+names(f.rows)+'  —  So sánh · '+names(f.coalition)
        el('chart').replaceChildren(...p.frontier.map(x=>{
            const bar=document.createElement('button')
            bar.style.height=(18+82*x.count/p.flips.length)+'%'
            bar.textContent=x.count
            bar.setAttribute('aria-label','Ngân sách '+x.budget)
            bar.setAttribute('aria-pressed',x.budget===b)
            bar.onclick=()=>{slider.value=x.budget;update()}
            return bar
        }))
        const active=p.conflicts.filter(x=>x.first<=b&&b<=x.last)
        el('title').textContent=active.length+' xung đột tối tiểu'
        el('list').replaceChildren(...active.map(x=>{
            const li=document.createElement('li'),details=document.createElement('details')
            const summary=document.createElement('summary')
            summary.textContent='Nhóm '+names(x.coalition)+' · ngân sách '+x.first+'–'+x.last+' · cần '+x.required+' hàng'
            details.append(summary,'Nghiệm tại ngưỡng gồm hàng '+names(x.rows)+'. ')
            bits(x.coalition).forEach((i,j)=>details.append('Bỏ so sánh '+(i+1)+' thì đủ với hàng '+names(x.deletions[j])+'. '))
            li.append(details)
            return li
        }))
    }
    slider.oninput=update
    update()
    el('view').hidden=false
}
async function request(path,obj){
    const res=await fetch(path,obj?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)}:{})
    if(!res.ok)throw Error('Không thể đọc hoặc xác minh gói')
    return res.json()
}
async function run(mode){
    el('view').hidden=true
    el('state').textContent='Đang kiểm tra…'
    el('key').disabled=el('entries').disabled=true
    document.querySelectorAll('main>section:first-of-type button').forEach(x=>x.disabled=true)
    try{
        if(mode==='demo'){
            const archive={labels:[1,0,0,1,1,0],pairs:[[[1,2,4,6,3,5],[4,2,3,5,6,1]],[[6,1,4,5,2,3],[1,3,2,4,6,5]],[[3,6,4,5,1,2],[1,3,4,2,5,6]]]}
            el('key').value=(await request('/audits',{archive})).id
        }
        if(mode==='history'){
            el('entries').hidden=true
            const h=await request('/history')
            let prev='0'.repeat(64)
            for(const [i,[seq,id,kind,head]] of h.events.entries()){
                requireTrue(i+1===seq&&await sha([seq,prev,id,kind])===head)
                prev=head
            }
            requireTrue(prev===h.head)
            el('entries').replaceChildren(...h.events.map(([seq,id,kind])=>new Option(seq+' · '+kind+' · '+id.slice(0,12),id)))
            el('entries').hidden=!h.events.length
            el('state').textContent='Mốc lịch sử · '+prev+' · Chọn lần ghi rồi bấm Kiểm tra'
            el('key').value=el('entries').value
            return
        }
        const key=el('key').value.trim()
        requireTrue(/^[0-9a-f]{64}$/.test(key))
        const obj=await request('/audits/'+key)
        draw(await replay(obj,key))
        el('state').textContent='Đã xác minh độc lập · '+key
    }catch(e){el('state').textContent='Từ chối · '+e.message}
    finally{
        el('key').disabled=el('entries').disabled=false
        document.querySelectorAll('main>section:first-of-type button').forEach(x=>x.disabled=false)
    }
}
el('entries').onchange=()=>{el('key').value=el('entries').value;el('view').hidden=true}
el('key').oninput=()=>{el('view').hidden=true;el('state').textContent='Chưa kiểm tra'}
for(const mode of ['load','demo','history'])el(mode).onclick=()=>run(mode)
