// Every KEMAS layout. Stills get a job from plan.json; reel scenes also define window.seek(t).
const path = require('path'), brand = require('./brand.json');
const C = brand.colors, src = p => 'file://' + path.join(__dirname, p);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const lines = s => String(s || '').split('\n').map(esc);
const theme = n => ({ black: [C.black, C.cream, C.gold], gold: [C.gold, C.black, C.black], cream: [C.cream, C.black, C.bronze], maroon: ['#4d0a1b', C.cream, '#d9a441'], navy: ['#0a1b3d', '#f3e9cf', '#7fd1b9'], cobalt: ['#1d3fd0', '#fff', '#f2b233'], orange: ['#f26a1b', C.black, C.black] }[n || 'black']);
const vars = n => { const [b, i, a] = theme(n); return `--b:${b};--i:${i};--a:${a}`; };
const foot = j => `<footer><b>KEMAS APPAREL</b><span>${esc(j.footer || brand.handle)}</span></footer>`;

exports.css = `*{box-sizing:border-box;margin:0}body{width:100vw;height:100vh;overflow:hidden;font-family:"Public Sans";font-weight:500}
.p{position:relative;width:100vw;height:100vh;overflow:hidden;background:var(--b);color:var(--i)}
h1{font:700 150px/1.04 Oswald;text-transform:uppercase;letter-spacing:-.012em}h1 div,h1 span{white-space:nowrap}
.sub{font-size:38px;line-height:1.35;font-weight:500}
footer{position:absolute;left:64px;right:64px;bottom:56px;display:flex;justify-content:space-between;align-items:baseline;font-size:31px;font-weight:600}
footer b{font:700 36px Oswald;letter-spacing:.02em}
.shirt{position:absolute;filter:drop-shadow(0 34px 36px rgba(0,0,0,.34))}
.ln{overflow:hidden;padding:.02em .06em .06em 0}.ln>span{display:inline-block}`;

/* ---------- stills ---------- */
const head = (j, size) => `<h1 style="font-size:${size}px">${lines(j.headline).map(l => `<div><span data-fit>${l}</span></div>`).join('')}</h1>`;

// One big shirt, headline behind the collar line
exports.feature = j => { const st = j.h > 1500; return `<div class=p style="${vars(j.theme)};display:flex;flex-direction:column;padding:${st ? '230px 64px 330px' : '56px 64px 128px'}">${head(j, j.size || 150)}<p class=sub style="margin:14px 0 26px">${lines(j.sub).join('<br>')}</p><div style="flex:1;min-height:0;text-align:center"><img src="${src(j.image)}" style="height:100%;max-width:100%;object-fit:contain;filter:drop-shadow(0 30px 30px rgba(0,0,0,.32))"></div>${st ? '' : foot(j)}</div>`; };

// Four shirts to vote on
exports.lineup = j => `<div class=p style="${vars(j.theme)}"><div style="position:absolute;left:64px;top:${j.h > 1500 ? 230 : 56}px">${head(j, j.size || 128)}</div>
<div style="position:absolute;left:44px;right:44px;top:${j.h > 1500 ? 520 : 350}px;display:grid;grid-template-columns:1fr 1fr;gap:16px 24px">${j.shirts.map((s, i) => `<div style="position:relative;height:${j.h > 1500 ? 520 : 436}px"><img src="${src(s)}" style="height:100%;display:block;margin:auto;filter:drop-shadow(0 16px 18px rgba(0,0,0,.3))"><b style="position:absolute;left:8px;top:0;font:700 84px/1 Oswald;color:var(--a)">${'ABCD'[i]}</b></div>`).join('')}</div>${j.h > 1500 ? '' : foot(j)}</div>`;

// Two real mockups, head to head
exports.versus = j => `<div class=p style="${vars('black')}">${j.sides.map((s, i) => `<div style="position:absolute;top:0;bottom:0;width:540px;left:${i * 540}px;overflow:hidden;background:${i ? '#181410' : '#100f0d'}"><img src="${src(s.image)}" style="position:absolute;width:${1122 * .84}px;left:-54px;top:34px;filter:brightness(1.55)"><div style="position:absolute;inset:0;background:linear-gradient(#0f0e0c 28%,transparent 32%,transparent 70%,#0f0e0c 80%)"></div><h1 data-fit style="position:absolute;left:48px;bottom:176px;font-size:92px;color:${i ? C.gold : C.cream}">${lines(s.label).join('<br>')}</h1></div>`).join('')}
<div style="position:absolute;left:539px;top:390px;bottom:176px;width:2px;background:${C.gold}"></div><div style="position:absolute;left:64px;top:60px">${head(j, j.size || 128)}</div>${foot(j)}</div>`;

// Statement: type only, or over a photo
exports.statement = j => `<div class=p style="${vars(j.theme)}">${j.image ? `<img src="${src(j.image)}" style="position:absolute;width:100%;height:100%;object-fit:cover"><div style="position:absolute;inset:0;background:linear-gradient(transparent ${j.h > 1500 ? '16%,rgba(15,14,12,.95) 40%' : '30%,rgba(15,14,12,.92) 82%'})"></div>` : ''}<div style="position:absolute;left:64px;right:64px;${j.image ? `bottom:${j.h > 1500 ? 380 : 170}px` : `top:${j.h > 1500 ? 420 : 360}px`}">${head(j, j.size || 190)}<p class=sub style="margin-top:36px;max-width:860px;font-size:44px">${lines(j.sub).join('<br>')}</p></div>${j.h > 1500 ? '' : foot(j)}</div>`;

/* ---------- reel scenes (1080x1920). Text stays clear of Instagram's own buttons and caption. ---------- */
const anim = body => `<script>const E=t=>1-Math.pow(1-Math.min(1,Math.max(0,t)),4);
const L=[...document.querySelectorAll('.ln>span')];window.seek=t=>{L.forEach((e,i)=>{const p=window.first?1:E((t-(+e.dataset.d||0)-i*.07)/.42);e.style.transform='translateY('+(1-p)*112+'%)'});(${body})(t)};seek(0)</script>`;
const text = (j, pos) => `<h1 style="position:absolute;left:72px;${{ top: 'top:270px', middle: 'top:50%;transform:translateY(-58%)', bottom: 'bottom:440px' }[pos || j.pos || 'bottom']};font-size:${j.size || 150}px;${j.shadow ? 'text-shadow:0 4px 30px rgba(0,0,0,.55)' : ''}">${lines(j.text).map((l, i) => `<div class=ln><span data-fit ${j.accent === i ? 'style="color:var(--a)"' : ''}>${l}</span></div>`).join('')}</h1>`;

// Camera move over a still. from/to = [centre x, centre y, visible width] in the picture's own pixels
exports.shot = j => `<div class=p style="${vars('black')};--b:${j.bg || '#131110'}"><img id=im src="${src(j.image)}" style="position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;filter:brightness(1.3);-webkit-mask-image:linear-gradient(transparent,#000 9%,#000 90%,transparent)"><div style="position:absolute;inset:0;background:${(j.pos || 'bottom') === 'top' ? 'linear-gradient(rgba(15,14,12,.85),transparent 42%)' : 'linear-gradient(transparent 48%,rgba(15,14,12,.9) 80%)'}"></div>${text(j)}</div>` +
  anim(`t=>{const a=${JSON.stringify(j.from)},b=${JSON.stringify(j.to)},p=t/${j.dur},q=p*(1.6-.6*p),v=a.map((x,i)=>x+(b[i]-x)*q),s=1080/v[2];document.getElementById('im').style.transform='translate('+(540-v[0]*s)+'px,'+(${j.cy || 860}-v[1]*s)+'px) scale('+s+')'}`);

exports.type = j => `<div class=p style="${vars(j.theme)}">${text(j, j.pos || 'middle')}${j.note ? `<p class=sub style="position:absolute;left:76px;bottom:480px;font-size:44px;max-width:820px">${lines(j.note).join('<br>')}</p>` : ''}</div>` + anim('t=>{}');

// Same shirt, new design on every beat
exports.swap = j => `<div class=p id=p style="${vars(j.themes[0])}">${j.shirts.map((s, i) => `<img class=shirt src="${src(s)}" style="width:880px;left:100px;top:${j.top || 600}px;visibility:hidden">`).join('')}${text(j, 'top')}<b id=lt style="position:absolute;right:72px;top:262px;font:700 210px/1 Oswald;color:var(--a)"></b></div>` +
  anim(`t=>{const T=${JSON.stringify(j.themes.map(vars))},im=document.querySelectorAll('.shirt'),n=im.length,k=Math.floor(t/${j.beat}+1e-6),i=k%n,f=(t-k*${j.beat})/${j.beat},z=1+.055*(1-E(f*1.6));document.getElementById('p').style.cssText=T[i];im.forEach((e,x)=>{e.style.visibility=x===i?'visible':'hidden';e.style.transform='scale('+z+')'});${j.letters ? "document.getElementById('lt').textContent='ABCD'[i];" : ''}}`);

// Text over footage: rendered transparent, then laid over the clip
exports.overlay = j => `<div class=p style="${vars('black')};background:none">${j.text ? `<div style="position:absolute;inset:0;background:linear-gradient(transparent 50%,rgba(15,14,12,.72) 84%)"></div>` : ''}${text({ ...j, shadow: 1 })}<p id=cap style="position:absolute;left:90px;right:150px;bottom:470px;text-align:center;font:700 62px/1.2 'Public Sans';color:#fff;text-shadow:0 0 10px #000,0 3px 18px #000"></p></div>` +
  anim(`t=>{const c=${JSON.stringify(j.captions || []).replace(/</g, '\\u003c')}.find(c=>t>=c[0]&&t<c[1]);document.getElementById('cap').textContent=c?c[2]:''}`);

exports.end = j => `<div class=p style="${vars(j.theme || 'gold')}">${text(j, 'middle')}<p class=sub style="position:absolute;left:76px;bottom:500px;font:700 62px Oswald">${esc(brand.handle)}</p></div>` + anim('t=>{}');
