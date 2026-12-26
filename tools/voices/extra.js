const f=require('fs'),h=t=>{let h=5381;for(const c of new TextEncoder().encode(t))h=(Math.imul(h,33)^c)>>>0;return h.toString(16).padStart(8,'0');};const o=[];
const add=(who,t)=>o.push({key:h('en|'+who+'|'+t),who,text:t,files:['x']});
for(const j of JSON.parse(f.readFileSync(__dirname+'/jobs.json')))if(/the Sunsmith/.test(j.text))for(const n of ['Warden','Engineer','Scythe','Carrier','Ghost'])add(j.who,j.text.replace('the Sunsmith','the '+n));
for(const a of process.argv.slice(2)){const [w,...t]=a.split('|');add(w,t.join('|'));}
f.writeFileSync(__dirname+'/extra.json',JSON.stringify(o));console.log(o.length);
const have=new Set(JSON.parse(f.readFileSync(__dirname+'/jobs.json')).map(j=>j.key));
for(const w of ['osei','kade','novak','sato','mira','mendez','hale','ruth','okafor','volkova','ivo','lund'])for(const t of ["One of Saarinen's crew. Helmet lamp's still burning.","Another one of Saarinen's people. Made it this far on their own."])add(w,t);
const O=o.filter(j=>!have.has(j.key));f.writeFileSync(__dirname+'/extra.json',JSON.stringify(O));console.log(O.length,'with squad');
