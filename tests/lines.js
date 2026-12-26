// The voices of the crew: node tests/lines.js [game|exp]. Every recording exists, talks and radio are spoken, pausing and closing stop them, and nearly every line that comes up in play has a voice
const { test } = require('./lib'), fs = require('fs'), path = require('path'), part = process.argv[2] || 'game';
const VO = path.join(__dirname, '../concept/vo');
const until = (p, f, arg, ms = 15000) => p.waitForFunction(f, arg, { timeout:ms, polling:50 }).then(() => true, () => false);
test(`lines, ${part}`, async t => {
  if (part === 'game') {
    const p = await t.open('test.html'), keys = await p.evaluate(() => [...LrVo.keys()]), on = await p.evaluate(() => [...__voice().VO_KEYS]);
    const files = fs.readdirSync(VO).filter(f => f.endsWith('.mp3')).map(f => f.slice(0, -4)), have = new Set(files), known = new Set([...keys, ...on]);
    t.check(keys.length > 1000, `only ${keys.length} recordings in vo/keys.js`); const gone = keys.filter(k => !have.has(k)), odd = files.filter(k => !known.has(k)); t.check(!gone.length, 'missing files: ' + gone.slice(0, 5)); t.check(!odd.length, 'files nobody plays: ' + odd.slice(0, 5));
    await p.mouse.click(5, 5); await p.evaluate(() => __audio()[0].init()); t.check(await until(p, () => Object.keys(__audio()[0].buf).length >= 30), 'recorded effects are missing');
    await p.evaluate(() => { __play(1, 1); }); await p.click('#startRound');
    t.check(await until(p, () => __g() && __g().dlg && __voice().Voice.talking() && __voice().Voice.a.currentTime > 0.3), 'the first talk is silent');
    const first = await p.evaluate(() => { const V = __voice().Voice; window.a1 = V.a; V.a.pause(); const at = V.a.currentTime; return new Promise(ok => setTimeout(() => { const still = V.a.currentTime === at && !V.talking(); V.a.play(); setTimeout(() => ok({ still, on:V.talking() && V.a.currentTime >= at }), 250); }, 300)); });
    t.check(first.still, 'pausing does not hold the voice'); t.check(first.on, 'the voice does not go on after a pause');
    await p.evaluate(() => { const g = __g(); g.dlgQ.length = 0; g.nextDialog(); }); t.check(await p.evaluate(() => a1.src === null && !__voice().Voice.a), 'the voice goes on after the talk is closed');
    const rad = await p.evaluate(async () => { const g = __g(), m = { who:'mimer', text:'Hull\'s at nine hundred degrees. It likes it in here.', t:0, dur:1 }; g.onRadio(m); const V = __voice().Voice, sec = V.a && V.a.sec; const r = { sec, dur:m.dur }; g.onRadio(null); r.off = !V.a; return r; });
    t.check(rad.sec > 1 && rad.dur > rad.sec, 'a radio line leaves the screen before it is said: ' + JSON.stringify(rad)); t.check(rad.off, 'the radio voice goes on after the line is gone');
    // the talks that open each round, in all three chapters
    for (const [c, n] of [[1, 12], [2, 12], [3, 8]]) for (let r = 1; r <= n; r++) await p.evaluate(([c, r]) => { __play(c, r); document.getElementById('startRound').click(); const g = __g(); if (!g.dlg) g.nextDialog(); let k = 0; if (g.dlg) window.talks = (window.talks || 0) + 1; while (g.dlg && k++ < 60) { LrVo.sec(g.dlg.who, g.dlg.text); g.nextDialog(); } }, [c, r]);
    // the music of each chapter, and that every piece is there
    const mus = await p.evaluate(async () => { const M = __audio()[1], out = {}; for (const c of [1, 2, 3]) { __play(c, 2); const g = __g(); g.phase = 'play'; g.boss = null; g.horror = false; out[c] = M.want(); }
      out.bad = []; for (const n of ['titel', 'bygg', 'strid', 'domstol', 'vild', 'boss', 'skorden', 'seger', 'forlust', 'mars', 'triton', 'sigill']) { const r = await fetch(`musik/${n}.mp3`); if (!r.ok) { out.bad.push(n); continue; } if (M.LOOP[n]) { const b = await __audio()[0].ac.decodeAudioData(await r.arrayBuffer()); if (!(M.LOOP[n][1] < b.duration)) out.bad.push(n + ' is shorter than its loop'); } } return out; });
    t.check(mus[1] === 'strid' && mus[2] === 'domstol' && mus[3] === 'vild', 'wrong music in a chapter: ' + JSON.stringify(mus)); t.check(!mus.bad.length, 'music missing: ' + mus.bad);
    const miss = await p.evaluate(() => [...LrVo.miss]); for (const m of miss) t.log('no voice: ' + m); const talks = await p.evaluate(() => window.talks); t.check(talks > 25, `only ${talks} of 32 rounds open with a talk`); t.check(!miss.length, `${miss.length} lines without a voice`);
  } else {
    const p = await t.open('prototyp.html'); await p.evaluate(() => __P.setMission(1)); await p.click('#go');
    t.check(await until(p, () => __P.G && (__P.G.dlgQ.length || __P.G.radio.length) && __P.Vo.talking(), 0, 30000), 'nobody says anything on the way in');
    const r = await p.evaluate(async () => { const { G, Vo } = __P, a = Vo.a, nap = ms => new Promise(ok => setTimeout(ok, ms)); G.paused = true; await nap(300); const held = a.held; G.paused = false; await nap(300); const again = !a.held; G.dlgQ = []; G.radio = []; G.radioQ = []; await nap(200); return { held, again, off:Vo.a === null || Vo.a !== a }; });
    t.check(r.held && r.again, 'pausing does not hold the voice: ' + JSON.stringify(r)); t.check(r.off, 'the voice goes on after its line is gone');
    await p.goto(t.url + 'prototyp.html?snd=0'); await p.evaluate(() => __P.setMission(1)); await p.click('#go'); await p.waitForTimeout(6000); t.check(await p.evaluate(() => !__P.Vo.a), 'the crew talks although the sound is off');
  } });
