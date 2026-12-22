// One composition, every format. ?brand=b|c &occ=xmas|box|ny &fmt=post|square|story|wide|a4|flyer &video=1
import { CONTENT } from './content.js';
const q = new URLSearchParams(location.search);
const brand = q.get('brand') || 'b', occ = q.get('occ') || 'xmas', fmt = q.get('fmt') || 'post', video = q.has('video');
const C = CONTENT[brand], K = C[occ];
const F = { // page size, unit, padding top/x/bottom, headline size
  post:  { w: 1080, h: 1350, pt: 7, px: 7, pb: 6.5 },
  square:{ w: 1080, h: 1080, pt: 6, px: 7, pb: 5.5 },
  story: { w: 1080, h: 1920, pt: 17, px: 7, pb: 22 },
  wide:  { w: 1920, h: 1080, pt: 8, px: 9, pb: 8 },
  a4:    { w: 216, h: 303, mm: 1, pt: 8.5, px: 8.5, pb: 8.5 },   // 210x297 + 3 mm bleed each side
  flyer: { w: 154, h: 216, mm: 1, pt: 8, px: 8.5, pb: 8 },       // 148x210 + 3 mm bleed each side
}[fmt];
const unit = F.mm ? 'mm' : 'px', short = Math.min(F.w, F.h), U = short / 100;
const WU = F.w / U, HU = fmt === 'flyer' ? 54 : F.h / U; // flyer art lives in the top band
const hs = { b: { xmas: 15.6, box: 14.2, ny: 15.6 }, c: { xmas: 10.6, box: 11.4, ny: 11.6 } }[brand][occ] * (fmt === 'square' ? .82 : fmt === 'wide' ? .92 : F.mm ? .97 : 1);
const stage = document.getElementById('stage');
stage.className = `${brand} ${occ} ${fmt}`;
for (const [k, v] of Object.entries({ '--w': F.w + unit, '--h': F.h + unit, '--u': U + unit, '--pt': F.pt * U + unit, '--px': F.px * U + unit, '--pb': F.pb * U + unit, '--hs': hs, '--ms': brand === 'b' ? 12 : 9.6 })) stage.style.setProperty(k, v);
const A = brand === 'b' ? 'assets/b/' : 'assets/c/';

// ---------------------------------------------------------------- art
const star = (cx, cy, R, r) => { let s = ''; for (let i = 0; i <= 5; i++) { const a = -Math.PI / 2 + i * 4 * Math.PI / 5; s += `L ${cx + R * Math.cos(a)} ${cy + R * Math.sin(a)} `; } return s; };
const THREAD = {
  xmas: { vb: [1000, 1200], w: 25, d: `M -1400 1090 C -700 1000 60 1190 420 1150 C 530 1135 520 1060 480 1010 C 440 965 150 1040 110 960 C 75 880 830 985 890 890 C 935 805 230 890 200 800 C 175 720 750 800 790 710 C 820 635 300 705 285 625 C 270 555 670 620 695 540 C 715 470 370 530 365 460 C 360 395 600 440 610 370 C 616 315 500 330 500 250 ${star(500, 130, 105)}`,
    balls: [[128, 1040, 27], [872, 975, 27], [215, 880, 24], [772, 795, 24], [300, 702, 21], [680, 625, 21], [380, 535, 18]] },
  box: { vb: [1000, 1000], w: 27, d: 'M -1400 860 C -800 960 -200 940 200 940 L 800 940 L 800 500 L 870 500 L 870 370 L 130 370 L 130 500 L 800 500 L 200 500 L 200 940 L 500 940 L 500 370 C 420 330 190 330 170 200 C 155 70 400 60 500 370 C 600 60 845 70 830 200 C 810 330 580 330 500 370 C 560 420 700 260 1000 250 C 1500 235 1900 330 2400 200', balls: [] },
  ny: { vb: [1400, 600], w: 30, d: 'M -1200 330 C -700 520 -120 460 70 230 C 110 70 320 80 310 230 C 300 340 150 430 80 500 C 170 450 260 505 330 510 C 400 515 440 512 500 510 C 590 505 640 420 640 300 C 640 170 590 95 510 95 C 430 95 385 180 385 300 C 385 430 430 510 510 510 C 640 510 690 380 735 230 C 775 70 985 80 975 230 C 965 340 815 430 745 500 C 830 450 920 520 990 480 C 1050 440 1040 260 1065 130 C 1140 165 1240 140 1340 110 C 1250 230 1185 370 1180 480 C 1178 560 1300 560 1500 520 C 1900 440 2300 520 2700 380', balls: [] },
};
// where copy sits beside the art, the thread enters from the other side so it never crosses the words
if (['wide', 'flyer', 'square'].includes(fmt)) THREAD.xmas.d = THREAD.xmas.d.replace('M -1400 1090 C -700 1000 60 1190 420 1150', 'M 2600 1010 C 1900 1080 1000 1215 640 1175');
if (['wide', 'flyer'].includes(fmt)) {
  THREAD.box.d = THREAD.box.d.replace(/^M.*?500 370 C/, 'M 2600 860 C 1900 990 1200 940 800 940 L 200 940 L 200 500 L 130 500 L 130 370 L 870 370 L 870 500 L 200 500 L 800 500 L 800 940 L 500 940 L 500 370 C');
  THREAD.ny.d = THREAD.ny.d.replace('M -1200 330 C -700 520 -120 460 70 230', 'M -260 -1300 C -300 -500 -80 420 70 230');
}
const artBox = { // left, top, width in u
  b: { xmas: { post: [42, 5, 49], square: [50, 4, 44], story: [27, 27, 58], wide: [102, 4, 68], a4: [39, 9, 53], flyer: [57, 5, 36] },
       box:  { post: [38, 11, 52], square: [50, 8, 42], story: [18, 32, 62], wide: [100, 14, 66], a4: [33, 16, 58], flyer: [57, 8, 36] },
       ny:   { post: [7, 26, 86], square: [18, 16, 70], story: [7, 48, 86], wide: [86, 28, 84], a4: [8, 36, 84], flyer: [44, 12, 48] } },
}[brand]?.[occ]?.[fmt];
function thread(cls = '') {
  const a = THREAD[occ], [x, y, w] = artBox, h = w * a.vb[1] / a.vb[0], off = a.w * .34;
  const ball = a.balls.map(([bx, by, r], i) => `<g class="ball" data-x="${bx}" data-y="${by}"><circle cx="${bx}" cy="${by}" r="${r}" fill="${i % 2 ? '#18191c' : '#fcfbf8'}"/></g>`).join('');
  return `<svg class="art ${cls}" style="left:${x * U}${unit};top:${y * U}${unit};width:${w * U}${unit};height:${h * U}${unit}" viewBox="0 0 ${a.vb.join(' ')}">
    ${ball}<g fill="none" stroke-width="${a.w}" stroke-linecap="round" stroke-linejoin="round"><path class="th" d="${a.d}" stroke="var(--edge)" transform="translate(0 ${off})"/><path class="th" d="${a.d}" stroke="var(--thread)"/></g></svg>`;
}
const full = (inner) => `<svg class="art" style="inset:0;width:100%;height:100%" viewBox="0 0 ${WU} ${HU}">${inner}</svg>`;
const photo = (src, pos, st = '') => `<div class="photo" style="inset:0;background-image:url(${A + src});background-position:${pos};${st}"></div>`;
const goldDef = `<defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e0c68a"/><stop offset="1" stop-color="#9c8442"/></linearGradient>
 <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9c8442"/><stop offset="1" stop-color="#6d5a2d"/></linearGradient></defs>`;
function facetStar(x, y, R) { // four-point star cut in facets like the shield
  const k = R * .17, P = [[0, -R * 1.25], [k, -k], [R * .8, 0], [k, k], [0, R * 1.6], [-k, k], [-R * .8, 0], [-k, -k]];
  return `<g class="cstar" transform="translate(${x} ${y})"><g class="cs">${P.map((p, i) => { const n = P[(i + 1) % 8]; return `<polygon points="0,0 ${p} ${n}" fill="url(#${i % 2 ? 'g2' : 'g1'})"/>`; }).join('')}</g></g>`;
}
function caretakerArt() {
  if (occ === 'xmas') {
    const S = { post: [27, 34, 13], square: [22, 27, 10], story: [27, 56, 14], wide: [104, 26, 13], a4: [27, 38, 13], flyer: [46, 13, 6] }[fmt];
    const P = { post: ['left:38%;right:-8%;top:0;bottom:16%', '50% 0%'], square: ['left:46%;right:-4%;top:0;bottom:0', '50% 4%'], story: ['left:18%;right:-18%;top:0;bottom:26%', '50% 0%'], wide: ['left:56%;right:0;top:0;bottom:0', '50% 8%'], a4: ['left:36%;right:-8%;top:0;bottom:18%', '50% 0%'], flyer: ['left:52%;right:0;top:0;bottom:0', '50% 4%'] }[fmt];
    const g = '#0a0e0b';
    const v = fmt === 'wide' || fmt === 'flyer' || fmt === 'square' ? `linear-gradient(90deg,${g} ${fmt === 'wide' ? 56 : fmt === 'square' ? 46 : 52}%,transparent ${fmt === 'wide' ? 72 : 78}%),linear-gradient(0deg,${g} ${fmt === 'square' ? 24 : 0}%,transparent ${fmt === 'square' ? 66 : 25}%)`
      : `linear-gradient(90deg,${g} ${fmt === 'story' ? 18 : 37}%,transparent 68%),linear-gradient(0deg,${g} ${fmt === 'story' ? 42 : 33}%,transparent 64%)`;
    return `<div class="fill kb"><div class="photo" style="inset:auto;${P[0]};background-image:url(${A}hero-officer.webp);background-position:${P[1]}"></div></div><div class="fill" style="background:${v}"></div>` +
      full(goldDef + `<g fill="none" stroke="#c9a75f" stroke-width=".16">${[1.9, 3, 4.2, 5.5].map((m, i) => `<circle class="ring" cx="${S[0]}" cy="${S[1]}" r="${S[2] * m}" opacity="${.5 - i * .11}"/>`).join('')}</g>` + facetStar(...S));
  }
  if (occ === 'box') { // the photograph, gift-wrapped in gold band
    const [x, y, w, h, bx, by] = { post: [7, 20, 86, 49, 24, 57], square: [7, 17, 86, 34, 24, 41], story: [0, 32, 100, 62, 20, 80], wide: [94, 0, 84, 100, 114, 82], a4: [8.5, 22, 83, 56, 24, 65], flyer: [59, 0, 41, 54, 68, 45] }[fmt];
    const bw = fmt === 'flyer' ? 3 : fmt === 'wide' ? 5.6 : fmt === 'square' ? 3.6 : 4.6, s = bw / 4.6;
    const loop = (d) => `<g transform="scale(${d} 1)"><polygon points="0,0 15,-11 18.5,-3.5" fill="url(#g1)"/><polygon points="0,0 18.5,-3.5 14,4.5" fill="url(#g2)"/><polygon points="0,0 8.5,13 11.5,9.2 14.5,11.2 4,-1" fill="url(#g2)"/></g>`;
    return `<div class="fill" style="clip-path:inset(${y * U}${unit} ${(WU - x - w) * U}${unit} ${(HU - y - h) * U}${unit} ${x * U}${unit})"><div class="fill"><div class="photo kb" style="left:${x * U}${unit};top:${y * U}${unit};width:${w * U}${unit};height:${h * U}${unit};background-image:url(${A}guarding.webp);background-position:${fmt === 'flyer' ? 72 : 88}% ${fmt === 'square' ? 14 : 30}%"></div></div></div>` +
      full(goldDef + `<rect class="bandv" x="${bx - bw / 2}" y="${y}" width="${bw}" height="${h}" fill="#a98f4a"/><rect class="bandh" x="${x}" y="${by - bw / 2}" width="${w}" height="${bw}" fill="#bfa35c"/>
      <g transform="translate(${bx} ${by}) scale(${s})"><g class="bow">${loop(1)}${loop(-1)}<rect x="-3" y="-3.4" width="6" height="6.4" fill="#e0c68a"/></g></g>`);
  }
  // midnight: the control-room radar is a clock with its hands at twelve
  const [cx, cy, r] = { post: [66, 42, 27], square: [69, 33, 23], story: [66, 66, 27], wide: [128, 50, 40], a4: [62, 44, 28], flyer: [77, 26, 18] }[fmt];
  const ticks = Array.from({ length: 60 }, (_, i) => { const a = i * 6 * Math.PI / 180, L = i % 5 ? .95 : .9; return `<line class="tick" x1="${cx + r * Math.sin(a)}" y1="${cy - r * Math.cos(a)}" x2="${cx + r * L * Math.sin(a)}" y2="${cy - r * L * Math.cos(a)}" stroke="${i % 5 ? '#c9a75f' : '#e0c68a'}" stroke-width="${i % 5 ? .22 : .6}"/>`; }).join('');
  const conic = `<div class="sweep" style="position:absolute;border-radius:50%;left:${(cx - r * .9) * U}${unit};top:${(cy - r * .9) * U}${unit};width:${r * 1.8 * U}${unit};height:${r * 1.8 * U}${unit};background:conic-gradient(from 0deg,transparent 62%,rgba(201,167,95,.62))"></div>`;
  return photo('monitoring.webp', fmt === 'story' ? '50% 40%' : fmt === 'square' ? '48% 40%' : fmt === 'post' || fmt === 'a4' ? '43% 40%' : '30% 40%', `opacity:.85;${fmt === 'story' ? 'top:9%;bottom:24%' : ''}`).replace('class="photo"', 'class="photo kb"') +
    `<div class="fill" style="background:linear-gradient(0deg,#0a0e0b ${fmt === 'story' ? 36 : fmt === 'wide' ? 5 : 26}%,rgba(10,14,11,.35) 72%),${fmt === 'wide' ? 'linear-gradient(90deg,#0a0e0b 30%,transparent 62%)' : fmt === 'story' ? 'linear-gradient(180deg,#0a0e0b 9%,transparent 24%)' : 'linear-gradient(transparent,transparent)'}"></div>
     <div class="fill" style="background:radial-gradient(circle at ${cx * U}${unit} ${cy * U}${unit},rgba(10,14,11,.9) ${r * .98 * U}${unit},transparent ${r * 1.02 * U}${unit})"></div>` + conic +
    full(goldDef + `<g fill="none" stroke="#c9a75f" stroke-width=".14" opacity=".55">${[.3, .6, .88].map(m => `<circle cx="${cx}" cy="${cy}" r="${r * m}"/>`).join('')}</g>${ticks}
      <g class="hh" data-c="${cx} ${cy}"><polygon points="${cx - r * .05},${cy} ${cx},${cy - r * .52} ${cx + r * .05},${cy}" fill="#c9a75f"/></g><g class="mh" data-c="${cx} ${cy}"><polygon points="${cx - r * .032},${cy + r * .1} ${cx},${cy - r * .86} ${cx + r * .032},${cy + r * .1}" fill="#fffefa"/></g><circle cx="${cx}" cy="${cy}" r="${r * .05}" fill="#e0c68a"/>`);
}
const lockup = brand === 'b' ? `<div class="brand"><div class="tile"><img src="${A}logo.png"></div><div><b>Biashara</b><i>TRADING COMPANY LIMITED</i></div></div>`
  : `<div class="brand"><img src="${A}caretaker-lockup-${occ === 'box' && !(fmt === 'wide' && 0) ? 'light' : 'dark'}.webp"></div>`;
const lines = (a) => a.map(l => `<span class="ln"><span>${l}</span></span>`).join('');
const msg = `<div class="msg"><h1>${lines(K.h)}</h1>${K.g ? `<div class="greet r">${K.g}</div>` : ''}<p class="sub r">${K.p}</p></div>`;
const contact = `<div class="contact r"><span>${C.contact[0]}</span><span>${C.contact[1]}</span></div>`;
const art = () => brand === 'b' ? thread() : caretakerArt();
const poster = art() + `<div class="copy">${lockup}${msg}${contact}</div>`;

if (fmt === 'flyer') {
  const f = K.f, li = f.items || [];
  const body = f.kind === 'photo' ? `<div class="fphoto" style="background-image:url(${A + f.photo});background-position:50% 22%"></div>`
    : f.kind === 'checks' ? `<ul class="checks">${li.map(i => `<li>${i}</li>`).join('')}</ul>`
    : `<ul class="rows">${li.map(i => `<li><b>${i[0]}</b><span>${i[1]}</span></li>`).join('')}</ul>`;
  stage.innerHTML = `<div class="top">${art()}<div class="copy">${lockup}<div class="msg"><h1>${lines(K.h)}</h1>${K.g ? `<div class="greet">${K.g}</div>` : ''}</div></div></div>
  <div class="low"><h2>${f.h}</h2><p class="lead">${f.p}</p>${body}${f.facts ? `<div class="facts">${f.facts.map(x => `<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>` : ''}${f.small ? `<p class="small">${f.small}</p>` : ''}
  <div class="foot"><div><b>${C.contact[0]}</b>${C.phone2}<br>${C.email}<br>${C.address}</div><div class="qr"><img src="${A}qr.svg">${C.qr}</div></div></div>`;
} else if (!video) stage.innerHTML = poster;
if (F.mm) { const s = document.createElement('style'); s.textContent = `@page{size:${F.w}mm ${F.h}mm;margin:0}`; document.head.append(s); }

// ---------------------------------------------------------------- film: a pure function of t
const clamp = (x) => Math.min(1, Math.max(0, x)), prog = (t, a, d) => clamp((t - a) / d);
const out = (x) => 1 - Math.pow(1 - x, 4), io = (x) => x < .5 ? 4 * x ** 3 : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = (x) => x <= 0 ? 0 : 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2);
if (video) {
  const clips = window.CLIPS?.[brand + '-' + occ] || [];        // optional stock footage: [{dir, n, fps, dur}]
  const T1 = 4.4, TF = clips.reduce((s, c) => s + c.dur, 0), T2 = T1 + TF, T3 = T2 + 3.4, END = T3 + 3.4;
  const dim = brand === 'b' ? 'linear-gradient(0deg,rgba(24,25,28,.94) 12%,rgba(24,25,28,.1) 70%)' : 'linear-gradient(0deg,rgba(10,14,11,.95) 14%,rgba(10,14,11,.12) 72%)';
  const logoEnd = brand === 'b' ? `<div class="biglogo pop"><img src="${A}logo.png"></div>` : `<img class="stack pop" src="${A}caretaker-logo-stacked-dark.webp">`;
  const sign = { xmas: 'Merry Christmas', box: 'Happy Boxing Day', ny: 'Happy New Year 2027' }[occ];
  const endGround = brand === 'b' ? (occ === 'xmas' ? '#18191c' : '#c32f2e') : '#0a0e0b';
  stage.innerHTML = `<div class="scene" id="s1">${poster}</div>` + clips.map((c, i) => `<div class="scene ft" data-i="${i}"><img style="position:absolute;width:100%;height:100%;object-fit:cover"></div>`).join('') +
    `<div class="scene m" id="s2" style="color:#fff;--hi:#e0c68a;background:${brand === 'b' ? '#18191c' : '#0a0e0b'}"><div class="fill" style="${K.group ? `bottom:auto;top:${(fmt === 'story' ? 22 : 0) * U}px;height:${(fmt === 'story' ? 67 : 61) * U}px` : ''}">${photo(K.photo, K.group ? '50% 25%' : K.pos).replace('class="photo"', 'class="photo kb2"')}</div>${K.group ? '' : `<div class="fill" style="background:${dim}"></div>`}<div class="copy"><div class="msg"><h1>${lines(K.m)}</h1><p class="sub r" style="color:#fff">${K.mp}</p></div></div></div>
     <div class="scene" id="s3" style="background:${endGround};color:#fff"><div class="fill end">${logoEnd}<div><div class="tel ln"><span>${C.contact[0]}</span></div><div class="l2 r" style="margin-top:1em">${sign}</div><div class="l2 r" style="margin-top:.35em;opacity:.85">${C.contact[1]}</div></div></div></div><div id="edge"></div>`;
  const $ = (s, r = stage) => [...r.querySelectorAll(s)];
  const ths = $('.th').map(e => { const L = e.getTotalLength(); e.style.strokeDasharray = L; return [e, L]; });
  const L0 = ths[0]?.[1], pt = ths[0]?.[0];
  const balls = $('.ball').map(e => { // each bauble pops when the thread passes it
    let best = 1, bd = 1e9; for (let i = 0; i <= 400; i++) { const p = pt.getPointAtLength(L0 * i / 400), d = Math.hypot(p.x - e.dataset.x, p.y - e.dataset.y); if (d < bd) { bd = d; best = i / 400; } } return [e, best]; });
  const reveal = (root, t0, t) => { $('.ln>span', root).forEach((e, i) => e.style.transform = `translateY(${(1 - out(prog(t, t0 + i * .13, .75))) * 125}%)`);
    $('.r', root).forEach((e, i) => { const p = out(prog(t, t0 + .55 + i * .14, .7)); e.style.opacity = p; e.style.transform = `translateY(${(1 - p) * 3 * U}px)`; }); };
  const S1 = document.getElementById('s1'), S2 = document.getElementById('s2'), S3 = document.getElementById('s3'), edge = document.getElementById('edge');
  // cuts: Biashara slices on the thread's diagonal, Caretaker wipes upward behind a gold scan line
  const wipe = (el, t, a) => { const p = io(prog(t, a - .28, .56)); el.style.visibility = p > 0 ? 'visible' : 'hidden'; if (p <= 0 || p >= 1) { el.style.clipPath = 'none'; return p > 0 && p < 1 ? p : 0; }
    if (brand === 'b') { const x = -30 + p * 160; el.style.clipPath = `polygon(0 0,${x + 15}% 0,${x - 15}% 100%,0 100%)`; } else el.style.clipPath = `inset(${(1 - p) * 100}% 0 0 0)`; return p; };
  const fts = $('.ft');
  window.DURATION = END;
  window.seek = async (t) => {
    const p = io(prog(t, .0, brand === 'b' ? 2.3 : 1.6));
    ths.forEach(([e, L]) => e.style.strokeDashoffset = L * (1 - (.3 + .7 * p)));
    balls.forEach(([e, b]) => { const k = back(prog(t, 2.3 * (.18 + b * .72), .45)); e.setAttribute('transform', `translate(${e.dataset.x} ${e.dataset.y}) scale(${k}) translate(${-e.dataset.x} ${-e.dataset.y})`); });
    $('.kb', S1).forEach(e => { e.style.transform = `scale(${1.1 - .07 * prog(t, 0, T1 + .3)})`; e.style.transformOrigin = '60% 30%'; });
    $('.brand', S1).forEach(e => { e.style.opacity = out(prog(t, .1, .6)); });
    $('.cs', S1).forEach(e => { const k = back(prog(t, .3, .9)); e.setAttribute('transform', `scale(${k}) rotate(${(1 - out(prog(t, .3, 1.4))) * 90})`); });
    $('.ring', S1).forEach((e, i) => { const pr = prog((t - .5 - i * .22), 0, 1.2), pulse = Math.sin((t - i * .35) * 2.4) * .5 + .5; e.style.transformBox = 'fill-box'; e.style.transformOrigin = 'center'; e.style.transform = `scale(${out(pr)})`; e.style.opacity = pr * (.18 + .4 * pulse) * (1 - i * .15); });
    $('.bandv', S1).forEach(e => { e.style.transformBox = 'fill-box'; e.style.transformOrigin = 'top'; e.style.transform = `scaleY(${io(prog(t, .35, .7))})`; });
    $('.bandh', S1).forEach(e => { e.style.transformBox = 'fill-box'; e.style.transformOrigin = 'left'; e.style.transform = `scaleX(${io(prog(t, .7, .7))})`; });
    $('.bow', S1).forEach(e => e.setAttribute('transform', `scale(${back(prog(t, 1.3, .55))})`));
    const strike = 2.0, back12 = 1 - io(prog(t, 0, strike)); // hands sweep to twelve and stop
    $('.mh', S1).forEach(e => e.setAttribute('transform', `rotate(${-360 * back12} ${e.dataset.c})`));
    $('.hh', S1).forEach(e => e.setAttribute('transform', `rotate(${-30 * back12} ${e.dataset.c})`));
    $('.sweep', S1).forEach(e => { e.style.transform = `rotate(${-360 * back12 + Math.max(0, t - strike) * 70}deg)`; });
    reveal(S1, brand === 'b' ? 1.15 : occ === 'ny' ? strike : 1.2, t);
    let a = T1, on = 0, onAt = 0; const w = (el, at) => { const r = wipe(el, t, at); if (r) { on = r; onAt = at; } };
    const jobs = [];
    fts.forEach((el, i) => { const c = clips[i]; w(el, a); const f = Math.min(c.n, Math.max(1, 1 + Math.floor((t - a + .28) * c.fps))); const im = el.firstChild, src = `${c.dir}/${String(f).padStart(4, '0')}.jpg`;
      if (el.style.visibility === 'visible' && im.getAttribute('src') !== src) { im.src = src; jobs.push(im.decode().catch(() => {})); } a += c.dur; });
    w(S2, T2); w(S3, T3);
    $('.kb2').forEach(e => { e.style.transform = `scale(${1.02 + .08 * prog(t, T2 - .3, 4)})`; e.style.transformOrigin = K.pos; });
    reveal(S2, T2 + .1, t); reveal(S3, T3 + .35, t);
    $('.pop', S3).forEach(e => { const k = back(prog(t, T3 - .05, .6)); e.style.transform = `scale(${k})`; });
    edge.style.cssText = on ? (brand === 'b' ? `position:absolute;inset:0;background:${onAt === T3 && endGround === '#c32f2e' ? '#fcfbf8' : '#c32f2e'};clip-path:polygon(${-30 + on * 160 + 15}% 0,${-30 + on * 160 + 17.5}% 0,${-30 + on * 160 - 12.5}% 100%,${-30 + on * 160 - 15}% 100%)`
      : `position:absolute;left:0;right:0;top:${(1 - on) * 100}%;height:${.7 * U}px;background:#e0c68a`) : 'display:none';
    await Promise.all(jobs);
  };
  await window.seek(0);
}
await document.fonts.ready;
await Promise.all([...document.images].filter(i => i.getAttribute('src')).map(i => i.decode().catch(() => {})));
window.READY = true;
