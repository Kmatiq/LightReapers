// Recorded voices in the opening films: the name fits the words, the sentences follow the voice, the picture waits for it, and the film works without it
const { test } = require('./lib'), fs = require('fs'), path = require('path');
const SHOT = 8; // Lind, in film 1
const wait = (p, f, arg, ms = 25000) => p.waitForFunction(f, arg, { timeout:ms, polling:30 }).then(() => true, () => false);
const shot = p => p.evaluate(() => document.querySelectorAll('#inDots i.on').length);
// opens film 1 and steps to Lind; notes where in the voice each sentence came, and what the voice did
async function lind(t, prep){ const p = await t.open('test.html'); if (prep) await prep(p);
  await p.evaluate(() => { const V = __voice().Voice, play = V.play; window.got = { at:[], ms:[], plays:0 }; V.play = function(x){ play.call(this, x); if (this.a && /Smith, it's Lind/.test(x)) { got.plays++; got.a = this.a; if (window.rate) this.a.playbackRate = rate; } };
    window.see = () => { const s = [...document.querySelectorAll('#inCap .in-s')]; if (/Smith, it's Lind/.test(document.getElementById('inCap').textContent)) { got.t0 = got.t0 || performance.now(); s.forEach((x, i) => { if (x.classList.contains('on') && got.at[i] == null) { got.at[i] = got.a ? got.a.currentTime : -1; got.ms[i] = performance.now() - got.t0; } }); } }; setInterval(see, 25); });
  await p.click('#pickBtn'); await p.click('[data-film="1"]'); for (let i = 0; i < 60 && await shot(p) < SHOT; i++) { await p.keyboard.press('ArrowRight'); await p.waitForTimeout(120); }
  await wait(p, () => got.t0); return p; }
const low = p => p.evaluate(() => { const N = __voice().IntroMusic.N; return N ? N.low.gain.value : null; });
const speaks = p => p.evaluate(() => !!(got.a && !got.a.paused && !got.a.ended));
test('voice', async t => { await Promise.all([
  // names and sentences
  async () => { const p = await t.open('test.html'), L = await p.evaluate(() => { const { voHash, VO_KEYS } = __voice(), F = __story().FILMS; return { keys:[...VO_KEYS], shots:Object.values(F).flatMap(f => f.shots()).filter(s => s.cues).map(s => ({ key:voHash('en|' + s.text), n:s.text.split(/(?<=[.!?]["”]?)(?<!\b(?:Dr|Mr|Mrs|Ms)\.)\s+/).length, cues:s.cues })) }; });
    t.check(L.shots.length > 0, 'no picture has a voice'); for (const s of L.shots) { t.check(L.keys.includes(s.key), `a spoken line was changed: it needs a new recording named ${s.key}.mp3`); t.check(s.n === s.cues.length, `${s.key}: ${s.n} sentences but ${s.cues.length} cues`); }
    for (const k of L.keys) t.check(fs.existsSync(path.join(__dirname, '../concept/vo', k + '.mp3')), `vo/${k}.mp3 is missing`); await p.context().close(); },
  // the whole line, then on by itself
  async () => { const p = await lind(t); t.check(await wait(p, () => got.a && got.a.currentTime > 0.5), 'the voice never started'); await p.waitForTimeout(500); t.check(await low(p) < 0.6, 'the music does not step back');
    t.check(await wait(p, () => got.a.ended), 'the voice never finished'); t.check(await shot(p) === SHOT, 'the picture changed while Lind was talking'); const at = await p.evaluate(() => got.at); t.check(at.length === 3 && [0, 2.1, 7.1].every((c, i) => at[i] >= c && at[i] < c + 0.6 || i === 0), `the sentences came at ${at}`);
    await p.waitForTimeout(1400); t.check(await low(p) > 0.9, 'the music does not come back'); t.check(await wait(p, n => document.querySelectorAll('#inDots i.on').length === n, SHOT + 1), 'the film stops after the voice'); t.check(await p.evaluate(() => got.plays) === 1, 'the line was played more than once'); await p.context().close(); },
  // a slow voice outlasts the picture's own time
  async () => { const p = await lind(t, p => p.evaluate(() => { window.rate = 0.6; })); t.check(await wait(p, () => performance.now() - got.t0 > 12600), 'time stands still'); t.check(await shot(p) === SHOT && await speaks(p), 'the picture did not wait for the voice'); t.check(await wait(p, n => document.querySelectorAll('#inDots i.on').length > n, SHOT) && !await speaks(p), 'the film never went on'); await p.context().close(); },
  // one press shows the whole text and lets him talk, the next one changes picture; Skip ends it all
  ...['ArrowRight', 'Skip'].map(how => async () => { const p = await lind(t); await wait(p, () => got.a && got.a.currentTime > 0.2); if (how === 'Skip') { await p.click('#inSkip'); t.check(!await speaks(p) && await p.evaluate(() => document.getElementById('intro').hidden), 'Skip does not silence the voice'); await p.context().close(); return; }
    await p.keyboard.press(how); t.check(await p.evaluate(() => document.querySelectorAll('#inCap .in-s.on').length) === 3 && await speaks(p) && await shot(p) === SHOT, 'the first press should only show the text'); await p.keyboard.press(how); await wait(p, n => document.querySelectorAll('#inDots i.on').length > n, SHOT); t.check(await shot(p) === SHOT + 1 && !await speaks(p), 'the voice goes on into the next picture'); await p.context().close(); }),
  // without the voice the text keeps its own pace: voices off, sound off, the file gone, switched off half way, a file that never answers
  ...[['voices off', p => p.evaluate(() => { __voice().Voice.on = false; })], ['sound off', p => p.evaluate(() => { __audio()[0].on = false; })], ['no file', p => p.route('**/vo/*.mp3', r => r.abort())], ['switched off', null], ['silent server', p => p.route('**/vo/*.mp3', () => {})]].map(([k, prep]) => async () => { const p = await lind(t, prep); if (k === 'switched off') { await wait(p, () => got.a && got.a.currentTime > 0.3); await p.evaluate(() => __voice().Voice.stop()); }
    if (/^(voices|sound) off/.test(k)) t.check(await p.evaluate(() => got.plays) === 0, `${k}: the voice was played anyway`); t.check(await wait(p, () => got.ms.length === 3), `${k}: the text never finished`); const ms = await p.evaluate(() => got.ms[2]); t.check(ms < 9500, `${k}: the text took ${Math.round(ms)} ms`);
    t.check(await wait(p, n => document.querySelectorAll('#inDots i.on').length > n, SHOT), `${k}: the film stops`); t.check(await p.evaluate(() => { const N = __voice().IntroMusic.N; return !N || !N.ducked; }), `${k}: the music stays low`); await p.context().close(); })
].map(f => f())); });
