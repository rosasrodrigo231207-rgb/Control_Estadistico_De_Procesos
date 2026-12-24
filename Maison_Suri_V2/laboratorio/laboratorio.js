(()=>{'use strict';
const $=id=>document.getElementById(id), root=$('ms-lab');if(!root)return;
const {simulate,cfg}=window.MaisonLabCore;const refs=window.maisonLabRefs;
let mode='stable',last;
const fmt=(n,d=2)=>n==null?'—':Number(n).toLocaleString('es-PE',{maximumFractionDigits:d});
const value=(n,k)=>k==='defectuosas'?fmt(n*100,2)+' %':fmt(n,k==='temperatura'?1:2);
const desc={stable:'Sin cambio de parámetros',shift:'Incremento del nivel del proceso',spread:'Dispersión incrementada',improve:'Acción correctiva a partir del punto 11'};
function el(tag,txt){const e=document.createElement(tag);e.textContent=txt;return e}
function scenarioParams(j){
 const {kind,mode,reference:r,sigma:s,cfg:q}=j,baseline=kind==='defectuosas'?fmt(r.cl*100,2)+' %':fmt(r.cl,3)+' '+q.unit;
 let param='Referencia original: '+baseline+'. ';
 if(mode==='stable')param+='Se simulan las 20 observaciones con el nivel de referencia'+(s?' y σ = '+fmt(s,3):'')+'.';
 if(mode==='shift')param+='Desde el punto 11, el parámetro pasa a '+value(r.cl+q.shift,kind)+(kind==='defectuosas'?'':' '+q.unit)+'.';
 if(mode==='spread')param+=s?'Desde el punto 11, la desviación estándar se multiplica por 2,5; la media teórica no cambia.':'Desde el punto 11 se alternan tasas altas y bajas conservando el nivel esperado promedio; esto genera dispersión adicional respecto del modelo de control.';
 if(mode==='improve')param+='Antes del punto 11 se usa un nivel deteriorado ('+value(r.cl+q.shift,kind)+'), después se centra el parámetro en '+value(q.target,kind)+(kind==='defectuosas'?'':' '+q.unit)+'.';
 return param;
}
function plot(id,pts,kind,secondary=false){
 const el=$(id);if(!pts.length||!el.clientWidth)return;
 const w=el.clientWidth,h=el.clientHeight||285,d=devicePixelRatio||1;el.width=w*d;el.height=h*d;const c=el.getContext('2d');c.scale(d,d);
 const dark=matchMedia('(prefers-color-scheme:dark)').matches,ink=dark?'#ecd9e4':'#6f4f60',grid=dark?'#61465b':'#eadce2',main=dark?'#f0a9ca':'#974569',gold=dark?'#f2ca99':'#a17a43',red=dark?'#ff9e97':'#b22d37',warn=dark?'#ffcb8a':'#a36c16';
 const l=57,r=18,t=22,b=39,X=n=>l+(w-l-r)*(n-1)/19;
 const nums=pts.flatMap(p=>[p.value,p.lo,p.hi,p.cl]).filter(Number.isFinite),min=Math.min(...nums),max=Math.max(...nums),pad=(max-min)*.12||1,lo=min-pad,hi=max+pad,Y=v=>t+(h-t-b)*(hi-v)/(hi-lo);
 c.fillStyle=dark?'#774e6d33':'#eed6e650';c.fillRect(X(10.5),t,w-r-X(10.5),h-t-b);
 c.font='11px system-ui';c.textAlign='right';for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;c.fillStyle=ink;c.fillText(kind==='defectuosas'?fmt(v*100,1)+'%':fmt(v,2),l-7,Y(v)+4);c.strokeStyle=grid;c.lineWidth=1;c.beginPath();c.moveTo(l,Y(v));c.lineTo(w-r,Y(v));c.stroke()}
 ['lo','cl','hi','value'].forEach(key=>{c.strokeStyle=key==='value'?main:key==='cl'?ink:gold;c.lineWidth=key==='value'?2.3:1.3;c.setLineDash(key==='lo'||key==='hi'?[5,4]:[]);c.beginPath();pts.forEach((p,i)=>{i?c.lineTo(X(p.point),Y(p[key])):c.moveTo(X(p.point),Y(p[key]))});c.stroke()});c.setLineDash([]);c.strokeStyle=ink;c.lineWidth=1;c.beginPath();c.moveTo(X(10.5),t);c.lineTo(X(10.5),h-b);c.stroke();
 c.textAlign='center';c.fillStyle=ink;c.fillText('Antes',X(5.5),14);c.fillText('Después',X(15.5),14);
 pts.forEach(p=>{const x=X(p.point),y=Y(p.value);c.fillStyle=p.out?red:p.run?warn:main;if(p.out)c.fillRect(x-4,y-4,8,8);else if(p.run){c.beginPath();c.moveTo(x,y-5);c.lineTo(x+5,y);c.lineTo(x,y+5);c.lineTo(x-5,y);c.closePath();c.fill()}else{c.beginPath();c.arc(x,y,3.6,0,Math.PI*2);c.fill()}});
 c.fillStyle=ink;[1,5,10,11,15,20].forEach((n,i)=>{if(w<450&&n===11)return;c.fillText(String(n),X(n),h-b+15)});c.fillText('Observación / subgrupo',w/2,h-5);
}
function show(){
 if(!last||root.hidden)return;const j=last,k=j.kind,q=j.cfg,sec=j.secondary.length>0;
 $('lab-chart-name').textContent=q.title;$('lab-secondary-panel').hidden=!sec;$('lab-secondary-title').textContent=q.secondary||'Variabilidad';
 plot('lab-plot',j.points,k);if(sec)plot('lab-secondary-plot',j.secondary,k,true)
}
function render(){
 const j=last,k=j.kind,q=j.cfg,unit=k==='defectuosas'?'':' '+q.unit;
 $('lab-parameters').textContent=scenarioParams(j);
 const kpis=$('lab-kpis');kpis.replaceChildren();[['Promedio antes',value(j.before,k)+unit],['Promedio después',value(j.after,k)+unit],['Puntos con señal tras el cambio',String(j.signals)]].forEach(([label,v])=>{let box=el('div','');box.className='ms-panel';let s=el('span',label);s.className='ms-muted';box.append(s,el('strong',v));kpis.append(box)});
 let report=j.signals?'Se observaron señales en '+j.signals+' punto(s) posteriores al cambio. La primera se confirmó en el punto '+j.first+'.':'No se detectaron señales posteriores al punto 10 con las reglas aplicadas. Esto no demuestra que no exista un cambio.';
 report+=' Fuera de límites (carta principal): '+j.postOut+'; rachas de 8 confirmadas: '+j.postRuns+(j.secondary.length?'; fuera de límites de rango: '+j.postSecondary:'')+'.';
 $('lab-interpret').textContent=report;
 const quality=j.quality;let qt;
 if(k==='cintura'||k==='temperatura')qt=quality.outSpec+' de '+quality.total+' mediciones individuales posteriores quedaron fuera de la especificación '+q.low+'–'+q.high+' '+q.unit+'.';
 else if(k==='defectuosas')qt=quality.defect+' de '+quality.total+' prendas posteriores fueron defectuosas ('+value(j.after,k)+'). '+(quality.meets?'Cumple':'Supera')+' la meta de 5%.';
 else qt='DHU posterior: '+fmt(quality.dhu,2)+'. '+(quality.meets?'Cumple':'Supera')+' la meta de 12 defectos por 100 prendas.';
 $('lab-quality').textContent=qt;$('lab-formula').textContent=q.formula;
 const modeText={stable:'No cambié los parámetros, por lo que buscamos observar fluctuaciones naturales. Si aparece una señal puede ser una falsa alarma y requiere investigación.',shift:'A partir del punto once aumenté el nivel del proceso, manteniendo fijos los límites de control. Esto ayuda a mostrar si el gráfico detecta un desplazamiento.',spread:'A partir del punto once aumenté la dispersión sin cambiar el nivel promedio esperado. La variabilidad puede afectar la calidad aunque el promedio parezca correcto.',improve:'Simulé primero un proceso deteriorado y después una acción correctiva. Comparo las dos mitades; el efecto es una proyección, no evidencia de una mejora real.'};
 $('lab-speech').textContent='«'+modeText[j.mode]+' El promedio pasó de '+value(j.before,k)+unit+' a '+value(j.after,k)+unit+'. '+(j.signals?'El gráfico registró señales después del cambio; debemos investigarlas.':'Con esta muestra no se registraron señales posteriores; no se puede asegurar que el proceso esté bajo control.')+' '+qt+'»';
 $('lab-action').textContent=j.mode==='stable'?'Mantener el monitoreo; investigar cualquier señal sin ajustar por cada fluctuación aleatoria.':q.action;
 const body=$('lab-table');body.replaceChildren();j.points.forEach(p=>{let tr=el('tr',''),state=p.out?'Fuera de límites':p.run?'Racha confirmada':'Sin señal';[p.point,p.values.join(' / ')+(k==='defectuosas'?' de '+p.n:''),value(p.value,k),value(p.lo,k),value(p.hi,k),state].forEach(v=>tr.append(el('td',String(v))));body.append(tr)});
 show()
}
function run(){let seed=parseInt($('lab-seed').value,10);if(!Number.isInteger(seed)||seed<1||seed>999999)seed=231;$('lab-seed').value=seed;let kind=$('lab-kind').value;last=simulate(kind,mode,seed,refs[kind]);render()}
root.querySelectorAll('[data-lab-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.labMode;root.querySelectorAll('[data-lab-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));run()});
$('lab-run').onclick=run;$('lab-new').onclick=()=>{$('lab-seed').value=(parseInt($('lab-seed').value)||0)%999999+1;run()};$('lab-reset').onclick=()=>{mode='stable';$('lab-seed').value=231;$('lab-kind').value='cintura';root.querySelectorAll('[data-lab-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.labMode===mode)));run()};$('lab-kind').onchange=run;
$('lab-export').onclick=()=>{if(!last)return;const lines=['variable;escenario;semilla;punto;valores;n;estadistico;LCI;LC;LCS;fuera_limites;racha_confirmada;rango_o_MR;rango_LCI;rango_LCS;rango_fuera_limites',...last.points.map(p=>{const s=last.secondary.find(x=>x.point===p.point);return [last.kind,last.mode,last.seed,p.point,p.values.join('|'),p.n??'',p.value,p.lo,p.cl,p.hi,p.out,p.run,s?.value??'',s?.lo??'',s?.hi??'',s?.out??''].join(';')})];const blob=new Blob(['\ufeff'+lines.join('\n')],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob);let a=document.createElement('a');a.href=url;a.download='maison-suri-prueba-'+last.kind+'-'+last.mode+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
$('lab-start-guide').onclick=()=>{window.maisonNavigate('lab');$('lab-kind').value='cintura';mode='shift';root.querySelectorAll('[data-lab-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.labMode===mode)));run()};
window.maisonLabDraw=()=>{if(!last)run();else show()};new ResizeObserver(()=>show()).observe(root);run();
})();
