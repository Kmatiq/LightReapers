// node tests/run.js            everything
// node tests/run.js maps bot   only some of them
const { spawn } = require('child_process'), path = require('path'), os = require('os');
const ALL = [['maps', 1], ['maps', 2], ['maps', 3], ['maps', 4], ['bot', 1], ['bot', 2], ['bot', 3], ['bot', 4], ['murals'], ['feedback'], ['feel'], ['film', 'films'], ['film', 'scenes'], ['handover'], ['menu', 'exp'], ['menu', 'rounds'], ['save'], ['trial'], ['voice'], ['lines', 'game'], ['lines', 'exp'], ['wild']];
const want = process.argv.slice(2), jobs = ALL.filter(j => !want.length || want.includes(j[0])); let bad = 0; const t0 = Date.now();
const one = ([f, ...a]) => new Promise(ok => { let out = ''; const c = spawn(process.execPath, [path.join(__dirname, f + '.js'), ...a.map(String)]); const kill = setTimeout(() => { out += '\nFAIL ' + f + ': more than 6 minutes, stopped\n'; c.kill(); }, 360000);
  c.stdout.on('data', d => out += d); c.stderr.on('data', d => out += d); c.on('close', code => { clearTimeout(kill); if (code !== 0) bad++; console.log(`--- ${[f, ...a].join(' ')}\n${out.trim()}`); ok(); }); });
(async () => { const lanes = Math.max(1, Math.min(4, os.cpus().length)); await Promise.all(Array.from({ length:lanes }, async () => { while (jobs.length) await one(jobs.shift()); }));
  console.log(`\n${bad ? bad + ' FAILED' : 'ALL PASSED'} in ${Math.round((Date.now() - t0) / 1000)} s`); process.exitCode = bad ? 1 : 0; })();
