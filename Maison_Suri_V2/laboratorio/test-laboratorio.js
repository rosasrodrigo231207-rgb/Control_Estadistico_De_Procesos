'use strict';
const assert=require('node:assert/strict');
const {simulate}=require('./laboratorio-core.js');
const d=require('../datos/original.json');
function ref(a){return {lo:a[0],cl:a[1],hi:a[2],secondary:{lo:a[3],cl:a[4],hi:a[5]}}}
const refs={cintura:ref(d.V1.dep),temperatura:ref(d.V2.dep),defectuosas:{cl:d.V3.pbar},costura:ref(d.V4.lim)};
const expected={cintura:[0,9,10,0],temperatura:[0,9,3,1],defectuosas:[0,9,5,1],costura:[0,5,0,1]};
for(const k of Object.keys(refs)){
 const modes=['stable','shift','spread','improve'];
 const results=modes.map(m=>{
  const x=simulate(k,m,231,refs[k]);
  assert.equal(x.points.length,20);
  assert.deepEqual(x,simulate(k,m,231,refs[k]));
  assert.ok(x.points.every(p=>Number.isFinite(p.value)&&Number.isFinite(p.lo)&&Number.isFinite(p.hi)));
  if(k==='defectuosas')assert.ok(x.points.every(p=>p.values[0]>=0&&p.values[0]<=p.n));
  return x.signals;
 });
 assert.deepEqual(results,expected[k]);
 console.log(k,results);
}
console.log('16 escenarios verificados');
