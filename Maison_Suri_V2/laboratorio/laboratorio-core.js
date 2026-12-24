(function(g){
'use strict';
const cfg={
 cintura:{title:'Carta X̄ · media de cinco prendas',secondary:'Carta R · rango de cinco prendas',unit:'cm',target:66,low:65,high:67,shift:.45,spread:2.5,formula:'X̄ = Σxᵢ / 5; R = máximo − mínimo; límites X̄ = X̿ ± 0,577 R̄; LCSᴿ = 2,114 R̄',action:'Revisar tensión del elástico, plantilla y ajuste de costura; volver a medir cinco prendas.'},
 temperatura:{title:'Carta I · lectura individual',secondary:'Carta MR · rango móvil',unit:'°C',target:150,low:145,high:155,shift:4,spread:2.5,formula:'MRᵢ = |xᵢ − xᵢ₋₁|; límites I = X̄ ± 2,66 MR̄; LCSᴹᴿ = 3,267 MR̄',action:'Verificar el termopar, calibración y estabilidad térmica de la prensa.'},
 defectuosas:{title:'Carta p · proporción defectuosa',unit:'%',target:.025,shift:.08,spread:1,formula:'p = d/n; límites = p̄ ± 3√[p̄(1 − p̄)/n], truncados a [0,1].',action:'Retener el lote si supera la meta, inspeccionar los elásticos y documentar fallas de acabado.'},
 costura:{title:'Carta c · defectos en 50 prendas',unit:'defectos',target:4.5,shift:8,spread:1,formula:'c = número de defectos en 50 prendas; límites = c̄ ± 3√c̄ (LCI ≥ 0); DHU = 2c.',action:'Revisar agujas, tensión del hilo y frecuencia de puntadas; registrar por tipo de defecto.'}
};
function mulberry32(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function normal(r){return Math.sqrt(-2*Math.log(Math.max(r(),1e-15)))*Math.cos(2*Math.PI*r())}
function binomial(r,n,p){let c=0;for(let i=0;i<n;i++)if(r()<p)c++;return c}
function poisson(r,l){const lim=Math.exp(-l);let p=1,k=0;do{p*=r();k++}while(p>lim);return k-1}
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
function simulate(kind,mode,seed,ref){
 if(!cfg[kind]||!['stable','shift','spread','improve'].includes(mode)||!ref)throw Error('Escenario inválido');
 const q=cfg[kind],r=mulberry32(seed),continuous=kind==='cintura'||kind==='temperatura',sig=continuous?ref.secondary.cl/(kind==='cintura'?2.326:1.128):null,points=[],secondary=[],raw=[];
 let sign=0,run=0;
 for(let i=0;i<20;i++){
   let mu=ref.cl,sd=sig;
   const changed=i>=10;
   if(mode==='shift'&&changed||mode==='improve'&&!changed)mu+=q.shift;
   if(mode==='improve'&&changed)mu=q.target;
   if(mode==='spread'&&changed){
     if(continuous)sd*=q.spread;
     else if(kind==='defectuosas')mu=ref.cl*(i%2===0?.15:1.85);
     else mu=ref.cl*(i%2===0?.2:1.8);
   }
   let values,n=null,y,lo=ref.lo,hi=ref.hi;
   if(continuous){
     let count=kind==='cintura'?5:1;values=Array.from({length:count},()=>Number((mu+sd*normal(r)).toFixed(kind==='cintura'?2:1)));y=mean(values);
   }else if(kind==='defectuosas'){n=180+Math.floor(r()*41);values=[binomial(r,n,Math.max(0,Math.min(1,mu)))];y=values[0]/n;let d=3*Math.sqrt(ref.cl*(1-ref.cl)/n);lo=Math.max(0,ref.cl-d);hi=Math.min(1,ref.cl+d)}
   else{n=50;values=[poisson(r,Math.max(0,mu))];y=values[0]}
   let side=Math.sign(y-ref.cl);run=side!==0?(side===sign?run+1:1):0;sign=side;
   const p={point:i+1,label:String(i+1),value:y,lo,hi,cl:ref.cl,out:y<lo||y>hi,run:run===8,values,n};
   points.push(p);raw.push(...values);
   if(kind==='cintura'||kind==='temperatura'&&i>0){
     const v=kind==='cintura'?Math.max(...values)-Math.min(...values):Math.abs(values[0]-points[i-1].values[0]);const b=ref.secondary;
     secondary.push({point:i+1,label:String(i+1),value:v,lo:b.lo,hi:b.hi,cl:b.cl,out:v<b.lo||v>b.hi,run:false});
   }
 }
 function aggregate(rows){if(kind==='defectuosas')return rows.reduce((sum,p)=>sum+p.values[0],0)/rows.reduce((sum,p)=>sum+p.n,0);return mean(rows.map(p=>p.value))}
 const before=aggregate(points.slice(0,10)),after=aggregate(points.slice(10));
 const postOut=points.filter(p=>p.point>10&&p.out),postRuns=points.filter(p=>p.point>10&&p.run),postSecondary=secondary.filter(p=>p.point>10&&p.out),eventList=[...postOut,...postRuns,...postSecondary],first=eventList.length?Math.min(...eventList.map(p=>p.point)):null;
 let quality=null;
 if(continuous){const vals=points.slice(10).flatMap(p=>p.values);quality={total:vals.length,outSpec:vals.filter(v=>v<q.low||v>q.high).length}}
 if(kind==='defectuosas')quality={total:points.slice(10).reduce((x,p)=>x+p.n,0),defect:points.slice(10).reduce((x,p)=>x+p.values[0],0),meets:after<=.05};
 if(kind==='costura')quality={dhu:after*2,meets:after*2<=12};
 return {kind,mode,seed,points,secondary,before,after,postOut:postOut.length,postRuns:postRuns.length,postSecondary:postSecondary.length,signals:new Set(eventList.map(p=>p.point)).size,first,quality,cfg:q,reference:ref,sigma:sig}
}
const api={simulate,cfg};if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.MaisonLabCore=api;
})(typeof window!=='undefined'?window:globalThis);
