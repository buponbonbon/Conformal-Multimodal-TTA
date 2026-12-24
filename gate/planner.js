"use strict";
function ranks(v){
  const ids=v.map((_,i)=>i).sort((a,b)=>v[a]-v[b]),out=[];
  for(let i=0,j;i<v.length;i=j){
    j=i+1;while(j<v.length&&v[ids[i]]===v[ids[j]])j++;
    for(let k=i;k<j;k++)out[ids[k]]=i+j+1;
  }
  return out;
}
function audit(input,bp,limit,probe=null){
  const {y,B,A,C}=input,n=y.length;
  if(![B,A,C,y].every(a=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite))||
    n<2||n>30000||!y.every(v=>v===0||v===1)||!y.includes(0)||!y.includes(1)||
    !Number.isInteger(bp)||bp<0||bp>10000||!Number.isInteger(limit)||limit<0||limit>n)throw Error("Kiểm tra dữ liệu, trần và ngân sách.");
  const b=ranks(B),ds=[A,C].map(s=>ranks(s).map((x,i)=>50*(b[i]-x)));
  const ids=y.map((_,i)=>i),all=ids.map(()=>1);
  const rate=k=>Math.floor(k*bp/10000);
  const gain=(c,t,i)=>Math.max(0,(2*y[i]-1)*(c[i]-t));
  function row(c,mask,r){
    function value(t){
      const p=Math.floor((n-t)/2);
      let total=t*p-p*(n-p);
      const g=[];
      for(let i=0;i<n;i++){
        total+=Math.min(0,c[i]-t);
        if(mask[i]){
          const a=gain(c,t,i);
          total+=a;
          if(r&&a)g.push(a);
        }
      }
      if(r){g.sort((a,b)=>b-a);for(let i=0;i<Math.min(r,g.length);i++)total-=g[i];}
      return total;
    }
    let lo=1-n,hi=n-1;
    while(lo<hi){
      const t=Math.floor((lo+hi)/2);
      if(value(t)<value(t+1))lo=t+1;else hi=t;
    }
    const margin=value(lo);
    if(margin!==0&&!probe?.exact)return {price:lo,margin,pass:margin>0};
    // A zero relaxation can be strict on the integer lattice.
    const diff=[],t=lo;
    let base=0,free=0,up=0,down=0;
    for(let i=0;i<n;i++){
      if(!mask[i]){base+=+(c[i]<t);free+=+(c[i]===t);continue}
      base+=y[i];
      if(gain(c,t,i)>0)diff.push([gain(c,t,i),1-2*y[i]]);
      if(c[i]===t){if(y[i])down++;else up++}
    }
    diff.sort((a,b)=>b[0]-a[0]);
    let left,right,step=1;
    if(diff.length<=r){
      for(const [,dir] of diff)base+=dir;
      left=base-Math.min(down,r-diff.length);
      right=base+free+Math.min(up,r-diff.length);
    }else if(!r){left=base;right=base+free}
    else{
      const cut=diff[r-1][0];
      let m=r,pos=0,neg=0;
      for(const [v,dir] of diff){
        if(v>cut){base+=dir;m--}
        if(v===cut){if(dir>0)pos++;else neg++}
      }
      left=base+m-2*Math.min(m,neg);
      right=base-m+2*Math.min(m,pos)+free;
      if(!free)step=2;
    }
    const touch=[Math.floor((n-t)/2),Math.ceil((n-t)/2)].some(k=>k>=left&&k<=right&&(k-left)%step===0);
    return {price:t,margin,left,right,step,minimum:margin+Number(!touch),pass:margin+Number(!touch)>0};
  }
  if(probe)return ds.map(c=>row(c,probe.mask,probe.r));
  const test=(mask,r)=>ds.every(c=>row(c,mask,r).pass);
  const result={n,bp,limit,full:limit===n&&test(all,rate(n)),absolute:null,equal:null,adaptive:null,status:'unresolved'};
  if(!test(all,0)){result.status='excluded';return result;}
  // Iteration jumps past sizes too small even at their lower error cap.
  function shortest(order,max){
    let low=0;
    const mask=new Uint8Array(n);
    for(;;){
      const r=rate(low);
      for(let i=0;i<max;i++)mask[order[i]]=1;
      if(!test(mask,r))return null;
      let a=low,h=max;
      while(a<h){
        const m=(a+h)>>1;
        for(let i=0;i<max;i++)mask[order[i]]=+(i<m);
        if(test(mask,r))h=m;else a=m+1;
      }
      if(rate(a)===r)return a;
      low=a;
    }
  }
  const sorted=s=>ids.slice().sort((i,j)=>s[j]-s[i]||i-j);
  let best=null;
  function consider(order,tag){
    const k=shortest(order,tag==='adaptive'&&best?best.length-1:limit);
    if(tag!=='adaptive')result[tag]=k;
    if(k!==null&&(!best||k<best.length))best=order.slice(0,k);
  }
  consider(sorted(ids.map(i=>Math.max(...ds.map(c=>Math.abs(c[i]))))),'absolute');
  const zero=ids.map(()=>0);
  const centers=ds.map(c=>row(c,zero,0).price);
  function weighted(T,w){
    return sorted(ids.map(i=>w*gain(ds[0],T[0],i)+(100-w)*gain(ds[1],T[1],i)));
  }
  consider(weighted(centers,50),'equal');
  const t=n-2*y.reduce((a,b)=>a+b);
  for(const w of [50,25,75,10,90,0,100,35,65,45,55,30,70]){
    consider(weighted([t,t],w),'adaptive');
  }
  if(best){
    const mask=new Uint8Array(n);
    for(const i of best)mask[i]=1;
    result.adaptive=best.length;
    result.cases=best.map(i=>i+1);
    result.r=rate(best.length);
    result.witness=ds.map(c=>row(c,mask,result.r));
    if(result.witness.some(x=>!x.pass))throw Error('Kiểm tra nội bộ thất bại');
    result.status='feasible';
  }
  return result;
}
if(typeof module!=='undefined')module.exports=audit;
