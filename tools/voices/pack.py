# wav -> mp3 (32 kbps mono) + vo/keys.js.  pack.py <pylib> <wavdir> <vo dir> <jobs.json...>
import sys,json,wave,os,glob,concurrent.futures as cf
sys.path.insert(0,sys.argv[1]); import lameenc
wd,vo=sys.argv[2:4]; jobs=[j for f in sys.argv[4:] for j in json.load(open(f,encoding='utf8'))]
kf=vo+'/keys.js'; old=dict(x.split(':') for x in open(kf).read().split('"')[1].split(',')) if os.path.exists(kf) else {}
def one(j):
    s=f"{wd}/{j['key']}.wav"; d=f"{vo}/{j['key']}.mp3"
    if not os.path.exists(s): return (j['key'],int(old[j['key']]),False) if j['key'] in old and os.path.exists(d) else None  # recorded earlier, on another computer
    w=wave.open(s,'rb'); n=w.getnframes(); sec=n/w.getframerate()
    if not(os.path.exists(d) and os.path.getmtime(d)>=os.path.getmtime(s)):
        e=lameenc.Encoder(); e.set_bit_rate(32); e.set_in_sample_rate(24000); e.set_channels(1); e.set_quality(2); e.silence()
        b=bytes(e.encode(w.readframes(n))+e.flush()); open(d,'wb').write(b)
    return j['key'],round(sec*10),bool(j.get('film'))
with cf.ThreadPoolExecutor(3) as p: r=[x for x in p.map(one,jobs) if x]
k=sorted({(a,b) for a,b,f in r if not f}); open(vo+'/keys.js','w',newline='\n').write('/* made by tools/voices/pack.py */\nwindow.LR_VO = "'+','.join(f'{a}:{b}' for a,b in k)+'";\n')
print(len(jobs),'lines,',len(r),'recorded,',round(sum(b for a,b,f in r)/600,1),'min,',round(sum(os.path.getsize(f) for f in glob.glob(vo+'/*.mp3'))/1e6,1),'MB'); print('missing',[j['key'] for j in jobs if not os.path.exists(f"{wd}/{j['key']}.wav")][:5])
