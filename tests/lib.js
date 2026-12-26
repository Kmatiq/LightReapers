// Shared by all tests: wraps the two game files exactly like the GitHub Pages workflow does, serves them, and opens pages.
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'), OUT = path.join(__dirname, 'out');
const yml = fs.readFileSync(path.join(ROOT, '.github/workflows/pages.yml'), 'utf8');
const heads = [...yml.matchAll(/echo '(<!doctype html>.*)'/g)].map(m => m[1]);
const folders = yml.match(/cp -r (.*) _site\//)[1].split(/\s+/).map(f => f.replace('concept/', ''));
const wrap = (head, file) => `${head}\n${fs.readFileSync(path.join(ROOT, 'concept', file), 'utf8')}\n</body></html>`;
const game = wrap(heads[0], 'galaxy-defence-koncept.html'), expedition = wrap(heads[1], 'prototyp-expedition.html');
// test.html is the game with a few handles into its closure. The published page has none of these.
const HOOK = 'window.__g = () => game; window.__ch2 = () => startChapter2(); window.__ch3 = () => startChapter3(); window.__meta = Meta; window.__play = (c, n) => playRound(c, n); window.__exp = (n, s) => playExp(n, s); window.__title = Title; window.__audio = () => [Sound, Music]; window.__voice = () => ({ Voice, voHash, VO_KEYS, IntroMusic }); window.__story = () => ({ ROUNDS, TRIPS, CHAPTERS, LAMPS, FILMS, SCENES, picSrc, planets:PS });\n';
const hooked = game.replace(/^function startChapter2\(\)\{/m, m => HOOK + m);
if (hooked === game) throw new Error('startChapter2 not found: update HOOK in tests/lib.js');
const PAGES = { '/index.html':game, '/':game, '/prototyp.html':expedition, '/test.html':hooked };
const TYPE = { webp:'image/webp', png:'image/png', jpg:'image/jpeg', mp3:'audio/mpeg', ogg:'audio/ogg', wav:'audio/wav', json:'application/json', mp4:'video/mp4', js:'text/javascript' };

function serve(){ return new Promise(ok => { const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  if (PAGES[u]) { r.writeHead(200, { 'content-type':'text/html; charset=utf-8' }); return r.end(PAGES[u]); }
  if (u === '/favicon.ico') { r.writeHead(204); return r.end(); }
  const f = path.join(ROOT, 'concept', u); // only the folders the workflow copies, so a forgotten folder gives a 404 here too
  if (!folders.includes(u.split('/')[1]) || !f.startsWith(path.join(ROOT, 'concept') + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type':TYPE[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  s.listen(0, '127.0.0.1', () => ok(s)); }); }

// test(name, async t => {...}): t.open(page), t.check(ok, text), t.shot(page, name), t.log(text)
async function test(name, fn){ fs.mkdirSync(OUT, { recursive:true }); const s = await serve(), b = await chromium.launch(), bad = [], url = `http://127.0.0.1:${s.address().port}/`; let n = 0;
  const t = { url, log:x => console.log(`  ${x}`), check(ok, text){ n++; if (!ok) { bad.push(text); console.log(`  FAIL ${text}`); } return ok; },
    async open(page){ const p = await (await b.newContext({ viewport:{ width:1280, height:760 } })).newPage(); p.on('pageerror', e => bad.push('page error: ' + e.message + ' ' + (e.stack || '').split('\n')[1])); p.on('response', r => { if (r.status() === 404) bad.push('404 ' + r.url()); }); p.setDefaultNavigationTimeout(90000); await p.goto(url + page); await p.waitForTimeout(1500); return p; },
    shot:(p, f) => p.screenshot({ path:path.join(OUT, f + '.png') }) };
  try { await fn(t); } catch (e) { bad.push('stopped: ' + e.message.slice(0, 600)); }
  await b.close(); s.close(); s.closeAllConnections && s.closeAllConnections();
  console.log(`${bad.length ? 'FAIL' : 'PASS'} ${name} (${n} checks)`); for (const x of new Set(bad)) console.log('  - ' + x); process.exitCode = bad.length ? 1 : 0; }
module.exports = { test };
