from recovery import search,contrasts,np,json,Path,csv
from playwright.sync_api import sync_playwright
folder=Path('budgetlab')
rng=np.random.default_rng(23901)
y=rng.integers(2,size=1024)
S=np.rint(10*(rng.normal(size=(20,1024))+rng.uniform(.1,1.3,(20,1))*y))
d=contrasts(S,[(i,i+1) for i in range(0,20,2)])
def packet(S,y,m,obj):return dict(scores=S.tolist(),y=y.tolist(),m=m,packet=obj)
demo=json.dumps(packet(S,y,10,search(d,y,716,'recovery')),default=int,separators=(',',':'))
file=folder/'audit.html'
file.write_text((folder/'view.template').read_text().replace('CHECKER',(folder/'check.js').read_text()).replace('EXAMPLE',demo))
with sync_playwright() as driver:
    browser=driver.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport=dict(width=390,height=844))
    page.on('pageerror',lambda e:print(e))
    page.goto(file.resolve().as_uri())
    assert page.locator('#grid span').count()==10
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    print('demo ok',page.locator('h2').inner_text(),flush=True)
    for run in [236,237]:
        root=Path('results/E'+str(run))
        for k,m,method,*_ in list(csv.reader((root/'run.csv').open()))[1:]:
            if method!='recovery':continue
            data=np.load('/tmp/trajectories194/'+k+'.npz')
            sl=slice(1024) if run==236 else slice(-1024,None)
            obj=json.loads((root/f'{k}_{m}_recovery.json').read_text())
            pkg=packet(data['S'][-1,:,sl],data['z'][sl],int(m),obj)
            assert page.evaluate('x=>verify(x).lo',pkg)==obj['lo']
            assert page.evaluate('''x=>{x.packet.proof[0][1].fill(0);try{verify(x);return false}catch{return true}}''',pkg)
            print(run,k,m,'verified and tamper rejected',flush=True)
    browser.close()
