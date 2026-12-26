import { KokoroTTS } from 'kokoro-js';
import { env, RawAudio } from '@huggingface/transformers';
import fs from 'fs';
const out = process.argv[2]; env.cacheDir = process.argv[3]; fs.mkdirSync(out, { recursive: true });
const tts = await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype: 'q8', device: 'cpu' });
const SR = 24000;
// each part: [phonemes, speed, silence after in s, gain]
const T = {
  A_calm: [
    ['smˈɪθ. ɪts lˈɪnd.', .88, .45, 1],
    ['ðə mˈɑːɾʃən ɡˈeːt dʒʌst bluː wˈaɪd ˈoːpən, ænd wʌtɛvəɾs poːɾɪŋ ˈaʊt ˈɪsənt fɾˈɛndli.', .92, .55, 1],
    ['kiːp ðɛm əwˈeː fɾʌm ˈœːɾθ.', .8, 0, 1]],
  B_firm: [
    ['smˈɪθ. ɪts lˈɪnd.', .92, .3, 1],
    ['ðə mɑːɾʃən ɡˈeːt dʒʌst bluː wˈaɪːd ˈoːːpən.', .92, .3, 1.05],
    ['ænd wʌtˈɛvəɾs poːɾɪŋ aʊt, ˈɪsənt fɾˈɛːndli.', .88, .6, 1],
    ['kˈiːp ðɛm əwˈeːː, fɾʌm ˈœːːɾθ!', .82, 0, 1.12]],
  C_grave: [
    ['smˈɪθ… ɪts lˈɪnd.', .8, .6, 1],
    ['ðə mˈɑːɾʃən ɡeːt dʒʌst bluː wˈaɪd ˈoːpən.', .84, .5, 1],
    ['ænd wʌtɛvəɾs poːɾɪŋ ˈaʊt… ˈɪsənt fɾɛndli.', .82, .8, .95],
    ['kiːp ðɛm əwˈeː… fɾʌm ˈœːɾθ.', .74, 0, 1]],
};
const rms = a => Math.sqrt(a.reduce((s, v) => s + v * v, 0) / a.length);
for (const [n, parts] of Object.entries(T)) {
  const seg = [];
  for (const [p, speed, gap, gain] of parts) {
    const { input_ids } = tts.tokenizer(p, { truncation: true });
    if (input_ids.dims[1] < [...p].length + 2) console.log('dropped symbols in', p);
    const x = (await tts.generate_from_ids(input_ids, { voice: 'am_onyx', speed })).audio;
    let a = 0, b = x.length - 1; while (Math.abs(x[a]) < .008) a++; while (Math.abs(x[b]) < .008) b--;
    a = Math.max(0, a - 960); b = Math.min(x.length, b + 2400); const y = x.slice(a, b), f = 480;
    for (let i = 0; i < f; i++) { y[i] *= i / f; y[y.length - 1 - i] *= i / f; }
    const g = .08 / rms(y) * gain; seg.push(y.map(v => v * g), new Float32Array(Math.round(gap * SR)));
  }
  const all = new Float32Array(seg.reduce((s, y) => s + y.length, 0)); let o = 0; for (const y of seg) { all.set(y, o); o += y.length; }
  let m = 0; for (const v of all) m = Math.max(m, Math.abs(v)); const k = .85 / m; for (let i = 0; i < all.length; i++) all[i] *= k;
  await new RawAudio(all, SR).save(`${out}/lind_${n}.wav`); console.log(n, (all.length / SR).toFixed(1) + ' s, parts', seg.filter((_, i) => i % 2 == 0).map(y => (y.length / SR).toFixed(1)).join(' '));
}
