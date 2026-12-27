// Independent pairwise comparisons. Do not trust server-side endpoints.
const canonical = x => JSON.stringify(x, (_,v) => v && typeof v==='object' && !Array.isArray(v)
    ? Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])) : v)
async function sha(x){
    const buf=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(canonical(x)))
    return [...new Uint8Array(buf)].map(x=>x.toString(16).padStart(2,'0')).join('')
}
function requireTrue(ok){if(!ok)throw Error('Chứng thư hoặc mã kiểm tra không khớp')}
const range=n=>Array.from({length:n},(_,i)=>i)
const bits=x=>range(12).filter(i=>x>>i&1)
const pop=x=>bits(x).length
async function replay(packet,key){
    requireTrue(canonical(Object.keys(packet).sort())==='["archive","proof"]')
    const {archive:a,proof:p}=packet
    const n=a.labels.length,m=a.pairs.length
    requireTrue(n>0&&n<=12&&m>0&&m<=8&&Array.isArray(a.labels)&&Array.isArray(a.pairs))
    requireTrue(a.labels.every(v=>v===0||v===1)&&a.pairs.every(pair=>Array.isArray(pair)&&pair.length===2&&
        pair.every(r=>Array.isArray(r)&&r.length===n&&r.every(Number.isSafeInteger))))
    requireTrue(canonical(Object.keys(a).sort())==='["labels","pairs"]')
    const truth=a.labels.reduce((x,v,i)=>x+(v<<i),0)
    const all=(1<<n)-1, masks=range(1<<n), groups=range(1<<m)
    const score=masks.map(z=>{
        const pos=bits(z),neg=bits(all^z)
        function count(row){
            let wins=0
            for(const i of pos)for(const j of neg)wins+=row[i]>row[j]?2:Number(row[i]===row[j])
            return wins
        }
        return a.pairs.reduce((v,[l,r],j)=>v+(Number(50*(count(l)-count(r))>pos.length*neg.length)<<j),0)
    })
    const fails=masks.map(f=>score[truth]^score[truth^f])
    const flips=range(m).map(()=>[])
    for(const f of masks){
        let inherited=0
        for(const i of bits(f))inherited|=fails[f^(1<<i)]
        for(const j of bits(fails[f]&~inherited))flips[j].push(f)
        fails[f]|=inherited
    }
    masks.sort((x,y)=>pop(x)-pop(y)||x-y)
    const witness=groups.map(c=>masks.find(r=>!(fails[all^r]&c)))
    const minimum=witness.map(pop)
    const frontier=range(n+1).map(budget=>{
        const coalition=groups.filter(c=>minimum[c]<=budget).reduce((x,y)=>pop(y)>=pop(x)?y:x)
        return {budget,coalition,count:pop(coalition),rows:witness[coalition]}
    })
    const conflicts=[]
    for(const coalition of groups.slice(1)){
        const sub=bits(coalition).map(i=>coalition^(1<<i))
        const first=Math.max(...sub.map(h=>minimum[h])),required=minimum[coalition]
        if(first<required)conflicts.push({coalition,first,last:required-1,required,
            rows:witness[coalition],deletions:sub.map(h=>witness[h])})
    }
    const expected={version:2,archive:await sha(a),minimum,flips,frontier,conflicts}
    requireTrue(canonical(expected)===canonical(p)&&await sha(packet)===key)
    return expected
}
