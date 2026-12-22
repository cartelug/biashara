// node ad.mjs <workDir> <ad> <9x16|4x5> [--still t out.jpg ...]    clips are frame folders in <workDir>/c/<name>/0001.jpg at 30 fps
import{createRequire}from'node:module';import http from'node:http';import fs from'node:fs';import path from'node:path';import{spawn}from'node:child_process';import{fileURLToPath}from'node:url';
const{chromium}=createRequire(import.meta.url)('playwright');const here=path.dirname(fileURLToPath(import.meta.url)),root=path.join(here,'..');const[work,k,f,flag,...st]=process.argv.slice(2),h=f==='9x16'?1920:1350;
const mt={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),p=u.startsWith('/c/')?path.join(work,u):path.join(root,u);fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':mt[path.extname(p)]||'text/plain'});r.end(d)})}).listen(0);
const mu=JSON.parse(fs.existsSync(path.join(here,'music.json'))?fs.readFileSync(path.join(here,'music.json')):'{}')[k]||{cuts:[2.4,4.8,7.2,9.6,12],end:4.2};
const br=await chromium.launch(process.env.PW_CHANNEL?{channel:process.env.PW_CHANNEL}:{}),p=await br.newPage({viewport:{width:1080,height:h}});p.on('pageerror',e=>console.error(e.message));p.on('console',m=>/missing/.test(m.text())&&console.log(m.text()));
await p.goto(`http://localhost:${srv.address().port}/ads/ad.html?k=${k}&f=${f}&cuts=${mu.cuts}&end=${mu.end}`);await p.waitForFunction(()=>window.READY);const D=await p.evaluate(()=>window.DUR);
if(flag==='--still'){for(let i=0;i<st.length;i+=2){await p.evaluate(t=>window.seek(t),+st[i]);await p.screenshot({path:st[i+1],type:'jpeg',quality:88})}}
else{const B={b:'biashara',c:'caretaker'}[k[0]],O={xmas:'1-christmas',box:'2-boxing-day',ny:'3-new-year'}[k.slice(2)],out=path.join(root,B,O,`${B}-${O.slice(2)}-ad-${f}.mp4`);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-i',path.join(work,'mix',k+'.wav'),'-map','0:v','-map','1:a','-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','21','-preset','medium','-ar','48000','-c:a','aac','-b:a','192k','-t',D,'-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<Math.round(D*30);i++){await p.evaluate(t=>window.seek(t),i/30);if(!ff.stdin.write(await p.screenshot({type:'jpeg',quality:93})))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));console.log('done',path.basename(out))}
await br.close();srv.close();
