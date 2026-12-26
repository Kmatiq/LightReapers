// reads recordings back with a speech recogniser and compares with the script: node asr.mjs jobs.json wavdir cache [stride] [who]
import { pipeline, env } from '@huggingface/transformers'; import fs from 'fs'; const [jf,dir,cache,stride='1',who='']=process.argv.slice(2); env.cacheDir=cache;
const asr=await pipeline('automatic-speech-recognition','onnx-community/whisper-base.en',{dtype:'q8',device:'cpu'});
const norm=t=>t.toLowerCase().replace(/[^a-z0-9 ]/g,'').split(/\s+/).filter(Boolean), dist=(a,b)=>{const d=a.map((_,i)=>[i+1]);d.unshift([...Array(b.length+1).keys()]);for(let i=1;i<=a.length;i++)for(let j=1;j<=b.length;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!==b[j-1]));return d[a.length][b.length];};
const J=JSON.parse(fs.readFileSync(jf)).filter(j=>(!who||who.split(',').includes(j.who))&&fs.existsSync(`${dir}/${j.key}.wav`)).filter((_,i)=>i%+stride===0), by={};
for(const j of J){const b=fs.readFileSync(`${dir}/${j.key}.wav`),n=(b.length-44)/2,x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=b.readInt16LE(44+i*2)/32768;const m=Math.floor(n*2/3),y=new Float32Array(m);for(let i=0;i<m;i++){const p=i*1.5,k=p|0;y[i]=x[k]+((x[k+1]??0)-x[k])*(p-k);}
 const r=(await asr(y)).text.trim(),w=norm(j.text),e=dist(w,norm(r))/w.length;(by[j.who]??=[]).push(e);if(e>.3)console.log(j.who,j.key,e.toFixed(2),'\n  want',j.text,'\n  got ',r);}
for(const k in by)console.log(k,by[k].length,'word error',(by[k].reduce((a,b)=>a+b,0)/by[k].length).toFixed(2));
