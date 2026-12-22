// node comp.mjs <framesDir> <workDir> <film> [9x16|4x5] [--still t out.jpg]   grades the plates, sets the titles, encodes with the score
import{createRequire}from'node:module';import http from'node:http';import fs from'node:fs';import path from'node:path';import{spawn,execFileSync}from'node:child_process';import{fileURLToPath}from'node:url';
const{chromium}=createRequire(import.meta.url)('playwright');const here=path.dirname(fileURLToPath(import.meta.url)),root=path.join(here,'..');
const[fr,work,k,f='9x16',flag,...st]=process.argv.slice(2),h=f==='9x16'?1920:1350;fs.mkdirSync(path.join(work,'g'),{recursive:true});
for(const i of[1,2,3]){const d=path.join(work,'g',`${k}-${i}`);if(fs.existsSync(d)&&fs.readdirSync(d).length)continue;fs.mkdirSync(d,{recursive:true}); // 15 -> 30 fps, upscale, bloom, gentle contrast
 execFileSync('ffmpeg',['-v','error','-y','-framerate','15','-i',path.join(fr,`${k}-${i}_%04d.jpg`),'-filter_complex',"[0]minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=4,scale=1080:1920:flags=lanczos,unsharp=5:5:.55,format=gbrp,split[a][b];[b]scale=540:960,colorlevels=rimin=.62:gimin=.62:bimin=.62,gblur=sigma=16,scale=1080:1920[c];[a][c]blend=all_mode=screen:all_opacity=.75,eq=saturation=1.12:gamma=1.06,format=yuvj444p",'-q:v','2',path.join(d,'%04d.jpg')],{stdio:'inherit'})}
const mt={'.html':'text/html','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),p=u.startsWith('/g/')?path.join(work,u):path.join(root,u);fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':mt[path.extname(p)]||'text/plain'});r.end(d)})}).listen(0);
const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:h}});p.on('pageerror',e=>console.error(e.message));p.on('console',m=>console.log(m.text()));
await p.goto(`http://localhost:${srv.address().port}/film/titles.html?k=${k}&f=${f}`);await p.waitForFunction(()=>window.READY);const D=await p.evaluate(()=>window.DUR);
if(flag==='--still'){for(let i=0;i<st.length;i+=2){await p.evaluate(t=>window.seek(t),+st[i]);await p.screenshot({path:st[i+1],type:'jpeg',quality:88})}}
else{const B={b:'biashara',c:'caretaker'}[k[0]],O={xmas:'1-christmas',box:'2-boxing-day',ny:'3-new-year'}[k.slice(2)],out=path.join(root,B,O,`${B}-${O.slice(2)}-film-${f}.mp4`);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-i',path.join(here,'audio',k+'.wav'),'-map','0:v','-map','1:a','-vf','noise=alls=5:allf=t,scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','19','-preset','medium','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-t',D,'-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<Math.round(D*30);i++){await p.evaluate(t=>window.seek(t),i/30);if(!ff.stdin.write(await p.screenshot({type:'jpeg',quality:94})))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));console.log('done',path.basename(out))}
await br.close();srv.close();
