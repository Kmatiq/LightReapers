// The mission menu: every expedition and round can be started from it, the way back works, and the saved run is never touched
const { test } = require('./lib');
const SAVE = { v:1, round:5, marker:'mine' };
const PART = process.argv[2]; // exp or rounds; both when left out
test('menu' + (PART ? ' ' + PART : ''), async t => {
  const guard = p => p.evaluate(() => JSON.stringify([Object.keys(localStorage).filter(k => /run/i.test(k)).map(k => localStorage.getItem(k)), __meta.d]));
  const open = async () => { const p = await t.open('test.html'); await p.evaluate(s => { localStorage.setItem('lr-run', JSON.stringify(s)); }, SAVE); return p; };
  const exps = [[1, null], [2, null], [3, null], [4, '1'], [4, '0']].map(([n, stays]) => async () => { const p = await open(), w = `expedition ${n}${stays ? ' stays ' + stays : ''}`, before = await guard(p);
      await p.click('#pickBtn'); if (n === 1) await t.shot(p, 'menu'); await p.click(`[data-ex="${n}"]${stays ? `[data-stays="${stays}"]` : ''}`); await p.waitForTimeout(300);
      await p.evaluate(() => { [...document.querySelectorAll('#sqGrid .sq[data-id]')].slice(0, 2).forEach(b => b.click()); document.getElementById('sqGo').click(); });
      await p.waitForTimeout(3500); const fr = p.frames().find(f => f.url().includes('prototyp')); if (!t.check(!!fr, `${w}: did not open`)) return; await fr.waitForFunction(() => window.__P && __P.G, null, { timeout:30000 });
      const st = await fr.evaluate(() => ({ m:__P.LAY.mission, s:!!__P.G.stays4, r:__P.G.earth.rate })); t.check(st.m === n && (n !== 4 || st.s === (stays === '1')), `${w}: wrong mission ${JSON.stringify(st)}`); t.check(st.r === 0.0004, `${w}: Earth falls too fast (${st.r})`);
      const earth = n === 2; await fr.evaluate(kind => { const G = __P.G; __P.skip(); G.squad[1].injured = true; G.over = false; if (kind === 'done') { G.endKind = 'done'; end(true); } else parent.postMessage({ type:'lr-exp-end', kind:'earth', n:G.n, es:0, squad:[] }, '*'); }, earth ? 'earth' : 'done');
      if (earth) { await p.waitForFunction(() => { const g = __g(); if (g.dlg) g.nextDialog(); return !document.getElementById('end').hidden; }, null, { timeout:15000 }); t.check(await p.evaluate(() => document.getElementById('endCheck').hidden && document.getElementById('endRetry').textContent === 'Try again'), `${w}: the end screen offers the saved run`); await p.click('#endMenu'); }
      else { await p.waitForTimeout(700); await fr.click('#again'); await p.waitForTimeout(500); const list = await p.textContent('#eeList'); t.check(!/crust|\+\d+ metal|next expedition|evidence/i.test(list), `${w}: talks about supplies (${list})`); if (n === 3) await t.shot(p, 'menu_result');
        if (n === 1) { await p.click('#eeAgain'); await p.waitForTimeout(300); t.check(await p.isVisible('#squad'), `${w}: Play again did not work`); await p.click('#sqSkip'); } else await p.click('#eeGo'); await p.waitForTimeout(200); t.check(await p.isVisible('#pick'), `${w}: did not come back to the menu`); await p.click('#pkBack'); }
      t.check(await p.isVisible('#title') && await p.evaluate(() => !__g()), `${w}: no start screen`); t.check(await guard(p) === before, `${w}: the save was changed`); });
  const rounds = [...[1, 2, 3].map(c => async () => { const p = await open(), before = await guard(p), last = c === 3 ? 8 : 12;
      for (let r = 1; r <= last; r++) { const w = `chapter ${c} round ${r}`; await p.click('#pickBtn'); await p.click(`[data-ch="${c}"][data-r="${r}"]`); await p.waitForTimeout(60);
        const b = await p.evaluate(() => { const g = __g(); return { ch:g.chap, r:g.round, ph:g.phase, btn:document.getElementById('startRound').textContent, lvl:g.hero.level, metal:Math.round(g.res.metal) }; });
        t.check(b.ch === c && b.r === r - 1 && b.ph === 'build' && /round/i.test(b.btn), `${w}: ${JSON.stringify(b)}`); await p.click('#startRound');
        const s = await p.evaluate(() => { const g = __g(); for (let i = 0; i < 1200; i++) { while (g.dlg) g.nextDialog(); g.hero.hp = g.hero.max; g.es.hp = g.es.max; if (!document.getElementById('boost').hidden) break; g.update(1 / 60); } return { r:g.round, ph:g.phase }; });
        t.check(s.r === r && ['play', 'clear', 'build'].includes(s.ph), `${w}: did not start ${JSON.stringify(s)}`); if (r === last) await t.shot(p, 'menu_ch' + c);
        await p.evaluate(() => { document.getElementById('menuBtn').click(); document.getElementById('pmMenu').click(); }); t.check(await p.isVisible('#title') && !await p.isVisible('#pmenu'), `${w}: Main menu did not work`); }
      t.check(await guard(p) === before, `chapter ${c}: the save was changed`); }),
    async () => { const p = await open(); await p.evaluate(() => { localStorage.setItem('lr-intro', '1'); }); await p.click('#startBtn'); await p.click('#hgGo'); await p.waitForTimeout(500); await p.evaluate(() => document.getElementById('menuBtn').click()); await p.click('#pmMenu'); t.check(await p.isVisible('#pmenu') && /Leave/.test(await p.textContent('#pmMenu')), 'a story run is left without asking'); await p.click('#pmMenu'); t.check(await p.isVisible('#title'), 'story: Main menu did not work'); }];
  const jobs = [...(PART === 'rounds' ? [] : exps), ...(PART === 'exp' ? [] : rounds)];
  await Promise.all([0, 1, 2].map(async () => { while (jobs.length) await jobs.shift()(); })); });
