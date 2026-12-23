// Starts each expedition from the main game, ends it, and checks what the main game does with the result
const { test } = require('./lib');
const CASES = [
  { name:'1 The Landing', btn:'tExp', pick:['osei', 'sato'], n:1, end:G => { G.saarMet = 2; G.decoded = true; G.squad[1].dead = true; G.squad[1].diedIn = 'the gallery'; } },
  { name:'2 The Vault', btn:'tExp2', pick:['berg', 'sato'], n:2, end:G => { G.sigil = true; G.stays = true; G.decoded = true; } },
  { name:'3 Triton', btn:'tExp3', pick:['kade', 'mira'], n:3, end:G => { G.core = true; G.bossDead = true; G.seal = true; G.copied = true; } },
  { name:'4 The Singing Seal, she stayed', stays:true, pick:['kade', 'mira'], n:4, end:G => { G.closed = true; }, list:/Aino Saarinen turned the key/ },
  { name:'4 The Singing Seal, she came home', stays:false, pick:['kade', 'mira'], n:4, end:G => { G.closed = true; }, list:/shut for good/ },
];
test('handover', async t => { await Promise.all(CASES.map(async C => { const p = await t.open('test.html'), say = [];
  const flush = () => p.evaluate(() => { const g = __g(), o = []; while (g.dlg || g.dlgQ.length) { if (g.dlg) o.push(g.dlg.who + ': ' + g.dlg.text); g.nextDialog(); } return o; });
  if (C.btn) await p.evaluate(b => document.getElementById(b).click(), C.btn);
  else { await p.evaluate(s => { __meta.d.ch1end = { stays:s }; __ch3(); const g = __g(); g.noSave = true; g.dug = !s; g.skipAll(); g.round = 4; g.phase = 'clear'; for (const e of g.enemies) e.dead = true; g.enemies.length = 0; g.roundComplete(); }, C.stays); await flush(); await p.waitForTimeout(300); await p.evaluate(() => document.getElementById('startRound').click()); }
  await p.waitForTimeout(700); await p.evaluate(ids => { for (const id of ids) document.querySelector(`#sqGrid .sq[data-id="${id}"]`).click(); document.getElementById('sqGo').click(); }, C.pick); await p.waitForTimeout(4500);
  const fr = p.frames().find(f => f.url().includes('prototyp')); if (!t.check(!!fr, `${C.name}: no expedition opened`)) return; await fr.waitForFunction(() => window.__P && __P.G, null, { timeout:30000 });
  const st = await fr.evaluate(() => ({ m:__P.LAY.mission, squad:__P.G.squad.length, stays:!!__P.G.stays4 })); t.check(st.m === C.n && st.squad === 3, `${C.name}: wrong mission or squad ${JSON.stringify(st)}`); if (C.n === 4) t.check(st.stays === C.stays, `${C.name}: wrong story variant`);
  await fr.evaluate(src => { const G = __P.G; __P.skip(); new Function('G', `(${src})(G)`)(G); G.squad[2].injured = true; G.earth.v = 0.7; G.over = false; G.endKind = 'done'; end(true); }, C.end.toString()); await p.waitForTimeout(900); await fr.click('#again'); await p.waitForTimeout(800);
  const r = await p.evaluate(() => ({ frame:!!document.querySelector('iframe'), open:!document.getElementById('expEnd').hidden, title:document.getElementById('eeTitle').textContent, list:[...document.querySelectorAll('#eeList li')].map(l => l.textContent).join(' | ') }));
  t.check(!r.frame && r.open && r.list, `${C.name}: no results screen`); t.check(/70 ?%/.test(r.list), `${C.name}: Earth's health was not handed back (${r.list})`); if (C.list) t.check(C.list.test(r.list), `${C.name}: missing result line`);
  await t.shot(p, 'handover_' + C.name.replace(/\W+/g, '_')); await p.evaluate(() => document.getElementById('eeGo').click()); await p.waitForTimeout(300); say.push(...await flush()); await p.waitForTimeout(400);
  if (C.n === 4) t.check(say.some(l => /AN ENTRY IN THE DOCKET/.test(l)), `${C.name}: the end of act 1 was not spoken`);
  t.check(await p.evaluate(() => __g().phase === 'build' && !document.getElementById('build').hidden), `${C.name}: the build phase did not come back`);
  t.log(`${C.name}: ${r.title}. ${r.list}`); })); });
