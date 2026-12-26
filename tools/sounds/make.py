"""Effects and music through a local Mirli engine (127.0.0.1:17494), one at a time.
make.py <pylib with lameenc> <work dir> <concept dir> effects|music [name,name]
Raw takes stay in the work dir, so a sound can be cut again without making it again. Needs 8 GB of free memory before each sound."""
import sys,json,os,time,struct,array,math,ctypes,urllib.request as u
sys.path.insert(0,sys.argv[1]); import lameenc, numpy as np
work,concept,kind=sys.argv[2:5]; only=sys.argv[5].split(',') if len(sys.argv)>5 else None
A='http://127.0.0.1:17494/api/'; S=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/sounds.json'))[kind]
def call(p,b=None): return json.load(u.urlopen(u.Request(A+p,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json','X-Soundbox':'1'}),timeout=30))
class M(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('l',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in 'tp ap tf af tv av ex'.split()]
def free(): m=M(); m.n=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap/2**30
def raw(name,q,k):
    f=[f'{work}/{name}_{i}.wav' for i in range(k)]
    if all(map(os.path.exists,f)): return f
    if free()<8 and not raw.warm: sys.exit(f'STOP: only {free():.1f} GB of memory free')
    if free()<2.5: sys.exit('STOP: memory is running out')
    b={'model':'audiocpp-stable-audio-3-sfx' if kind=='effects' else 'audiocpp-ace-step','prompt':q['prompt'],'duration_s':q['ask'],'seed':q['seed'],'track_name':name}
    b.update({'variations':k} if kind=='effects' else {'lyrics':'[instrumental]'}); t=time.time(); job=call('generate',b)['job_id']
    while True:
        j=call('jobs/'+job)
        if j['status'] in('done','error','cancelled'): break
        if time.time()-t>900: sys.exit('timeout '+name)
        time.sleep(1)
    if j['status']!='done': sys.exit(f"{name}: {j.get('error')}")
    raw.warm=True; r=[]
    for i,s in enumerate(j['result']['sounds'][:k]):
        d=u.urlopen('http://127.0.0.1:17494'+call('sounds/'+(s if isinstance(s,str) else s['id']))['file'],timeout=60).read(); open(f[i],'wb').write(d); r.append(f[i])
    print(name,round(time.time()-t),'s, free',round(free(),1),'GB',flush=True); return r
try: raw.warm=call('health').get('loaded_model')==('audiocpp-stable-audio-3-sfx' if kind=='effects' else 'audiocpp-ace-step')  # already in memory: the check was made when it was loaded
except OSError: raw.warm=False  # no engine: earlier takes can still be cut again
def read(f):
    b=open(f,'rb').read(); i=b.find(b'fmt '); t,ch,sr,_,_,bits=struct.unpack('<HHIIHH',b[i+8:i+24]); d=b.find(b'data'); r=b[d+8:]
    if bits==24: q=np.frombuffer(r[:len(r)//3*3],dtype='u1').reshape(-1,3).astype('i4'); x=((q[:,0]<<8|q[:,1]<<16|q[:,2]<<24)>>8)/2**23; return x[:len(x)//ch*ch].reshape(-1,ch),sr
    x=np.frombuffer(r[:len(r)//(bits//8)*(bits//8)],dtype={16:'<i2',32:'<f4' if t!=1 else '<i4'}[bits]).astype('f8'); x=x/(1 if bits==32 and t!=1 else 2**(bits-1)); return x[:len(x)//ch*ch].reshape(-1,ch),sr
def mp3(x,sr,f,rate):
    e=lameenc.Encoder(); e.set_bit_rate(rate); e.set_in_sample_rate(sr); e.set_channels(x.shape[1]); e.set_quality(2); e.silence(); open(f,'wb').write(bytes(e.encode((np.clip(x,-1,1)*32767).astype('<i2').tobytes())+e.flush()))
loops={}
for name,q in S.items():
    if only and name not in only: continue
    if kind=='effects':
        best=None
        for f in raw(name,q,2):
            x,sr=read(f); x=x.mean(1,keepdims=True); e=np.abs(x[:,0]); th=e.max()*.06; a=max(0,int(np.argmax(e>th))-int(.004*sr)); y=x[a:a+int(q['keep']*sr)].copy(); n=len(y); fo=int(min(.35*n,.5*sr)); y[-fo:,0]*=np.linspace(1,0,fo)**1.5; y[:32,0]*=np.linspace(0,1,32)
            p=np.abs(y).max(); body=math.sqrt((y**2).mean())/max(p,1e-9); early=(y[:n//2]**2).sum()/max((y**2).sum(),1e-12); score=(n/sr/q['keep'])*(.5+early)*(1 if p>.02 else 0)*(.5+min(body,.3))
            if best is None or score>best[0]: best=(score,y/p*.9,sr,f)
        if best[0]==0: print('SILENT',name); continue
        mp3(best[1],best[2],f'{concept}/ljud/{name}.mp3',56); print(name,'peak .9 rms %.3f'%math.sqrt((best[1]**2).mean()),round(len(best[1])/best[2],2),'s',os.path.basename(best[3]),flush=True)
    else:
        x,sr=read(raw(name,q,1)[0]); e=np.sqrt((x**2).mean(1)); w=int(.05*sr); env=np.convolve(e,np.ones(w)/w,'same'); on=np.where(env>env.max()*.04)[0]; x=x[on[0]:on[-1]].copy()
        g=.12/math.sqrt((x**2).mean()); x*=min(g,.95/np.abs(x).max())
        if q['loop']:  # the end melts into the start, and a little extra on both sides hides the gap that mp3 adds
            c=int(3*sr); t=np.linspace(0,1,c)[:,None]; L=x[:-c].copy(); L[:c]=x[:c]*np.sqrt(t)+x[-c:]*np.sqrt(1-t); m=int(.2*sr); y=np.concatenate([L[-m:],L,L[:m]]); loops[name]=[.2,round(m/sr+len(L)/sr,6)]
        else: y=x; f=int(4*sr); y[-f:]*=np.linspace(1,0,f)[:,None]
        mp3(y,sr,f'{concept}/musik/{name}.mp3',112); print(name,round(len(y)/sr,1),'s rms %.3f'%math.sqrt((y**2).mean()),loops.get(name),flush=True)
