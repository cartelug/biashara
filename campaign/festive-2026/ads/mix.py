# python mix.py <workDir>    music in <workDir>/mus/<track>.audio -> <workDir>/mix/<ad>.wav, cut on the beat, soft sweeps on the cuts, -14 LUFS
import json,os,re,subprocess,sys
import numpy as np
W=sys.argv[1];SR=48000;here=os.path.dirname(os.path.abspath(__file__));os.makedirs(f'{W}/mix',exist_ok=True);rng=np.random.default_rng(7)
def sweep(dur,lo,hi,peak):
    n=int(dur*SR);x=rng.standard_normal((n,2));t=np.linspace(0,1,n);f=lo*(hi/lo)**np.where(t<peak,t/peak,1-(t-peak)/(1-peak)*.6);y=np.zeros((n,2));a=b=np.zeros(2)
    for i in range(n):
        g=min(.9,2*np.sin(np.pi*f[i]/SR));h=x[i]-a-.7*b;b=b+g*h;a=a+g*b;y[i]=b
    e=np.where(t<peak,(t/peak)**2.2,np.exp(-(t-peak)*7));y*=e[:,None];return y/np.abs(y).max()
def thump():
    t=np.arange(int(.7*SR))/SR;y=np.sin(2*np.pi*(52*t+22*(1-np.exp(-t*22))/22*2))*np.exp(-t*6.5);return np.stack([y,y],1)
def lufs(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1];return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
for k,m in json.load(open(os.path.join(here,'music.json'))).items():
    D=m['cuts'][-1]+m['end'];r=subprocess.run(['ffmpeg','-v','error','-ss',str(m['start']),'-t',str(D),'-i',f"{W}/mus/{m['track']}.audio",'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float);x=np.vstack([x,np.zeros((max(0,int(D*SR)-len(x)),2))])[:int(D*SR)];rms=np.sqrt((x**2).mean());c=k[0]=='c'
    n=int(.02*SR);x[:n]*=np.linspace(0,1,n)[:,None];n=int(1.3*SR);x[-n:]*=(np.cos(np.linspace(0,np.pi,n))*.5+.5)[:,None]
    def add(y,at,g):
        i=int(at*SR);j=min(len(x),i+len(y));x[i:j]+=y[:j-i]*g
    for i,t in enumerate(m['cuts']):
        last=i==len(m['cuts'])-1;s=sweep(.62 if last else .46,*((250,2600) if c else (400,5200)),.5);add(s,t-(.31 if last else .23),rms*(1.0 if last else .75))
    add(thump(),m['cuts'][-1],rms*1.1)
    p=f'{W}/mix/{k}.wav';t=f'{W}/mix/{k}.tmp.f32';x.astype(np.float32).tofile(t);I=['-f','f32le','-ar',str(SR),'-ac','2','-i',t]
    g=0
    for _ in range(4):
        subprocess.run(['ffmpeg','-v','error','-y',*I,'-af',f'volume={g}dB,alimiter=limit=0.81:attack=3:release=60:level=false','-c:a','pcm_s16le',p],check=True);L,P=lufs(p)
        if abs(L+14)<.15:break
        g+=-14-L
    os.remove(t);print(k,f'{D:.2f}s',L,'LUFS peak',P,flush=True)
