from pathlib import Path
P=Path
code=P('gate/planner.js').read_text()+P('transfer/frontier.js').read_text()+P('transfer/joint.js').read_text()
P('transfer/Frontier.html').write_text('''<!doctype html><meta charset=utf-8><title>AUROC budget audit</title>
<style>body{margin:6vh auto;width:min(94%,820px);font:17px/1.5 system-ui;color:#103540;background:#eff6f6}button,input,pre{padding:14px;border:0;border-radius:8px}button{color:white;background:#105454}pre{background:white;overflow:auto}small{color:#346}</style>
<small>PAIRED AUROC / FIXED MARGIN 0.01</small><h1>Which budgets can be ruled out?</h1>
Upload a local JSON object with arrays y (binary historical labels), B (candidate scores), A and C (controls). Use 2–3,000 rows. Results condition on the supplied answers. Files stay in this tab.
<p><input type=file id=file><button id=go>Check ten policies</button></p>
<pre id=output>Ready</pre><button id=save disabled>Export plans and bounds</button>
<p>The lower bound is the first size left open by the separate contrasts. A bound above capacity excludes every size. Unknown means the joint decision remains open. Cases use one-based indices. No clinical recommendation.</p>
<script>'''+code+'''
let report
function render(x){
 const F=frontier(x)
 const rows=[.75,1].flatMap(v=>[0,50,100,200,500].map(bp=>refine(x,F,decide(x,F,bp,Math.floor(v*x.y.length)))))
 report={firstExcludedCaps:F,rows}
 output.textContent=['Rate(bp)  Capacity  Lower  Plan   Status',...rows.map(r=>[r.bp,r.limit,r.lower,r.plan??'—',r.status].map(v=>String(v).padEnd(10)).join(''))].join('\\n')
 save.disabled=false
 return rows
}
go.onclick=async()=>{save.disabled=true;try{render(JSON.parse(await file.files[0].text()))}catch(e){output.textContent=e.message}}
save.onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(report)]));a.download='audit.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
</script>''')
