# python make.py <workDir> <ad>                 -> both sizes of the finished video, with music
# python make.py <workDir> <ad> sound          -> only new music, the pictures stay as they are
# python make.py <workDir> <ad> still 2 7 12    -> single pictures in <workDir>/clean/still/ to look at first
# Clips are in <workDir>/raw4 and <workDir>/raw, music in <workDir>/mus, text pictures come from text.mjs. Needs numpy and opencv.
import json,os,re,subprocess,sys
import numpy as np,cv2
W=sys.argv[1];AD=sys.argv[2];HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'..','..');S=json.load(open(HERE+'/story.json',encoding='utf8'));A=S['ads'][AD];B=S['brand'][AD[0]]
FPS=24000/1001;PW,PH=1080,1480;XF=12                       # cinema speed; picture area; 12 pictures (half a second) to melt from one clip to the next
F=lambda t:round(t*FPS)
SIZE={'9x16':(1920,0,[(800,0),(900,.12),(1000,.34),(1110,.60),(1220,.78),(1340,.87),(1480,.90),(1920,.93)],1230),'4x5':(1350,40,[(530,0),(630,.11),(730,.31),(825,.56),(910,.75),(1015,.86),(1130,.90),(1350,.93)],776)}
LOOK={'':'null','kitchen':'huesaturation=saturation=-0.22:colors=g+y+c:strength=1,eq=contrast=1.07:brightness=-0.045,colorbalance=rm=.025:bm=-.02:rh=.01:bh=-.015','home':'eq=contrast=1.08:saturation=1.08:gamma=1.03','office':'eq=contrast=1.05:saturation=1.04:gamma=1.06,colorbalance=rm=.03:gm=.01:bm=-.04:rh=.02:bh=-.03','skin':'eq=contrast=1.04,colorbalance=rm=.015:gm=-.02:gh=-.015','sun':'eq=contrast=1.09:saturation=1.08:brightness=-0.02','dusk':'eq=contrast=1.08:saturation=1.16','hall':'eq=gamma=1.35:contrast=1.05',
 'school':'eq=contrast=1.07:saturation=1.06:gamma=1.09:brightness=-0.02,colorbalance=rm=.015:bm=-.012'}
def run(*a,**k): return subprocess.run(a,check=True,**k)
def src(c): return next(p for p in(f'{W}/raw4/{c}.mp4',f'{W}/raw/{c}.mp4',f'{W}/raw/{c}.webm')if os.path.exists(p))
def cut(s,n):                                               # one clip, cut to shape, at full quality
    f=src(s['clip']);w,h=map(int,run('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',f,capture_output=True,text=True).stdout.strip().split('x'))
    z=s.get('zoom',1)
    if w>h: ch=round(h/z/2)*2;cw=round(ch*PW/PH/2)*2
    else: cw=round(w/z/2)*2;ch=round(cw*PH/PW/2)*2
    y=round((h-ch)*s.get('y',.5)/2)*2;look=LOOK[s.get('look','')];step=s.get('step',1);ow=PW;move=None
    if 'pan' in s:                                          # cut a wider picture; the camera follows the people, see Clip.get
        tt=s['in']+np.arange(-24,n+24)/FPS*step;p=np.interp(tt,[a for a,_ in s['pan']],[b for _,b in s['pan']])*(w-cw);g=np.exp(-.5*(np.arange(-24,25)/9)**2);p=np.convolve(np.pad(p,24,'edge'),g/g.sum(),'valid')[24:-24]
        x=int(p.min()//2)*2;c2=min(w-x,int(np.ceil((p.max()-x+cw)/2))*2+4);ow=round(c2*PH/ch/2)*2;move=(p-x)*ow/c2;cw=c2
    else: x=round((w-cw)*s.get('x',.5)/2)*2
    k=re.sub(r'[^\w.]+','_',f"{s['clip']}_{s['in']}_{n}_{x}_{y}_{cw}_{step}_{sum(map(ord,look))}");p=f'{W}/clean/shot/{k}.mp4'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True);v=(f"select='not(mod(n,{step}))'," if step>1 else '')+f'crop={cw}:{ch}:{x}:{y},scale={ow}:{PH}:flags=lanczos+accurate_rnd,{look},setpts=N/({FPS})/TB'
        run('ffmpeg','-v','error','-y','-hwaccel','d3d11va','-ss',str(s['in']),'-i',f,'-frames:v',str(n),'-an','-vf',v,'-fps_mode','passthrough','-c:v','libx264','-preset','ultrafast','-crf','7','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p+'.part.mp4');os.replace(p+'.part.mp4',p)
    return p,ow,move
class Clip:                                                 # reads pictures one after the other, or jumps when asked
    def __init__(s,p,n): (s.p,s.w,s.move),s.n,s.k,s.q,s.last=p,n,-1,None,None
    def get(s,k):
        k=min(k,s.n-1)
        if k==s.k: return s.last
        if s.q is None or k!=s.k+1:
            s.close();s.q=subprocess.Popen(['ffmpeg','-v','error']+(['-ss',f'{max(0,(k-.4)/FPS):.4f}']if k else[])+['-i',s.p,'-vf','scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=s.w*PH*3)
        b=s.q.stdout.read(s.w*PH*3)
        if len(b)==s.w*PH*3:
            s.last=np.frombuffer(b,np.uint8).reshape(PH,s.w,3)
            if s.move is not None: s.last=cv2.warpAffine(s.last,np.float32([[1,0,-s.move[k]],[0,1,0]]),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        else: print('clip is short:',os.path.basename(s.p),k)
        s.k=k;return s.last
    def close(s):
        if s.q: s.q.stdout.close();s.q.kill();s.q.wait();s.q=None
class Photo:                                                # a still photo with a very slow, smooth move (from/to: middle x, middle y, zoom)
    def __init__(s,f,n,a,b):
        im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB);h,w=im.shape[:2];g=max(PW/w,PH/h)*max(a[2],b[2]);s.n,s.a,s.b=n,a,b   # first to the size of the closest view, so the move is smooth and nothing shimmers
        s.im=cv2.resize(im,(round(w*g),round(h*g)),interpolation=cv2.INTER_AREA if g<1 else cv2.INTER_LANCZOS4)
    def get(s,k):
        u=k/max(1,s.n-1);h,w=s.im.shape[:2];cx,cy=[s.a[i]+(s.b[i]-s.a[i])*u for i in(0,1)];z=s.a[2]*(s.b[2]/s.a[2])**u;g=max(PW/w,PH/h)*z
        cx=min(max(cx*w,PW/2/g),w-PW/2/g);cy=min(max(cy*h,PH/2/g),h-PH/2/g);return cv2.warpAffine(s.im,np.float32([[g,0,PW/2-cx*g],[0,g,PH/2-cy*g]]),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    def close(s): pass
sh=[];cuts=[]                                               # every clip with its first and last picture number
for sc in A['scenes']:
    n=len(sc['shots']);a,b=sc['t'];at=sc.get('cuts')or[a+(b-a)*i/n for i in range(n)]
    for q,t in zip(sc['shots'],at): cuts.append(F(t));sh.append(q)
E0,N=F(A['end'][0]),F(A['end'][1]);ends=cuts[1:]+[E0];clips=[]
from concurrent.futures import ThreadPoolExecutor as TP
with TP(2) as ex: list(ex.map(lambda z:'photo' in z[0] or cut(z[0],z[2]+XF//2+1-max(0,z[1]-XF//2)),zip(sh,cuts,ends)))
for q,a,b in zip(sh,cuts,ends):
    f0=max(0,a-XF//2);f1=b+XF//2+1
    clips.append((f0,f1,Photo(os.path.join(HERE,'photos',q['photo']),f1-f0,q['from'],q['to']) if 'photo' in q else Clip(cut(q,f1-f0),f1-f0)))
sm=lambda u:u*u*(3-2*u) if 0<u<1 else float(u>=1)
def offset(i):                                              # how far down the 4:5 size looks into the picture (moves smoothly while two clips melt)
    j=max(k for k,a in enumerate(cuts) if i>=a-XF//2 or k==0);v=sh[j].get('y45',40)
    return round(sh[j-1].get('y45',40)*(1-(u:=sm((i-cuts[j]+XF/2)/XF)))+v*u) if j and i<cuts[j]+XF//2 else v
def picture(i):                                             # the film without words, picture number i
    j=max(k for k,a in enumerate(cuts) if i>=a-XF//2 or k==0);p=clips[j][2].get(i-clips[j][0])
    if j and i<cuts[j]+XF//2: p=cv2.addWeighted(clips[j-1][2].get(i-clips[j-1][0]),1-(m:=sm((i-cuts[j]+XF/2)/XF)),p,m,0)
    if j and i==cuts[j]+XF//2: clips[j-1][2].close()
    return p
class Size:
    def __init__(s,f):
        s.f=f;s.H,s.y,stops,s.band=SIZE[f];yy=np.arange(s.H);a=np.interp(yy,[p for p,_ in stops],[v for _,v in stops]);k=np.ones(121)/121;a=np.convolve(np.pad(a,60,'edge'),k,'valid');s.top=int(np.argmax(a>.002))
        d=np.array([int(B['dark'][i:i+2],16) for i in(1,3,5)],float);w=np.round((1-a)*256);s.A=w[s.top:,None,None].astype(np.uint16);s.D=np.round((256-w)[s.top:,None,None]*d).astype(np.uint16)
        s.noise=np.random.default_rng(3).integers(0,256,(s.H+64,PW+64,1),np.uint16);s.mix=(np.clip((yy-1340)/140,0,1)[1340:1480,None,None]).astype(np.float32)
        dr=f'{W}/clean/txt/{AD}_{f}';s.L={}
        for k,(x,y,w_,h_) in json.load(open(dr+'/at.json')).items():
            im=cv2.cvtColor(cv2.imread(f'{dr}/{k}.png',cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA).astype(np.float32);im[:,:,:3]*=im[:,:,3:]/255;s.L[k]=(x,y,cv2.copyMakeBorder(im,0,32,0,0,cv2.BORDER_CONSTANT))
        s.card=np.full((s.H,PW,3),255 if AD[0]=='b' else [int(B['dark'][i:i+2],16) for i in(1,3,5)],np.uint8);s.bc=np.array([int(B['band'][i:i+2],16) for i in(1,3,5)],float)
    def base(s,p,i):                                        # picture + soft dark fade for the words
        if s.H==1920:
            o=np.empty((1920,PW,3),np.uint8);o[:PH]=p;e=cv2.GaussianBlur(cv2.resize(p[PH-540:],(27,14),interpolation=cv2.INTER_AREA)[::-1],(0,0),2.2);e=cv2.resize(e,(PW,580),interpolation=cv2.INTER_CUBIC);o[1480:]=e[140:]
            o[1340:1480]=(p[1340:1480]*(1-s.mix)+e[:140]*s.mix).astype(np.uint8)
        else: y=offset(i);o=p[y:y+s.H].copy()
        r=np.random.default_rng(i).integers(0,64,2);o[s.top:]=((o[s.top:].astype(np.uint16)*s.A+s.D+s.noise[s.top+r[0]:s.H+r[0],r[1]:PW+r[1]])>>8).astype(np.uint8);return o
    def put(s,o,k,a,dy=0):
        if a<=.002 or k not in s.L: return
        x,y,im=s.L[k]
        if dy>.01: im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,dy]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_LINEAR)
        h=min(im.shape[0],s.H-y);im=im[:h];r=o[y:y+h,x:x+im.shape[1]];r[:]=np.clip(r*(1-im[:,:,3:]*(a/255))+im[:,:,:3]*a+.5,0,255).astype(np.uint8)
    def frame(s,p,i):
        t=i/FPS;TE=A['end'][0]
        if p is not None:
            o=s.base(p,i)
            for n,sc in enumerate(A['scenes']):
                a,b=sc['t']
                if not a-.1<t<b+.1: continue
                q=1-min(1,max(0,(t-(b-.36))/.32))**2 if t>b-.36 else 1
                for m,k in enumerate(('a','b')):
                    d=t-a-.08-m*.12;first=n==0;v=1 if first else 1-(1-min(1,max(0,d/.6)))**3;s.put(o,f's{n}{k}',v*max(0,q),0 if first else 26*(1-min(1,max(0,d/1.0)))**4)
            s.put(o,'foot',1-min(1,max(0,(t-TE+.36)/.3)))
        if i<E0-XF//2: return o
        if t-TE>2.2 and hasattr(s,'still'): return s.still    # nothing moves any more on the last screen
        m=sm((i-E0+XF/2)/XF);c=s.card.copy();d=max(0,t-TE+.1);yb=s.H-(s.H-s.band)*(1-(1-min(1,d/1.0))**4)
        if p is not None and m<1: c=cv2.addWeighted(o,1-m,c,m,0)
        y=int(np.ceil(yb))
        if y<=s.H: c[y:]=s.bc; 
        if y-yb>0 and y>0: c[y-1]=(c[y-1]*(1-(y-yb))+s.bc*(y-yb)).astype(np.uint8)
        for m,k in enumerate(('elogo','eline','ecall','emore','esmall')):
            d=t-TE-.22-m*.16;s.put(c,k,1-(1-min(1,max(0,d/.6)))**3,24*(1-min(1,max(0,d/1.0)))**4)
        if t-TE>2.2: s.still=c
        return c
def sound():                                                # music only: soft start, level changes, long soft end, then the normal loudness for phones
    M=A['music'];D=N/FPS;SR=48000;n=round(D*SR);t=np.arange(n)/SR
    def part(at,dur):
        y=np.frombuffer(run('ffmpeg','-v','error','-ss',f'{at:.4f}','-t',f'{dur:.4f}','-i',next(p for p in(f"{W}/mus/{M['id']}.audio",f"{W}/mus/{M['id']}.mp3")if os.path.exists(p)),'-ac','2','-ar',str(SR),'-f','f32le','-',capture_output=True).stdout,np.float32).reshape(-1,2).astype(float);return np.vstack([y,np.zeros((n,2))])[:n]
    db=lambda t:10**(np.interp(t,[a for a,_ in M['gain']],[b for _,b in M['gain']])/20)[:,None] if M.get('gain') else 1.
    if 'join' in M:                                         # [time in the ad, time in the song]: the song moves to its real ending on the beat
        j,b=M['join'];x=part(M['start'],j+.5)*db(np.minimum(t,j-.05))*np.cos(np.clip((t-j+.02)/.32,0,1)*np.pi/2)[:,None]
        y=part(b-.05,D-j+.05);k=round((j-.05)*SR);z=np.zeros_like(x);z[k:]=y[:n-k];x=x+z*db(np.maximum(t,j))*np.sin(np.clip((t-j+.05)/.03,0,1)*np.pi/2)[:,None]
    else: x=part(M['start'],D+.1)*db(t)
    fo=M.get('fade',.8 if 'join' in M else 3.2);x*=np.clip(t/.03 if M['start'] else t/.12,0,1)[:,None];x*=(np.sin(np.clip((D-t)/fo,0,1)*np.pi/2)**1.6)[:,None]
    os.makedirs(f'{W}/clean/sound',exist_ok=True);r=f'{W}/clean/sound/{AD}.f32';o=f'{W}/clean/sound/{AD}.wav';x.astype(np.float32).tofile(r);v=0
    for _ in range(6):
        run('ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',r,'-af',f'volume={v:.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false','-c:a','pcm_s16le',o)
        L=float(re.search(r'I:\s+(-?[\d.]+)',run('ffmpeg','-hide_banner','-i',o,'-af','ebur128','-f','null','-',capture_output=True,text=True).stderr.split('Summary')[1])[1])
        if abs(L+14)<.15: break
        v+=-14-L
    print('sound',L,'LUFS, gain',round(v,1));return o
Z={f:Size(f) for f in SIZE}
if len(sys.argv)>3 and sys.argv[3]=='still':
    os.makedirs(f'{W}/clean/still',exist_ok=True)
    for t in map(float,sys.argv[4:]):
        i=min(N-1,F(t));p=picture(i) if i<E0+XF//2 else None
        for f,z in Z.items(): cv2.imwrite(f'{W}/clean/still/{AD}_{f}_{t:05.2f}.png',cv2.cvtColor(z.frame(p,i),cv2.COLOR_RGB2BGR))
    sys.exit()
wav=sound();enc={}
if sys.argv[3:]==['sound']:
    for f in Z: o=os.path.join(OUT,f"{A['file']}-{f}.mp4");run('ffmpeg','-v','error','-y','-i',o,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o+'.new.mp4');os.replace(o+'.new.mp4',o)
    sys.exit()
for f,z in Z.items():
    o=os.path.join(OUT,f"{A['file']}-{f}.mp4");enc[f]=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{PW}x{z.H}','-r','24000/1001','-i','-','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','2500k','-bufsize','6000k','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
with TP(2) as ex:                                            # both sizes at the same time
    for i in range(N):
        p=picture(i) if i<E0+XF//2 else None
        list(ex.map(lambda q:enc[q[0]].stdin.write(q[1].frame(p,i).data),Z.items()))
for f,e in enc.items(): e.stdin.close();assert e.wait()==0;o=os.path.join(OUT,f"{A['file']}-{f}.mp4");print(os.path.basename(o),round(os.path.getsize(o)/1e6,2),'MB',round(N/FPS,2),'s')
