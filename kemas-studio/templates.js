// Every KEMAS layout. Stills get a job from plan.json; reel scenes also define window.seek(t).
const path = require('path'), brand = require('./brand.json');
const C = brand.colors, src = p => 'file://' + path.join(__dirname, p);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const lines = s => String(s || '').split('\n').map(esc);
const theme = n => ({ black: [C.black, C.cream, C.gold], gold: [C.gold, C.black, C.black], cream: [C.cream, C.black, C.bronze], maroon: ['#4d0a1b', C.cream, '#d9a441'], navy: ['#0a1b3d', '#f3e9cf', '#7fd1b9'], cobalt: ['#1d3fd0', '#fff', '#f2b233'], orange: ['#f26a1b', C.black, C.black], wine: ['#3a0a14', '#f6ead2', '#d9a441'], indigo: ['#1b1c30', '#f4eee4', '#e0a030'], forest: ['#04301f', '#eafff4', '#4fe0a0'], sand: ['#3b2416', '#f3e0be', '#e8cfa0'] }[n || 'black']);
const vars = n => { const [b, i, a] = theme(n); return `--b:${b};--i:${i};--a:${a}`; };
const LOGO = src('out/cut/logo.png');
const foot = j => `<footer><b>${esc(j.footer || brand.handle)}</b><span>${esc(j.cta || '')}</span></footer>`;
// The feed's own look: diagonal brush strokes and halftone dots in the accent colour
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const brush = (seed, n = 46) => { const r = rnd(seed); let o = ''; for (let i = 0; i < n; i++) { const y = r() * 330, x = r() * 150 - 60 + Math.abs(y - 165) * .55, l = 300 + r() * 560 - Math.abs(y - 165) * 1.1, h = 2 + r() ** 3 * 34, k = 8 + r() * 26; o += `<path d="M${x} ${y}l${k} ${-h * .5}L${x + l * .6} ${y - h * .45}L${x + l} ${y + (r() - .5) * h}l${-k * 2} ${h * .3}l${k} ${h * .25}L${x + l * .5} ${y + h * .5}z"/>`; } return o; };
const deco = (j, o = .9) => `<svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 ${j.w} ${j.h}"><defs><pattern id=dt width=26 height=26 patternUnits=userSpaceOnUse><circle cx=13 cy=13 r=5.5 fill="var(--a)"/></pattern><linearGradient id=g1 x1=0 y1=1 x2=.62 y2=.3><stop stop-color="#fff"/><stop offset=1 stop-color="#000"/></linearGradient><mask id=mk><rect x=0 y=${j.h - 470} width=560 height=470 fill="url(#g1)"/></mask><linearGradient id=sh x1=0 y1=0 x2=0 y2=1><stop stop-color="#000" stop-opacity=.38 /><stop offset=.55 stop-color="#000" stop-opacity=0 /><stop offset=1 stop-color="#fff" stop-opacity=.1 /></linearGradient></defs><rect width=100% height=100% fill="url(#sh)"/><rect y=${j.h - 470} width=560 height=470 fill="url(#dt)" mask="url(#mk)" opacity=.55 /><g fill="var(--a)" opacity=${o * .62}><g transform="translate(-250 ${j.h > 1500 ? 300 : 215}) rotate(-45)">${brush(7)}</g><g transform="translate(${j.w - 330} ${j.h + 40}) rotate(-45)">${brush(23)}</g></g></svg>`;
const logo = (top, w = 300) => `<img src="${LOGO}" style="position:absolute;left:50%;margin-left:${-w / 2}px;width:${w}px;top:${top}px">`;

exports.css = `*{box-sizing:border-box;margin:0}body{width:100vw;height:100vh;overflow:hidden;font-family:"Public Sans";font-weight:500}
.p{position:relative;width:100vw;height:100vh;overflow:hidden;background:var(--b);color:var(--i)}
h1{font:700 150px/1.04 Oswald;text-transform:uppercase;letter-spacing:-.012em}h1 div,h1 span{white-space:nowrap}
.sub{font-size:38px;line-height:1.35;font-weight:600}
footer{position:absolute;left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;align-items:baseline;font:600 32px Oswald;letter-spacing:.02em;text-shadow:0 2px 14px var(--b),0 0 6px var(--b)}
.shirt{position:absolute;filter:drop-shadow(0 34px 36px rgba(0,0,0,.45))}
.ol{color:transparent;-webkit-text-stroke:3px var(--a);letter-spacing:.06em}
.ln{overflow:hidden;padding:.02em .06em .06em 0}.ln>span{display:inline-block}`;

/* ---------- stills ---------- */
const head = (j, size) => `<h1 style="font-size:${size}px${j.mixed ? ';text-transform:none' : ''}">${lines(j.headline).map(l => `<div><span data-fit>${l}</span></div>`).join('')}</h1>`;

// Drop poster: logo, giant title, shirt over it (second image sits behind), outlined line below
exports.feature = j => { const st = j.h > 1500, y = st ? 250 : 34, n = lines(j.headline).length; return `<div class=p style="${vars(j.theme)};text-align:center">${deco(j)}${logo(y, st ? 330 : 270)}
<div style="position:absolute;left:0;right:0;top:${y + (st ? 185 : 142)}px;color:var(--a)">${head(j, j.size || 250)}</div>
${(j.back ? [j.back, j.image] : [j.image]).map((s, i, a) => `<img class=shirt src="${src(s)}" style="height:${j.sh || (st ? 760 : 735)}px;${a.length > 1 ? (i ? 'left:60px' : 'right:50px') : 'left:50%;transform:translateX(-50%)'};top:${(j.top || (st ? 700 : 415)) - (a.length > 1 && !i ? 60 : 0)}px">`).join('')}
${j.sub ? `<h1 style="position:absolute;left:0;right:0;bottom:${st ? 330 : 118}px;font-size:${j.subsize || 60}px;text-shadow:0 3px 18px var(--b),0 0 40px var(--b)">${lines(j.sub).map(l => `<div><span data-fit>${l}</span></div>`).join('')}</h1>` : ''}${st ? '' : foot(j)}</div>`; };

// Four shirts to vote on
exports.lineup = j => { const st = j.h > 1500; return `<div class=p style="${vars(j.theme)}">${deco(j, .75)}${logo(st ? 240 : 34, 260)}<div style="position:absolute;left:0;right:0;text-align:center;color:var(--a);top:${st ? 385 : 170}px">${head(j, j.size || 128)}</div>
<div style="position:absolute;left:44px;right:44px;top:${st ? 620 : 335}px;display:grid;grid-template-columns:1fr 1fr;gap:18px 24px">${j.shirts.map((s, i) => `<div style="position:relative;height:${st ? 470 : 446}px"><img src="${src(s)}" style="height:100%;display:block;margin:auto;filter:drop-shadow(0 16px 18px rgba(0,0,0,.45))">${j.letters === false ? '' : `<b style="position:absolute;left:14px;top:0;font:700 96px/1 Oswald;color:var(--a)">${'ABCD'[i]}</b>`}</div>`).join('')}</div>${st ? `<p class=sub style="position:absolute;left:0;right:0;bottom:270px;text-align:center;font-size:44px">${esc(j.sub)}</p>` : foot(j)}</div>`; };

// Two real mockups, head to head
exports.versus = j => `<div class=p style="${vars('black')}">${deco(j, .8)}<div style="position:absolute;left:0;right:0;top:380px;height:760px;background:radial-gradient(closest-side,#4a4032,transparent)"></div>${j.sides.map((s, i) => `<img src="${src(s.image)}" style="position:absolute;width:520px;left:${i * 540 + 10}px;top:450px;filter:brightness(1.7)">`).join('')}
${j.sides.map((s, i) => `<h1 style="position:absolute;left:${i * 540}px;width:540px;text-align:center;bottom:150px;font-size:88px;color:${i ? C.gold : C.cream}">${lines(s.label).join('<br>')}</h1>`).join('')}
<div style="position:absolute;left:539px;top:400px;bottom:150px;width:2px;background:${C.gold}"></div>${logo(34, 260)}<div style="position:absolute;left:0;right:0;text-align:center;top:172px;color:var(--a)">${head(j, j.size || 128)}</div>${foot(j)}</div>`;

// Statement: type only, or over a photo
exports.statement = j => { const st = j.h > 1500; return `<div class=p style="${vars(j.theme)}">${j.image ? `<img src="${src(j.image)}" style="position:absolute;width:100%;height:100%;object-fit:cover;filter:brightness(1.35)"><div style="position:absolute;inset:0;background:linear-gradient(transparent 34%,rgba(15,14,12,.96) ${st ? 58 : 82}%)"></div>` : ''}${deco(j, .85)}${j.image ? '' : logo(st ? 250 : 40, 300)}<div style="position:absolute;left:64px;right:64px;${j.image ? `bottom:${st ? 300 : 170}px` : `top:${st ? 520 : 330}px;text-align:center`}"><div style="color:var(--a)">${head(j, j.size || 190)}</div><p class=sub style="margin-top:36px;font-size:44px">${lines(j.sub).join('<br>')}</p></div>${st ? '' : foot(j)}</div>`; };

/* ---------- reel scenes (1080x1920). Text stays clear of Instagram's own buttons and caption. ---------- */
const anim = body => `<script>const E=t=>1-Math.pow(1-Math.min(1,Math.max(0,t)),4);
const L=[...document.querySelectorAll('.ln>span')];window.seek=t=>{L.forEach((e,i)=>{const p=window.first?1:E((t-(+e.dataset.d||0)-i*.07)/.42);e.style.transform='translateY('+(1-p)*112+'%)'});(${body})(t)};seek(0)</script>`;
const text = (j, pos) => `<h1 style="${j.mixed ? 'text-transform:none;' : ''}position:absolute;left:72px;${{ top: 'top:270px', middle: 'top:50%;transform:translateY(-58%)', bottom: 'bottom:440px' }[pos || j.pos || 'bottom']};font-size:${j.size || 150}px;${j.shadow ? 'text-shadow:0 4px 30px rgba(0,0,0,.55)' : ''}">${lines(j.text).map((l, i) => `<div class=ln><span data-fit ${j.accent === i ? 'style="color:var(--a)"' : ''}>${l}</span></div>`).join('')}</h1>`;

// Camera move over a still. from/to = [centre x, centre y, visible width] in the picture's own pixels
exports.shot = j => `<div class=p style="${vars('black')};--b:${j.bg || '#131110'}"><img id=im src="${src(j.image)}" style="position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;filter:brightness(1.3);-webkit-mask-image:linear-gradient(transparent,#000 9%,#000 90%,transparent)"><div style="position:absolute;inset:0;background:${(j.pos || 'bottom') === 'top' ? 'linear-gradient(rgba(15,14,12,.85),transparent 42%)' : 'linear-gradient(transparent 48%,rgba(15,14,12,.9) 80%)'}"></div>${text(j)}</div>` +
  anim(`t=>{const a=${JSON.stringify(j.from)},b=${JSON.stringify(j.to)},p=t/${j.dur},q=p*(1.6-.6*p),v=a.map((x,i)=>x+(b[i]-x)*q),s=1080/v[2];document.getElementById('im').style.transform='translate('+(540-v[0]*s)+'px,'+(${j.cy || 860}-v[1]*s)+'px) scale('+s+')'}`);

exports.type = j => `<div class=p style="${vars(j.theme)}">${deco(j, .85)}${text(j, j.pos || 'middle')}${j.note ? `<p class=sub style="position:absolute;left:76px;bottom:480px;font-size:44px;max-width:820px">${lines(j.note).join('<br>')}</p>` : ''}</div>` + anim('t=>{}');

// Same shirt, new design on every beat
exports.swap = j => `<div class=p id=p style="${vars(j.themes[0])}">${deco(j)}${j.shirts.map((s, i) => `<img class=shirt src="${src(s)}" style="width:900px;height:960px;object-fit:contain;left:90px;top:${j.top || 640}px;visibility:hidden">`).join('')}${text(j, 'top')}<b id=lt style="position:absolute;right:72px;top:262px;font:700 210px/1 Oswald;color:var(--a)"></b></div>` +
  anim(`t=>{const T=${JSON.stringify(j.themes.map(vars))},im=document.querySelectorAll('.shirt'),n=im.length,k=Math.floor(t/${j.beat}+1e-6),i=k%n,f=(t-k*${j.beat})/${j.beat},z=1+.055*(1-E(f*1.6));document.getElementById('p').style.cssText=T[i];im.forEach((e,x)=>{e.style.visibility=x===i?'visible':'hidden';e.style.transform='scale('+z+')'});${j.letters ? "document.getElementById('lt').textContent='ABCD'[i];" : ''}}`);

// Text over footage: rendered transparent, then laid over the clip
exports.overlay = j => `<div class=p style="${vars('black')};background:none">${j.text ? `<div style="position:absolute;inset:0;background:linear-gradient(transparent 50%,rgba(15,14,12,.72) 84%)"></div>` : ''}${text({ ...j, shadow: 1 })}<p id=cap style="position:absolute;left:90px;right:150px;bottom:470px;text-align:center;font:700 62px/1.2 'Public Sans';color:#fff;text-shadow:0 0 10px #000,0 3px 18px #000"></p></div>` +
  anim(`t=>{const c=${JSON.stringify(j.captions || []).replace(/</g, '\\u003c')}.find(c=>t>=c[0]&&t<c[1]);document.getElementById('cap').textContent=c?c[2]:''}`);

exports.end = j => `<div class=p style="${vars(j.theme || 'black')}">${deco(j)}${logo(330, 460)}${text(j, 'middle')}<p class=sub style="position:absolute;left:76px;bottom:500px;font:700 62px Oswald">${esc(brand.handle)}</p></div>` + anim('t=>{}');
