// node posters.mjs <outFolder or -> [poster] [shape]    six posters: a picture for the feed, a story, and an A4 print PDF with 3 mm bleed.  "-" writes the finished files
import{createRequire}from'node:module';import http from'node:http';import fs from'node:fs';import path from'node:path';import{fileURLToPath}from'node:url';
const{chromium}=createRequire(import.meta.url)('playwright'),here=path.dirname(fileURLToPath(import.meta.url)),root=path.join(here,'../..'),[out='-',only='',shape='']=process.argv.slice(2),test=out!=='-';
const mt={'.html':'text/html','.json':'application/json','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{const p=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':mt[path.extname(p)]||'text/plain'});r.end(d)})}).listen(0);
const D=JSON.parse(fs.readFileSync(path.join(here,'posters.json'),'utf8')).posters,S={a4:[817,1146],post:[1080,1350],story:[1080,1920]},jobs=[],br=await chromium.launch({channel:process.env.PW_CHANNEL||'chrome'});
for(const k in D)for(const f in S)if(k.includes(only)&&f.includes(shape))jobs.push(async()=>{
 const p=await br.newPage({viewport:{width:S[f][0],height:S[f][1]},deviceScaleFactor:test&&f==='a4'?1.5:1});p.on('pageerror',e=>console.error(k,f,e.message));
 await p.goto(`http://localhost:${srv.address().port}/ads/clean/posters.html?k=${k}&f=${f}`);await p.waitForFunction(()=>window.READY);
 const r=await p.evaluate(()=>{const P=document.getElementById('p').getBoundingClientRect(),bad=[];for(const n of document.querySelectorAll('h1,b,span,li,p,small,.band div')){const q=n.getBoundingClientRect();if(q.width&&(q.right>P.right-40||n.scrollWidth>n.clientWidth+2&&getComputedStyle(n).display!=='inline'))bad.push(n.textContent.slice(0,30))}
  return{photo:Math.round(document.querySelector('.photo').getBoundingClientRect().height),bottom:Math.round(document.querySelector('.band').getBoundingClientRect().bottom-P.bottom),min:Math.min(...[...document.querySelectorAll('h1,b,span,li,p,small,.band div,.qr')].map(n=>parseFloat(getComputedStyle(n).fontSize))),bad}});console.log(k,f,JSON.stringify(r));
 const B=k[0]==='b'?'biashara':'caretaker',dir=test?out:path.join(root,B,'posters');fs.mkdirSync(dir,{recursive:true});const n=path.join(dir,test?`${k}-${f}`:`${B}-${D[k].file}-${f==='a4'?'A4-print':f}`);
 if(f==='a4'&&!test)await p.pdf({path:n+'.pdf',printBackground:true,preferCSSPageSize:true,pageRanges:'1'});else await p.locator('#p').screenshot({path:n+'.jpg',type:'jpeg',quality:94});await p.close()});
await Promise.all([1,2].map(async()=>{while(jobs.length)await jobs.shift()()}));await br.close();srv.close();
