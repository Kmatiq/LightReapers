// node tests/maps.js <mission> [count]   generates random maps and checks that everything can be reached from the landing pad
const { test } = require('./lib'), MIS = +(process.argv[2] || 1), N = +(process.argv[3] || 30);
test(`maps, mission ${MIS}`, async t => { const p = await t.open('prototyp.html'); let good = 0;
  for (let i = 0; i < N; i++) { await p.evaluate(m => { document.querySelector('#menu').hidden = false; __P.setMission(m); }, MIS); await p.click('#go'); await p.waitForTimeout(50);
    const r = await p.evaluate(() => { const P = __P, G = P.G, L = P.LAY, bad = []; P.skip(); for (let i = 0; i < 20; i++) { if (G.dlgQ.length) P.advance(); P.update(1 / 30); }
      // flood fill over 20 px cells from the pad; gates count as open
      const S = 20, W = 4300 / S, H = 2400 / S, seen = new Uint8Array(W * H), s0 = [Math.floor(L.PAD[0] / S), Math.floor(L.PAD[1] / S)], q = [s0]; seen[s0[1] * W + s0[0]] = 1;
      while (q.length) { const [i, j] = q.pop(); for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = i + di, c = j + dj; if (a < 0 || c < 0 || a >= W || c >= H || seen[c * W + a] || !P.walk(a * S + 10, c * S + 10)) continue; seen[c * W + a] = 1; q.push([a, c]); } }
      const reach = (x, y) => seen[Math.floor(y / S) * W + Math.floor(x / S)] === 1, near = (p, d) => [[d, 0], [-d, 0], [0, d], [0, -d]].some(([a, b]) => reach(p[0] + a, p[1] + b)), need = (ok, n) => { if (!ok) bad.push(n); };
      need(reach(...L.SKY), 'pickup'); if (L.HACK) need(reach(...L.HACK), 'hack'); need(reach(L.gate2[0], L.gate2[1]), 'gate 2');
      for (const it of L.items) need(reach(it.x, it.y), 'item ' + it.kind); for (const s of L.sleepers) need(P.walk(...s), 'sleeper in a wall'); for (const m of L.murals) need(reach(m.x + Math.cos(m.a) * 60, m.y + Math.sin(m.a) * 60), 'mural'); for (const R of L.ROOMS) need(reach(R.x + 1, R.y + 1) || reach(R.x + 60, R.y + 60), 'room ' + R.id);
      if (L.mission === 1) { need(reach(...L.berg), 'Berg'); need(reach(...L.saar), 'Saarinen'); need(reach(...L.cell), 'cell'); }
      if (L.mission === 2) { for (const w of L.V2.wells) need(near(w, 50), 'light well'); need(reach(...L.V2.saarD), 'Saarinen'); need(near(L.V2.colossus, 120), 'colossus'); need(near(L.V2.echo, 70), 'echo'); for (const g of L.V2.vaultGuards) need(reach(...g), 'vault guard'); }
      if (L.mission === 3) { const V = L.V3; for (const w of V.prisms) need(near(w, 60), 'prism'); need(near(V.centre, 100), 'centre'); need(reach(...V.arch), 'Archivist'); need(near(V.copy, 70), 'copy'); for (const b of V.beacons) need(near(b, 50), 'beacon'); }
      if (L.mission === 4) { const V = L.V2.v4; for (const w of V.wells) need(near(w, 60), 'light well'); need(V.anchors.length === 3, 'three moorings'); for (const w of V.anchors) need(near(w, 60), 'mooring'); for (const w of [...V.lanterns, ...V.tenders]) need(reach(...w), 'enemy'); need(near(L.V2.echo, 90), 'echo'); need(L.items.filter(i => i.lore).length === 4, 'four notes'); need(L.murals.length === 1, 'one mural'); }
      const o = { seed:L.seed, bad }; G.over = true; return o; });
    if (t.check(!r.bad.length, `seed ${r.seed}: cannot reach ${r.bad.join(', ')}`)) good++; }
  t.log(`${good} of ${N} maps are fine`); });
