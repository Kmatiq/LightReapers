// every spoken line in the two game files: who can say it, and all the versions its conditions allow
const fs = require('fs'), acorn = require('acorn'), walk = require('acorn-walk');
const CAST = new Set('vael okoro juno clerk lind mimer saarinen signal okand rask osei sato hale volkova berg ekot echo novak mendez okafor lund kade mira ruth ivo'.split(' '));
const root = process.argv[2], out = [], dyn = [];
for (const file of ['galaxy-defence-koncept', 'prototyp-expedition']) {
  const html = fs.readFileSync(`${root}/concept/${file}.html`, 'utf8'); const src = [...html.matchAll(/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n;\n');
  const ast = acorn.parse(src, { ecmaVersion:'latest', sourceType:'script', locations:true, allowReturnOutsideFunction:true }), code = n => src.slice(n.start, n.end), C = {};
  walk.simple(ast, { VariableDeclarator(d){ if (d.id.type === 'Identifier' && d.init) (C[d.id.name] = C[d.id.name] || []).push(d.init); } });
  const prop = (o, k) => o.properties.find(p => p.key && (p.key.name === k || String(p.key.value) === k));
  const uniq = a => [...new Set(a)];
  function ev(n, d = 0){ if (!n || d > 12) return ['{?}'];
    switch (n.type) {
      case 'Literal': return [n.value == null ? '' : String(n.value)];
      case 'TemplateLiteral': { let r = ['']; n.quasis.forEach((q, i) => { r = r.map(s => s + q.value.cooked); if (n.expressions[i]) { const v = ev(n.expressions[i], d + 1).map(x => x === '{?}' ? `{${code(n.expressions[i]).slice(0, 90)}}` : x); r = r.flatMap(s => v.map(x => s + x)); } if (r.length > 60) r = r.slice(0, 60); }); return uniq(r); }
      case 'ConditionalExpression': return uniq([...ev(n.consequent, d + 1), ...ev(n.alternate, d + 1)]);
      case 'LogicalExpression': return n.operator === '&&' ? ev(n.right, d + 1) : uniq([...ev(n.left, d + 1), ...ev(n.right, d + 1)]);
      case 'BinaryExpression': if (n.operator === '+') { const a = ev(n.left, d + 1), b = ev(n.right, d + 1); return uniq(a.flatMap(x => b.map(y => x + y))).slice(0, 60); } return ['{?}'];
      case 'MemberExpression': { if (n.object.type === 'Identifier' && !n.computed && C[n.object.name] && C[n.object.name].length === 1 && C[n.object.name][0].type === 'ObjectExpression') { const p = prop(C[n.object.name][0], n.property.name); if (p) return ev(p.value, d + 1); }
        if (n.computed && n.object.type === 'ArrayExpression') return uniq(n.object.elements.flatMap(e => ev(e, d + 1))); if (n.computed && n.object.type === 'ObjectExpression') return uniq(n.object.properties.flatMap(p => ev(p.value, d + 1))); return ['{?}']; }
      case 'Identifier': { const c = C[n.name]; if (c && c.length === 1 && /Literal|Conditional|Template/.test(c[0].type)) return ev(c[0], d + 1); return ['{?}']; }
      default: return ['{?}']; } }
  const add = (who, tn, kind) => { const W = ev(who).filter(w => w !== '{?}'), T = tn.type === 'ArrayExpression' ? tn.elements.flatMap(e => ev(e)) : ev(tn);
    for (const t of T) { if (!t || t.length < 2) continue; const r = { src:code(tn).slice(0, 700), file:file[0] === 'g' ? 'game' : 'exp', line:tn.loc.start.line, who:W.length ? W : [code(who).slice(0, 80)], text:t, kind }; (/\{|\}/.test(t) || !W.length || !W.every(w => CAST.has(w) || w === 'narrator') ? dyn : out).push(r); } };
  walk.ancestor(ast, {
    CallExpression(n){ const f = n.callee.type === 'MemberExpression' ? n.callee.property.name : n.callee.name, a = n.arguments;
      if (/^(say|talk)$/.test(f) && a.length >= 2) add(a[0], a[1], f); else if (/^(bark|quip)$/.test(f) && a.length >= 3) add(a[1], a[2], f); },
    ArrayExpression(n){ const [a, b] = n.elements; if (a && b && ev(a).some(w => CAST.has(w)) && (b.type === 'TemplateLiteral' || b.type === 'Literal' && typeof b.value === 'string' || b.type === 'ConditionalExpression' || b.type === 'MemberExpression' && b.object.name === 'ST' || b.type === 'BinaryExpression')) { if (ev(b).some(t => /[ .!?]/.test(t))) add(a, b, 'list'); } },
    ObjectExpression(n){ const t = prop(n, 'text'), w = prop(n, 'who'), i = prop(n, 'img'); if (t && i && prop(n, 'mus')) add({ type:'Literal', value:w ? (/Lind/.test(ev(w.value)[0]) ? 'lind' : /Saarinen/.test(ev(w.value)[0]) ? 'saarinen' : ev(w.value)[0]) : 'narrator' }, t.value, 'film'); else if (t && w) add(w.value, t.value, 'object'); } });
}
const seen = new Map(); for (const r of out) for (const w of r.who) { const k = r.file + '|' + w + '|' + r.text; if (!seen.has(k)) seen.set(k, { file:r.file, who:w, text:r.text, kind:r.kind, line:r.line }); }
const L = [...seen.values()]; fs.writeFileSync('lines.json', JSON.stringify(L, null, 1)); fs.writeFileSync('dyn.json', JSON.stringify(dyn, null, 1));
const by = {}; for (const l of L) { const b = by[l.file + ' ' + l.who] = by[l.file + ' ' + l.who] || [0, 0]; b[0]++; b[1] += l.text.length; } console.log(L.length, 'lines', L.reduce((s, l) => s + l.text.length, 0), 'chars'); console.log(Object.entries(by).map(([k, v]) => `${k}:${v[0]}`).join('  '));
console.log('--- need a closer look:', dyn.length); for (const d of dyn) console.log(`${d.file[0]}${d.line} ${d.kind} ${d.who.join('/')} | ${d.text.slice(0, 210)}`);
