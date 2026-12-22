# python check.py <workDir> <ad>...    checks finished videos: size, length, picture speed, loudness, stuck or black pictures, reading time, facts and how clear the text is
import json,os,re,subprocess,sys,collections
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as TP
sys.stdout.reconfigure(encoding='utf8')
W=sys.argv[1];HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..','..');S=json.load(open(HERE+'/story.json',encoding='utf8'));bad=[]
def say(ok,*a):
    print('  ok  ' if ok else '  BAD ',*a)
    if not ok: bad.append(' '.join(map(str,a)))
FACT={'b':['+256 702 634 848','Conrad Plaza, Plot 24/25 Entebbe Road, Kampala','Monday to Friday, 8:00 am to 4:00 pm','biasharafinance.com','All loans are subject to assessment and approval.'],'c':['+256 772 634 848','+256 780 424 498','Conrad Plaza, 2nd Floor, Kampala','ctaker10@gmail.com']}
def ff(*a): return subprocess.run(['ffmpeg','-hide_banner','-nostats',*a,'-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='replace').stderr
def lum(x):
    x=x/255.;x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);return x@np.array([.2126,.7152,.0722])
def words(ad):
    A=S['ads'][ad];k=ad[0];B=S['brand'][k];print(ad)
    for s in A['scenes']:                                    # 1.2 s + a third of a second for every word, fully on screen (one picture, 0.05 s, may be missing)
        a,b=s['t'];tx=[s['greet']] if s.get('greet') else s.get('big',[]);n=len((' '.join(tx)+' '+s.get('sub','')).split());first=a==0;vis=(b-.36)-(0 if first else a+.08+(.12 if s.get('sub') else 0)+.3);need=1.2+.33*n
        say(vis>=need-.05,f'"{" ".join(tx)}{" / "+s["sub"] if s.get("sub") else ""}" readable for {vis:.2f} s, needs {need:.2f} s')
    E={**B['end'],**A.get('endText',{})};all_=' | '.join([B['footer'][x] for x in('label','phone','place')]+[E['line'],E.get('label',''),E['phone'],E.get('phone2','')]+E['more']+[E.get('small','')])
    for f in FACT[k]: say(f in all_,'fact:',f)
    say(A['end'][1]-A['end'][0]>=6.5,f'last screen stays {A["end"][1]-A["end"][0]:.1f} s')
def calm(p,h):                                               # sudden light: one picture that is much brighter or darker than the pictures around it, or a hard jump
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'crop=1080:{min(1100,h-300)}:0:0,scale=96:96:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    F=np.frombuffer(r,np.uint8).reshape(-1,96,96).astype(np.float32);m=F.mean((1,2));s=np.abs(m[1:-1]-(m[:-2]+m[2:])/2);d=np.abs(np.diff(F,axis=0)).mean((1,2));t=1001/24000
    j=[i for i in range(3,len(d)-3) if d[i]>6 and d[i]>4*np.median(np.r_[d[i-3:i],d[i+1:i+4]])+2]
    return float(s.max()),sorted({round(float((i+1)*t),1) for i in list(np.where(s>10)[0])+j})
def film(ad,f):
    p=os.path.join(ROOT,f"{S['ads'][ad]['file']}-{f}.mp4");j=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt,color_space,sample_rate,nb_frames','-of','json',p],capture_output=True,text=True).stdout);v,a=j['streams'][:2];D=float(j['format']['duration']);out=[]
    out.append((int(j['format']['size'])<10e6,f"{os.path.basename(p)} {int(j['format']['size'])/1e6:.1f} MB, {D:.1f} s, {v['width']}x{v['height']}, {v['r_frame_rate']} pictures a second, {v['pix_fmt']} {v.get('color_space')}, sound {a['codec_name']} {a['sample_rate']}"))
    out.append((D<30.05 and [v['width'],v['height']]==[1080,{'9x16':1920,'4x5':1350}[f]],'length and shape'))
    te=S['ads'][ad]['end'][0];e=ff('-i',p,'-filter_complex',f"[0:v]scale=270:-2,split[a][b];[a]trim=0:{te-.3},freezedetect=n=0.0004:d=0.12[x];[b]blackdetect=d=0.04:pix_th=0.06:pic_th=0.97[y];[x]nullsink;[0:a]ebur128=peak=true[z]",'-map','[y]','-map','[z]')
    fr=re.findall(r'freeze_start: ([\d.]+)',e);bl=re.findall(r'black_start:([\d.]+)',e);q=e.split('Summary')[-1];L=float(re.search(r'I:\s+(-?[\d.]+)',q)[1]);P=float(re.search(r'Peak:\s+(-?[\d.]+)',q)[1])
    mx,at_=calm(p,v['height']);out.append((not at_,f'no sudden flash or jump (largest light change {mx:.1f}) {at_ or ""}'));out.append((not fr,f'no stuck pictures {fr or ""}'));out.append((not bl,f'no black pictures {bl or ""}'));out.append((abs(L+14)<=.6 and P<=-.9,f'loudness {L} LUFS, highest point {P} dB'))
    A=S['ads'][ad];at=json.load(open(f'{W}/clean/txt/{ad}_{f}/at.json'));dr=f'{W}/clean/txt/{ad}_{f}';H=v['height'];tm=sorted({round(t,2) for s in A['scenes'] for t in np.linspace(s['t'][0]+(.1 if s['t'][0]==0 else 1),s['t'][1]-.5,4)});res={}
    for t in tm:                                             # clear text: white letters against the picture right behind and around them
        b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',p,'-frames:v','1','-vf','scale=in_color_matrix=bt709,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
        if len(b)<H*3240: continue
        im=np.frombuffer(b,np.uint8).reshape(H,1080,3);n=next(i for i,s in enumerate(A['scenes']) if s['t'][0]<=t<s['t'][1])
        for id_ in(f's{n}a',f's{n}b','foot'):
            if id_ not in at: continue
            x,y,w,h=at[id_];m=cv2.imread(f'{dr}/{id_}.png',cv2.IMREAD_UNCHANGED)[:,:,3];m=m[:min(h,H-y)]
            if id_=='foot': m=m.copy();m[:,:210]=0
            near=cv2.dilate((m>40).astype(np.uint8),np.ones((13,13)))-cv2.dilate((m>4).astype(np.uint8),np.ones((5,5)));px=im[y:y+m.shape[0],x:x+m.shape[1]][near>0]
            if len(px): c=1.05/(np.percentile(lum(px.astype(float)),97)+.05);res[id_]=min(res.get(id_,99),c)
    out.append((all(c>=(3 if k.endswith('a') else 4.5) for k,c in res.items()),'text against picture (4.5 is the normal rule, 3 for big text): '+', '.join(f'{k} {c:.1f}' for k,c in sorted(res.items()))));return out
for ad in sys.argv[2:]: words(ad)
J=[(ad,f) for ad in sys.argv[2:] for f in('9x16','4x5') if os.path.exists(os.path.join(ROOT,f"{S['ads'][ad]['file']}-{f}.mp4"))]
with TP(2) as ex:
    for (ad,f),r in zip(J,ex.map(lambda z:film(*z),J)):
        for ok,m in r: say(ok,m)
print('ALL GOOD' if not bad else f'{len(bad)} THINGS TO FIX:\n  '+'\n  '.join(bad))
