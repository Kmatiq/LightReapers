// lines.json -> jobs.json: every line with everyone who can say it
const fs=require('fs'),L=JSON.parse(fs.readFileSync(__dirname+'/lines.json')),out=new Map();
const h=t=>{let h=5381;for(const b of new TextEncoder().encode(t))h=(Math.imul(h,33)^b)>>>0;return h.toString(16).padStart(8,'0');};
const add=(file,who,text)=>{text=text.replace(/\s+/g,' ').trim();if(who==='ekot')who='echo';if(!text||/^(Tomas|Kade|Ana|Mira|Daniel|Ruth|Elsa|Ivo) \w+$/.test(text)||/SERVED AT\s+OF|^\W*should've been/.test(text))return;const k=h('en|'+who+'|'+text),o=out.get(k);if(o&&(o.who!==who||o.text!==text))throw k;if(!o)out.set(k,{key:k,who,text,files:[file]});else if(!o.files.includes(file))o.files.push(file);};
const SQ={osei:['novak','kade'],sato:['mendez','mira'],hale:['okafor','ruth'],volkova:['lund','ivo'],rask:['juno']};
const any=['osei','sato','hale','volkova','rask'];
const E=(who,t)=>{add('exp',who,t);for(const w of SQ[who]||[])add('exp',w,t);if(who==='mimer')add('exp','okoro',t);};
for(const x of L){ if(x.who==='narrator'||x.who==='okand'&&0)continue;
  if(x.file==='exp'){E(x.who,x.text);continue;}
  if(/It's opening\. All of it, by itself/.test(x.text)||/The Martian gate just blew wide open, and/.test(x.text)&&/Smith, it's Lind/.test(x.text))continue;
  add('game',x.who,x.text);
  if(x.who==='mimer')add('game','okoro',x.text);
  if(x.who==='rask')add('game','juno',x.text);
  if(x.who==='lind'&&!/Aino|Erik|Lind\b|Maria|Ares/.test(x.text))add('game','okoro',x.text);
  if(x.who==='sato')add('game','mimer',x.text); if(x.who==='hale')add('game','lind',x.text);}
const D=JSON.parse(fs.readFileSync(__dirname+'/dyn.json'));
// lines by "whoever is second in the squad"
for(const x of D)if(x.file==='exp'&&JSON.stringify(x.who).includes('second()')){const t=eval('('+x.src+')');for(const w of any)E(w,t);}
const src=fs.readFileSync(process.argv[2]+'/concept/galaxy-defence-koncept.html','utf8');
const G=(w,t)=>{add('game',w,t);if(w==='mimer')add('game','okoro',t);if(w==='lind')add('game','okoro',t);};
for(const m of src.slice(src.indexOf('const RULINGS')).split('\n').slice(0,14).join('\n').matchAll(/sub:(?:'([^']*)'|"([^"]*)")/g)){const s=m[1]||m[2];G('mimer',`The Court just issued a ruling. They're changing one rule until the round ends. This one: ${s[0].toLowerCase()+s.slice(1)}.`);}
const PL=['Mercury','Venus','the Moon','The Moon','Moon','Mars','Ceres','Jupiter','Saturn','Uranus','Neptune'];
for(const N of PL){G('mimer',`We lost ${N}. Everything we built there is gone.`);G('okoro',`They've pulled back from ${N}. Our bases there are gone, but the sky is ours again. Rebuild what you can.`);}
const tail=" And they're not looking any more, they're draining. Shoot them off the stations.";G('mimer','The lanterns are back.'+tail);for(let i=1;i<=16;i++)G('mimer',`The lanterns counted ${i} of our stations last time. Now they know the way.`+tail);
for(let k=0;k<12;k++)add('game','vael',`«I WAS STOPPED AFTER ${k===1?'ONE ENTRY':k+' ENTRIES'}. I WILL READ YOU THE REST TONIGHT.»`);
for(const [r,o] of [[1,'outer'],[2,'middle']])G('mimer',`End of act ${r}. The Court's moving past the ${o} worlds and are striking deeper next round.`);
const outer=['Neptune','Uranus','Saturn'],mid=['Jupiter','Ceres'];
for(const W of [outer,mid,['Uranus','Neptune','Saturn'],['Saturn','Uranus','Neptune'],['Ceres','Jupiter']]){for(let m=0;m<1<<W.length;m++){const held=W.filter((_,i)=>m>>i&1),lost=W.filter((_,i)=>!(m>>i&1));G('mimer',held.length?`We're still holding ${held.join(' and ')}. ${lost.length?'We lost '+lost.join(' and ')+'.':'Didn\'t lose a single world.'} What we kept stays ours, though they'll be back for it.`:`We lost every world out there: ${lost.join(', ')}.`);}}
const crew=['Malik','Kira','Lena','Nadia','Tomas','Ana','Daniel','Elsa'],crew2=['Kade','Mira','Ruth','Ivo'];
for(const n of crew)G('lind',`${n} didn't make it back from Mars. Their name's on the wall now. Make it count, Smith.`);
for(const n of crew2){add('game','okoro',`We left ${n} on Triton. Nobody in the mess will sit in that chair. No more empty ones, Smith.`);add('game','okoro',`${n} is still under Tharsis. I've started the letter home four times. Give me something to put in it, Smith.`);}
for(const n of [...crew,...crew2])for(const w of ['rask','juno'])if((w==='juno')===crew2.includes(n)||w==='juno')for(const t of [`${n} should've been here.`,`${n} is down! Pick 'em up!`,`We lost ${n}.`])add('exp',w,t);
add('exp','rask','Boots down. Saarinen\'s camp is down here somewhere.');
for(const d of ['east','west','north','south','north-east','north-west','south-east','south-west']){E('rask',`The crossing. Sealed gate to the ${d}, and everybody who lives behind it.`);E('rask',`Look at that. The whole cave's one big lens. And that ice wall to the ${d} looks thin.`);}
const ex=fs.readFileSync(process.argv[2]+'/concept/prototyp-expedition.html','utf8');
for(const m of ex.matchAll(/line:'((?:[^'\\]|\\.)*)'/g))E('rask',m[1].replace(/\\'/g,"'"));
for(const m of ex.match(/const PICKLINE = (\{.*?\});/)[1].matchAll(/:'((?:[^'\\]|\\.)*)'/g))E('rask',m[1].replace(/\\'/g,"'"));
for(const t of ['Come on, old girl. Wake up.'])E('sato',t);E('rask',"Whoever built this had more arms than me.");
for(const t of ["They're pulling at me! Come back!","Captain? I'd rather not do this alone.","It's stopped turning, Captain.","It's singing again. That's the wrong direction."]){E('saarinen',t);E('mimer',t);}
for(const t of ['Not done yet!',"It's stopped. I need to get back there!","It's stopped. Back to it."]){E('sato',t);E('rask',t);}
const J=[...out.values()];fs.writeFileSync(__dirname+'/jobs.json',JSON.stringify(J,0,1));
const c={};for(const j of J)c[j.who]=(c[j.who]||0)+1;console.log(J.length,J.reduce((s,j)=>s+j.text.length,0),JSON.stringify(c));
