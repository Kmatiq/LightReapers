// A walk through the game in fixed pictures, for judging how it looks. Not a test: nothing here can fail on its own.
//   node tests/tour.js                   every stop, 1600 x 900, into tests/out/tour
//   node tests/tour.js r9 boss           only these stops
//   DIR=before node tests/tour.js        into tests/out/before, to compare with a later run
//   SIZE=844x390 node tests/tour.js r9   another window size (touch=1 in TOUCH for thumb controls)
const { test } = require('./lib'), path = require('path'), fs = require('fs');
const want = process.argv.slice(2), DIR = path.join(__dirname, 'out', process.env.DIR || 'tour'), [W, H] = (process.env.SIZE || '1600x900').split('x').map(Number);
fs.mkdirSync(DIR, { recursive:true });
// the game flies itself (the same autopilot as on the title screen) and picks the first card, so every stop shows a real fight
const FLY = ({ sec, keep }) => { const g = __g(); g.botPlay = true; let n = Math.round(sec * 60); for (; n > 0; n--) { while (g.dlg) g.nextDialog(); if (g.boostChoices && g.overlay) { document.querySelector('#cards .card')?.click(); }
  if (keep !== false) { g.hero.hp = g.hero.max; g.es.hp = Math.max(g.es.hp, g.es.max * 0.6); } if (g.phase !== 'play' && g.phase !== 'clear' && g.phase !== 'intro') break; g.update(1 / 60); } while (g.dlg) g.nextDialog(); return g.phase; };
const STOPS = {
  title:async p => { await p.waitForTimeout(1200); },
  intro1:async p => { await p.click('#introBtn'); await p.waitForTimeout(3500); },
  intro2:async p => { await p.click('#introBtn'); await p.waitForTimeout(16000); },
  film2:async p => { await film(p, 2, 5); }, film3:async p => { await film(p, 3, 4); },
  hangar:async p => { await p.evaluate(() => document.getElementById('startBtn').click()); await p.waitForTimeout(700); }, forge:async p => { await p.evaluate(() => document.getElementById('forgeBtn').click()); await p.waitForTimeout(700); }, pick:async p => { await p.click('#pickBtn'); await p.waitForTimeout(700); },
  scene:async p => { await p.evaluate(() => __play(2, 7)); await p.click('#startRound'); await p.waitForTimeout(7000); },
  r1:async p => { await go(p, 1, 1); await p.evaluate(FLY, { sec:14 }); },
  r3:async p => { await go(p, 1, 3); await p.evaluate(FLY, { sec:40 }); },
  r6:async p => { await go(p, 1, 6); await p.evaluate(FLY, { sec:58 }); await p.waitForTimeout(400); },
  r9:async p => { await go(p, 1, 9, true); await p.evaluate(FLY, { sec:55 }); },
  boss:async p => { await go(p, 1, 12, true); await p.evaluate(FLY, { sec:50 }); await p.evaluate(() => { const g = __g(); if (g.boss) { g.hero.x = g.boss.x - 120; g.hero.z = g.boss.z + 60; g.camX = g.hero.x; g.camZ = g.hero.z; } }); await p.evaluate(FLY, { sec:2 }); },
  build:async p => { await p.evaluate(() => __play(1, 6)); await arm(p); await p.waitForTimeout(1200); },
  cards:async p => { await go(p, 1, 5); await p.evaluate(FLY, { sec:12 }); await p.evaluate(() => { const g = __g(); g.levelUps = 1; g.update(1 / 60); }); await p.waitForTimeout(900); },
  dialog:async p => { await p.evaluate(() => __play(1, 5)); await p.click('#startRound'); await p.waitForTimeout(5200); },
  c2r5:async p => { await go(p, 2, 5, true); await p.evaluate(FLY, { sec:50 }); },
  c2r8:async p => { await go(p, 2, 8, true); await p.evaluate(FLY, { sec:70 }); },
  c2r11:async p => { await go(p, 2, 11, true); await p.evaluate(FLY, { sec:40 }); },
  c3r4:async p => { await go(p, 3, 4, true); await p.evaluate(FLY, { sec:45 }); },
  c3r8:async p => { await go(p, 3, 8, true); await p.evaluate(FLY, { sec:40 }); },
  x1land:async p => { await exp(p, 1, 2.2); }, x2land:async p => { await exp(p, 2, 2.2); }, x3land:async p => { await exp(p, 3, 2.2); }, x4land:async p => { await exp(p, 4, 2.2); },
  x1:async p => { await fight(p, 1); }, x2:async p => { await fight(p, 2); }, x3:async p => { await fight(p, 3); }, x4:async p => { await fight(p, 4); } };
// one picture of a chapter's opening film
async function film(p, ch, n){ await p.evaluate(c => document.querySelector(`[data-film="${c}"]`).click(), ch); for (let i = 0; i < 30 && await p.evaluate(n => document.querySelectorAll('#inDots i.on').length < n, n); i++) { await p.keyboard.press('ArrowRight'); await p.waitForTimeout(250); } await p.waitForTimeout(3200); }
async function arm(p){ await p.evaluate(() => { const g = __g(); g.res = { metal:9999, energy:9999, xeno:999 }; for (const s of g.slots) { if (!s.id || g.slotFilled && g.slotFilled(s)) continue; const T = ['laser', 'flak', 'missile', 'tesla', 'shieldgen', 'railc']; try { if (s.kind === 'orbit' && s.anchor === 'earth' && !s.plat && !g.slotLocked(s)) g.addTurret(T[g.turrets.length % 6], s.id); if (s.kind === 'outpost' && !g.slotLocked(s) && ['moonO', 'mercO', 'venusO'].includes(s.id)) g.addOutpost(s.id); } catch (_) {} } if (!g.station) { g.station = g.mkStation(); for (let i = 0; i < 4; i++) g.spawnFighter(); } g.recalcShield && g.recalcShield(); }); }
async function go(p, ch, r, full){ await p.evaluate(([c, n]) => __play(c, n), [ch, r]); if (full) await arm(p); await p.click('#startRound'); }
async function exp(p, n, wait){ await p.evaluate(k => __exp(k, true), n); await p.waitForTimeout(300); await p.evaluate(() => { [...document.querySelectorAll('#sqGrid .sq[data-id]')].slice(0, 2).forEach(b => b.click()); document.getElementById('sqGo').click(); }); let f = null; for (let i = 0; i < 60 && !f; i++) { await p.waitForTimeout(250); f = p.frames().find(x => x.url().includes('prototyp')); } await f.waitForFunction(() => window.__P && __P.G, null, { timeout:30000 }); await p.waitForTimeout(wait * 1000); return f; }
// stand in the first room with enemies, let them come, and take the picture in the middle of it
async function fight(p, n){ const f = await exp(p, n, 1.5); await f.evaluate(() => { const P = __P, G = P.G; P.skip(); G.dlgQ = []; const L = G.squad[0], es = G.enemies.filter(e => !e.dead && e.type !== 'guardian' && e.type !== 'anchor'); es.sort((a, b) => Math.hypot(a.x - L.x, a.y - L.y) - Math.hypot(b.x - L.x, b.y - L.y)); const c = es[Math.min(4, es.length - 1)], R = P.LAY.ROOMS.find(r => Math.abs(r.x - c.x) < r.w / 2 + 20 && Math.abs(r.y - c.y) < r.h / 2 + 20) || P.LAY.ROOMS[2]; G.squad.forEach((m, i) => { m.x = R.x + (i - 1) * 34; m.y = R.y + (i % 2) * 26; m.hp = m.max = 9999; }); G.camX = R.x; G.camY = R.y; for (const e of G.enemies) if (Math.hypot(e.x - R.x, e.y - R.y) < 620) { e.state = 'hunt'; } }); await p.waitForTimeout(700); const box = { x:W * 0.72, y:H * 0.35 }; await p.mouse.move(box.x, box.y); await p.mouse.down(); await p.waitForTimeout(1500); await f.evaluate(() => { __P.G.dlgQ = []; }); await p.waitForTimeout(500); }
test('tour', async t => { const names = Object.keys(STOPS).filter(n => !want.length || want.includes(n)), jobs = [...names];
  await Promise.all([0, 1].map(async () => { while (jobs.length) { const n = jobs.shift(), p = await t.open('test.html'); await p.setViewportSize({ width:W, height:H }); await p.evaluate(() => { document.documentElement.classList.add('pseudofs'); document.getElementById('stage').classList.add('fs'); }); await p.waitForTimeout(500);
    try { await STOPS[n](p); await p.waitForTimeout(150); await p.screenshot({ path:path.join(DIR, n + '.png') }); console.log('  ' + n); } catch (e) { console.log('  ' + n + ' FAILED: ' + e.message.split('\n')[0]); } await p.context().close(); } })); });
