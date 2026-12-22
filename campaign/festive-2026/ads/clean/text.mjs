// node text.mjs <workDir> <ad>...   makes every line of text as a clear picture (no background) in <workDir>/clean/txt/<ad>_<size>/
import{createRequire}from'node:module';import fs from'node:fs';import path from'node:path';import{fileURLToPath,pathToFileURL}from'node:url';
const{chromium}=createRequire(import.meta.url)('playwright');const here=path.dirname(fileURLToPath(import.meta.url));const[work,...ads]=process.argv.slice(2);
const S=JSON.parse(fs.readFileSync(path.join(here,'story.json'),'utf8'));const b=await chromium.launch({channel:process.env.PW_CHANNEL||'chrome'});
// where things stand: bottom of the message, middle of the footer, and the last screen (top of each part)
const P={'9x16':{h:1920,msg:1352,foot:1506,logo:[262,322],line:752,call:876,more:1300,small:1540},'4x5':{h:1350,msg:1056,foot:1204,logo:[86,240],line:438,call:544,more:880,small:1154}};
const e=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');const pg=await b.newPage({viewport:{width:1080,height:1920}});
await Promise.all(['x']);for(const ad of ads)for(const[f,p]of Object.entries(P)){
 const A=S.ads[ad],k=ad[0],B=S.brand[k],E={...B.end,...A.endText},dir=path.join(work,'clean/txt',`${ad}_${f}`);fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 await pg.goto(pathToFileURL(path.join(here,'text.html')).href);
 const h=[];A.scenes.forEach((s,i)=>{const v=[];if(s.greet)v.push(`<div class="a greet" id="s${i}a">${e(s.greet)}</div>`);if(s.big)v.push(`<div class="a big" id="s${i}a">${s.big.map(e).join('<br>')}</div>`);if(s.sub)v.push(`<div class="a sub" id="s${i}b">${e(s.sub)}</div>`);h.push(`<div class="grp" data-b="${p.msg}">${v.join('')}</div>`)});
 h.push(`<div class="a foot" id="foot" data-mid="${p.foot}"><img src="logo/${B.logo}-on-dark.png"><div><span>${e(B.footer.label)}</span><b>${e(B.footer.phone)}</b><span>${e(B.footer.place)}</span></div></div>`);
 h.push(`<div class="a m end" id="elogo" style="top:${p.logo[0]}px"><img src="logo/${B.logo}-on-${k==='b'?'light':'dark'}.png" style="width:${k==='b'?p.logo[1]:Math.round(p.logo[1]*1.45)}px"></div><div class="a m end line" id="eline" style="top:${p.line}px">${e(E.line)}</div><div class="a m end call" id="ecall" style="top:${p.call}px">${E.label?`<span>${e(E.label)}</span>`:''}<b>${e(E.phone)}</b>${E.phone2?`<i>${e(E.phone2)}</i>`:''}</div><div class="a m onband more" id="emore" style="top:${p.more}px">${E.more.map(e).join('<br>')}</div>${E.small?`<div class="a m onband small" id="esmall" style="top:${p.small}px">${e(E.small)}</div>`:''}`);
 await pg.evaluate(async([h,H,c])=>{const s=document.getElementById('s');s.style.height=H+'px';s.className=c;s.innerHTML=h;await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));
  for(const g of document.querySelectorAll('.grp')){let y=+g.dataset.b;for(const n of[...g.children].reverse()){y-=n.offsetHeight;n.style.top=y+'px';y-=n.classList.contains('sub')?2:0}}
  const f=document.getElementById('foot');f.style.top=Math.round(+f.dataset.mid-f.offsetHeight/2)+'px'},[h.join(''),p.h,`${k} ${f==='4x5'?'f45':'f916'}`]);
 const ids=await pg.evaluate(()=>[...document.querySelectorAll('[id]')].filter(n=>n.id!=='s').map(n=>n.id)),out={};
 for(const id of ids){const r=await pg.evaluate(id=>{for(const n of document.querySelectorAll('.a'))n.style.visibility=n.id===id?'visible':'hidden';let q=document.getElementById(id),r=q.getBoundingClientRect();let L=1e4,R=0;const w=document.createTreeWalker(q,4);while(w.nextNode()){const x=document.createRange();x.selectNodeContents(w.currentNode);const t=x.getBoundingClientRect();if(t.width){L=Math.min(L,t.left);R=Math.max(R,t.right)}}return[Math.min(r.left,L),r.top,Math.max(r.right,R),r.bottom,Math.min(L,1080),R]},id);
  const x0=Math.max(0,Math.floor(r[0]-4)),y0=Math.floor(r[1]-4),x1=Math.min(1080,Math.ceil(r[2]+4)),y1=Math.ceil(r[3]+4);await pg.screenshot({path:path.join(dir,id+'.png'),omitBackground:true,clip:{x:x0,y:y0,width:x1-x0,height:y1-y0}});out[id]=[x0,y0,x1-x0,y1-y0];
  if(r[4]<1080&&(r[4]<60||r[5]>1020))console.log('WIDE',ad,f,id,Math.round(r[4]),Math.round(r[5]))}
 fs.writeFileSync(path.join(dir,'at.json'),JSON.stringify(out));console.log(ad,f,Object.entries(out).map(([k,v])=>k+':'+v).join(' '))}
await b.close();
