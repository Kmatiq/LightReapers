/* Voices, shared by the game and the expeditions. keys.js lists every recording as "<hash>:<tenths of a second>";
   the hash is djb2 of "en|<speaker>|<line>", so a line that changes loses its voice until a new one is recorded (tools/voices/README.md).
   miss collects lines that were shown without a recording, for the tests. */
const LrVo = (() => {
  const LEN = new Map((window.LR_VO || '').split(',').filter(Boolean).map(s => { const [k, n] = s.split(':'); return [k, n / 10]; })), bufs = new Map();
  const hash = t => { let h = 5381; for (const b of new TextEncoder().encode(t)) h = (Math.imul(h, 33) ^ b) >>> 0; return h.toString(16).padStart(8, '0'); };
  const key = (who, text) => hash('en|' + who + '|' + String(text).replace(/\s+/g, ' ').trim()), miss = new Set(), sec = (who, text) => { const n = LEN.get(key(who, text)) || 0; if (!n) miss.add(who + '|' + text); return n; };
  /* the last few recordings stay in memory, the rest are fetched when they are needed */
  function get(ac, k){ let p = bufs.get(k); if (p) return p; p = fetch(`vo/${k}.mp3`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error('no voice'))).then(a => new Promise((ok, no) => ac.decodeAudioData(a, ok, no)));
    p.catch(() => bufs.delete(k)); bufs.set(k, p); if (bufs.size > 8) bufs.delete(bufs.keys().next().value); return p; }
  /* one line being spoken. Web Audio and not an <audio> tag: an iPhone lets it start without a press, and it can go through the radio */
  class Line {
    constructor(ac, k, o){ this.ac = ac; this.sec = LEN.get(k); this.o = o; this.at = 0; this.t0 = 0; this.held = false; this.ended = false; this.src = null; this.buf = null;
      const giveUp = setTimeout(() => { if (!this.buf) this.ended = true; }, 5000); get(ac, k).then(b => { clearTimeout(giveUp); if (this.ended) return; this.buf = b; if (!this.held) this.start(); }, () => { clearTimeout(giveUp); this.ended = true; }); }
    start(){ const ac = this.ac, s = ac.createBufferSource(), g = ac.createGain(); s.buffer = this.buf; g.gain.value = this.o.vol || 1; let n = s;
      if (this.o.radio) for (const [type, f, q] of [['highpass', 330, 0.7], ['peaking', 1700, 0.9], ['lowpass', 3600, 0.7]]) { const b = ac.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; if (type === 'peaking') b.gain.value = 6; n.connect(b); n = b; }
      n.connect(g); g.connect(this.o.out || ac.destination); s.onended = () => { if (this.src === s) { this.src = null; this.ended = true; } }; this.t0 = ac.currentTime - this.at; s.start(0, this.at); this.src = s; }
    get currentTime(){ return this.src ? this.ac.currentTime - this.t0 : this.at; }
    get paused(){ return this.held || this.ac.state !== 'running'; }
    pause(){ this.held = true; const s = this.src; if (!s) return; this.at = this.currentTime; this.src = null; try { s.stop(); } catch (_) {} }
    play(){ if (this.held && !this.ended) { this.held = false; if (this.buf) this.start(); } return Promise.resolve(); } }
  return { key, sec, miss, has:(who, text) => LEN.has(key(who, text)), size:LEN.size, keys:() => [...LEN.keys()],
    load(ac, who, text){ const k = key(who, text); if (ac && LEN.has(k)) get(ac, k).catch(() => {}); },
    line(ac, who, text, o = {}){ const k = key(who, text); if (!LEN.has(k)) miss.add(who + '|' + text); return ac && LEN.has(k) ? new Line(ac, k, o) : null; } };
})();
