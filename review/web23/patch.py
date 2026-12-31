from pathlib import Path
def patch(d):
    def sub(file,x,y):
        p=d/file;s=p.read_text();assert s.count(x)==1,x;p.write_text(s.replace(x,y))
    sub('check.js','function solve(p)', 'function solve(p,diagnostic)')
    sub('check.js','const memo=new Map()', 'const values=new Map(),memo=new Map()')
    sub('check.js','worst[a]=Math.min','if(diagnostic)values.set(key,value)\n      worst[a]=Math.min')
    sub('check.js','res.fixed=Array','if(diagnostic)Object.assign(diagnostic,{N,O,Y,n,cost,values})\n    res.fixed=Array')
    sub('api.py',"('check','ui')","('check','ui','cover')")
    sub('index.html','/ 09','/ 23')
    sub('index.html','<script src="/ui.js">','<script src="/cover.js"></script><script src="/ui.js">')
    sub('index.html','<button id="download">','''<div id="rq6" class="plan">
<h2>Ngân sách để theo kịp mọi chính sách</h2>
<p>Ở mỗi kịch bản, lấy số phán quyết tốt nhất mà đối thủ có thể đạt với ngân sách đang chọn. Một chính sách duy nhất cần tối thiểu bao nhiêu để theo kịp?</p>
<p id="match"></p><p id="slack"></p>
<p class="note">Tối đa 8 hàng. Chỉ tính trên trình duyệt, không thuộc các trường được ký trong báo cáo. Kiểm lại chỉ xác nhận giá trị.</p></div>
<button id="download">''')
    sub('ui.js','let input,frontier','let diagnostic,input,frontier')
    sub('ui.js','const curve=solve(p)','const candidate={}; const curve=solve(p,candidate)')
    sub('ui.js','input=p;frontier=curve','diagnostic=candidate;input=p;frontier=curve')
    sub('ui.js',"el('blind').hidden", """el('rq6').hidden=!frontier.fixed
  if(frontier.fixed)for(const loss of [0,1]){
    const [adaptive,fixed]=coverCosts(diagnostic,b,loss)
    el(loss?'slack':'match').textContent=(loss?'Cho phép thiếu một':'Khớp hoặc vượt')+' · Thích nghi '+adaptive+' · Cố định '+fixed
  }
  el('blind').hidden""")
