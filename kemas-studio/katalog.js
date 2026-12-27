// Design catalogue carousels: every collection has its own poster style. Slide 0 is the cover, then one design per slide.
// Job: {template:'katalog', look, i (0 = cover), items:[{k, a, b?, view, name, ...}], title, note}
module.exports = ({ src, esc, lines, LOGO }) => {
  const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const ff = { anton: 'Anton', shrikhand: 'Shrikhand', 'chakra-petch': 'Chakra', 'alfa-slab-one': 'Alfa', yellowtail: 'Yellowtail', unbounded: 'Unbounded', 'bodoni-moda': 'Bodoni', 'bowlby-one': 'Bowlby', teko: 'Teko', cinzel: 'Cinzel', 'space-grotesk': 'Grotesk' };
  const css = Object.entries(ff).map(([f, n]) => `@font-face{font-family:K${n};src:url(${src(`assets/fonts/kat/${f}.woff2`)})}`).join('') + `.k{position:relative;width:1080px;height:1350px;overflow:hidden}.k *{position:absolute}.k span,.k br,.k b{position:static}.k svg{overflow:visible}.k .t{white-space:nowrap;line-height:1}`;
  const cut = (x, v) => src(`out/cut/${x.k.toLowerCase()}-${v ?? x.view ?? 0}.png`);
  const shirt = (x, st, v, sh = '0 30px 30px rgba(0,0,0,.38)') => `<img src="${cut(x, v)}" style="filter:drop-shadow(${sh});${st}">`;
  const T = (s, st) => `<div class=t style="${st}"><span data-fit>${lines(s).join('<br>')}</span></div>`;
  const logo = (st, c = 'w') => `<img src="${LOGO}" style="${st};filter:brightness(0)${c === 'w' ? ' invert(1)' : ''}">`;
  const grain = (o = .25, m = 'overlay') => `<div style="inset:0;background:url(${src('assets/grain.png')});opacity:${o};mix-blend-mode:${m}"></div>`;
  const code = x => x.k;
  const page = (bg, body) => `<style>${css}</style><div class=k style="background:${bg}">${body}</div>`;
  const L = {};

  // Jelajah: one long washing line across the whole carousel, morning on the cover to night on the last slide
  L.jelajah = j => {
    const W = 1080 * j.items.length + 1080, ox = -1080 * j.i, r = rnd(77);
    const hill = (y, a, c, s) => { const q = rnd(s); let d = `M0 1350V${y}`; const f1 = 1 / (260 + q() * 200), f2 = 1 / (90 + q() * 60); for (let x = 0; x <= W; x += 30) d += `L${x} ${(y + Math.sin(x * f1 + s) * a + Math.sin(x * f2) * a * .3).toFixed(0)}`; return `<path d="${d}V1350Z" fill="${c}"/>`; };
    const palm = (x, y, h, c) => `<g transform="translate(${x} ${y})" stroke="${c}" fill="none" stroke-linecap=round><path d="M0 0Q${h * .12} ${-h * .5} ${h * .05} ${-h}" stroke-width=${h * .045} />${[-178, -152, -118, -62, -28, -4].map(a => { const t = a * Math.PI / 180, l = h * .56, X = h * .05, ex = X + Math.cos(t) * l, ey = -h + Math.sin(t) * l * .7 + l * .5, mx = X + Math.cos(t) * l * .55, my = -h + Math.sin(t) * l * .9 - l * .06; return `<path d="M${X} ${-h}Q${mx} ${my - l * .1} ${ex} ${ey}Q${mx} ${my + l * .2} ${X} ${-h}Z" fill="${c}" stroke-width=2 />`; }).join('')}</g>`;
    const house = (x, y, s, lit) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-120 0V60M-60 0V60M60 0V60M120 0V60" stroke="#2a1b1d" stroke-width=12 /><path d="M-140 0V-90H140V0Z" fill="#5b2e2b"/><path d="M-180 -84L-90 -190H90L180 -84Z" fill="#2e1c22"/><path d="M-90 -190L-70 -230H70L90 -190" fill="#3c252b"/>${[-95, -20, 55].map(k => `<rect x=${k} y=-70 width=42 height=44 fill="${lit ? '#ffd27a' : '#2a1b1d'}"/>`).join('')}</g>`;
    const cloud = (x, y, s, o) => `<g transform="translate(${x} ${y}) scale(${s})" fill="#fff" opacity=${o}><ellipse rx=150 ry=26 /><circle cx=-50 cy=-24 r=44 /><circle cx=24 cy=-42 r=62 /><circle cx=88 cy=-14 r=34 /></g>`;
    let rope = '', pegs = ''; const ry = 214;
    for (let k = 0; k <= j.items.length; k++) rope += `M${k * 1080} 176Q${k * 1080 + 540} ${ry + 56} ${(k + 1) * 1080} 176`;
    const hang = j.items.map((x, n) => `<img src="${cut(x)}" style="left:${1080 * (n + 1) + 540 - 372}px;top:206px;width:744px;transform-origin:50% 0;transform:rotate(${[1.6, -1.8, 1.3, -1.4, 1.8][n % 5]}deg);filter:drop-shadow(22px 34px 16px rgba(20,8,20,.32)) brightness(${[1, 1.02, .98, .92, .84][n] || 1})">`).join('');
    j.items.forEach((x, n) => [-205, 205].forEach(d => pegs += `<g transform="translate(${1080 * (n + 1) + 540 + d} ${ry - 6}) rotate(${d / 60})"><rect x=-11 y=-30 width=22 height=86 rx=5 fill="#e2b06f" stroke="#7a4d22" stroke-width=3 /><path d="M0 -26V54" stroke="#7a4d22" stroke-width=3 /><rect x=-14 y=4 width=28 height=9 rx=3 fill="#8d98a3"/></g>`));
    let stars = ''; for (let k = 0; k < 90; k++) stars += `<circle cx=${W - 1500 + r() * 1500} cy=${r() * 620} r=${1 + r() * 2.6} fill="#fff" opacity=${(.3 + r() * .7).toFixed(2)} />`;
    const grass = Array.from({ length: 11 }, (_, k) => palm(1330 + k * 500 + r() * 180, 1230, 300 + r() * 170, k > 6 ? '#0f2436' : '#1d4a45')).join('');
    return page('#fbd9a0', `<div style="left:${ox}px;top:0;width:${W}px;height:1350px"><div style="inset:0;background:linear-gradient(90deg,#ffd9a1 0,#ffe3b0 12%,#86d3dd 26%,#5fc0d8 42%,#ffb26b 58%,#ee6f57 70%,#5a3a78 82%,#152349 94%)"></div><div style="inset:0;background:linear-gradient(180deg,rgba(255,255,255,0) 30%,rgba(255,240,205,.55) 74%)"></div>
<svg width=${W} height=1350 style="left:0;top:0"><defs><linearGradient id=nt><stop offset=0 stop-color="#0b1a3a" stop-opacity=0 /><stop offset=1 stop-color="#0b1a3a" stop-opacity=.62 /></linearGradient></defs><circle cx=790 cy=760 r=170 fill="#fff3cf"/><circle cx=4330 cy=760 r=210 fill="#ffe08a"/>${stars}<path d="M${W - 260} 330a92 92 0 1 0 74 146a76 76 0 1 1 -74 -146" fill="#fff2c4"/>
${cloud(1500, 420, 1.3, .9)}${cloud(2230, 640, 1, .9)}${cloud(2960, 380, 1.4, .85)}${cloud(3560, 610, 1, .6)}
${hill(960, 60, '#5e9d97', 3)}${hill(1050, 46, '#3b7f78', 5)}${hill(1150, 30, '#235a55', 9)}${grass}${house(1100, 1190, 1.05)}${house(3260, 1196, .95)}${house(5380, 1192, 1.1, 1)}${hill(1236, 14, '#173b3a', 4)}
<path d="M0 0" /><g fill="#4a2c22">${Array.from({ length: j.items.length + 2 }, (_, k) => `<rect x=${k * 1080 - 13} y=120 width=26 height=1230 /><rect x=${k * 1080 - 70} y=164 width=140 height=20 rx=6 />`).join('')}</g><rect x=${W - 1700} y=0 width=1700 height=1350 fill="url(#nt)"/><path d="${rope}" fill=none stroke="#f7ecd4" stroke-width=7 /></svg>${hang}<svg width=${W} height=1350 style="left:0;top:0">${pegs}</svg></div>
${j.i ? T(j.items[j.i - 1].k, 'right:52px;bottom:46px;font:34px KGrotesk;color:#fff') : `${[4, 0, 2].map((n, k) => `<img src="${cut(j.items[n])}" style="left:${98 + k * 306}px;top:${[196, 208, 200][k]}px;width:270px;transform:rotate(${[3, -2, 2][k]}deg);transform-origin:50% 0;filter:drop-shadow(10px 16px 8px rgba(60,20,10,.3))">` + [66, 188].map(d => `<div style="left:${98 + k * 306 + d}px;top:${[192, 204, 198][k]}px;width:15px;height:52px;border-radius:4px;background:#e2b06f;border:2px solid #7a4d22"></div>`).join('')).join('')}${T(j.title, 'left:64px;top:572px;font-size:126px;line-height:.98;font-family:KShrikhand;color:#a3202b')}${logo('left:64px;bottom:52px;width:210px')}${T('swipe', 'right:60px;bottom:58px;font:44px KShrikhand;color:#fff')}`}`);
  };

  // Paddock: character-select screen of a racing game that does not exist
  L.paddock = j => {
    const x = j.items[Math.max(0, j.i - 1)], c = x.c, n = j.items.length;
    const floor = `<div style="left:-540px;top:930px;width:2160px;height:900px;transform:perspective(620px) rotateX(62deg);transform-origin:50% 0;background:repeating-linear-gradient(90deg,${c}55 0 3px,transparent 3px 108px),repeating-linear-gradient(0deg,${c}55 0 3px,transparent 3px 90px),#07090f"></div>`;
    const lights = `<div style="left:0;top:0;width:1080px;height:940px;background:radial-gradient(60% 60% at 50% 55%,${c}66,transparent 75%),linear-gradient(180deg,#0b0e18,#141a2a)"></div>${(j.i ? [] : [-1, 0, 1]).map(k => `<div style="left:${540 + k * 330 - 120}px;top:96px;width:240px;height:14px;border-radius:9px;background:#fff;box-shadow:0 0 40px 12px ${c}"></div>`).join('')}`;
    const ped = `<div style="left:120px;top:1010px;width:840px;height:150px;border-radius:50%;background:radial-gradient(#1a2134,#0a0d16);border:5px solid ${c};box-shadow:0 0 60px ${c}aa,0 24px 0 #05070c"></div>`;
    const slots = `<div style="left:0;right:0;bottom:56px;height:104px">${j.items.map((q, k) => `<div style="left:${540 - n * 62 + k * 124}px;top:0;width:110px;height:104px;transform:skewX(-10deg);background:${k === j.i - 1 ? c : '#1a2032'};border:3px solid ${k === j.i - 1 ? '#fff' : '#39415c'};overflow:hidden"><img src="${cut(q, 0)}" style="left:19px;top:8px;height:88px;transform:skewX(10deg)"></div>`).join('')}</div>`;
    const scan = `<div style="inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.09) 0 2px,transparent 2px 5px)"></div><div style="inset:0;background:radial-gradient(75% 70% at 50% 50%,transparent 60%,rgba(0,0,0,.6))"></div>`;
    const arrows = [0, 1].map(k => `<div class=t style="${k ? 'right' : 'left'}:34px;top:620px;font:92px KChakra;color:#fff;text-shadow:0 0 22px ${c}">${k ? '›' : '‹'}</div>`).join('');
    if (!j.i) return page('#07090f', lights + floor + j.items.slice(0, 5).map((q, k) => [k, q]).sort((a, b) => Math.abs(b[0] - 2) - Math.abs(a[0] - 2)).map(([k, q]) => { const d = k - 2, h = 760 - Math.abs(d) * 150; return shirt(q, `left:${540 + d * 215 - h * .39}px;top:${1100 - h}px;height:${h}px;filter:drop-shadow(0 24px 26px #000) brightness(${1 - Math.abs(d) * .2})`, 0); }).join('') + T(j.title, `left:0;right:0;text-align:center;top:170px;font-size:134px;font-family:KChakra;color:#fff;text-shadow:0 8px 0 ${c}`) + `<div class=t style="left:0;right:0;bottom:110px;text-align:center;font:46px KChakra;color:#fff">press swipe to start</div>` + scan);
    return page('#07090f', lights + floor + ped + shirt(x, 'left:470px;top:300px;height:760px;filter:drop-shadow(0 20px 26px #000) brightness(.86)', 1) + shirt(x, 'left:16px;top:282px;height:800px', 0, '0 24px 28px #000') + arrows + T(`PLAYER ${j.i}`, `left:66px;top:62px;font:92px KChakra;color:${c}`) + T(code(x), 'right:66px;top:84px;font:44px KChakra;color:#fff') + slots + scan);
  };

  // Klasik: held up in the stands, with what makes it retro pointed out
  L.klasik = j => {
    const x = j.items[Math.max(0, j.i - 1)], [c1, c2] = x.seat; let seats = '';
    for (let r = 0, y = -60; y < 1400; r++) { const s = .62 + r * .085, w = 170 * s; for (let k = -1; k < 1080 / w + 2; k++) seats += `<g transform="translate(${k * w + (r % 2) * w / 2 - 40} ${y}) scale(${s})"><rect x=8 y=0 width=150 height=150 rx=30 fill="url(#sb)"/><rect x=30 y=20 width=106 height=14 rx=7 fill="#fff" opacity=.18 /><path d="M4 150H162L150 214Q83 236 16 214Z" fill="url(#ss)"/></g>`; y += 176 * s; }
    const bg = `<svg width=1080 height=1350 style="left:0;top:0;filter:blur(${j.i ? 3 : 2}px)"><defs><linearGradient id=sb x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="${c1}"/><stop offset=1 stop-color="${c2}"/></linearGradient><linearGradient id=ss x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="${c1}"/><stop offset=.3 stop-color="${c2}"/><stop offset=1 stop-color="#000"/></linearGradient></defs><rect width=1080 height=1350 fill="${c2}"/>${seats}</svg><div style="inset:0;background:linear-gradient(180deg,rgba(255,240,200,.28),transparent 35%,transparent 58%,${c2} 96%)"></div>`;
    if (!j.i) return page(c2, bg + j.items.slice(0, 3).map((q, k) => shirt(q, `left:${[-90, 540, 190][k]}px;top:${[470, 470, 520][k]}px;height:${[800, 800, 880][k]}px;transform:rotate(${[-9, 9, 0][k]}deg)`, 1)).join('') + T(j.title, 'left:0;right:0;top:86px;text-align:center;font-size:168px;font-family:KAlfa;color:#fff4d8;text-shadow:0 7px 0 rgba(0,0,0,.35)') );
    const tag = (s, st) => `<div class=t style="${st};font:46px KAlfa;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.75)">+ ${esc(s)}</div>`;
    return page(c2, bg + shirt(x, 'left:474px;top:112px;height:800px;transform:rotate(7deg);filter:drop-shadow(0 28px 30px rgba(0,0,0,.5)) brightness(.95)', 0) + shirt(x, 'left:10px;top:236px;height:960px;transform:rotate(-4deg)', 1, '0 34px 34px rgba(0,0,0,.55)') + tag(x.tags[0], 'left:60px;top:76px') + tag(x.tags[1], 'right:54px;top:944px') + tag(x.tags[2], 'right:54px;top:1028px') + T(code(x), 'right:56px;bottom:52px;font:40px KAlfa;color:#fff4d8') + T(x.name, 'left:56px;bottom:44px;font:76px KAlfa;color:#fff4d8'));
  };

  // Kembang: halftone paper, loud red title, colour-combo bar
  L.kembang = j => {
    const x = j.items[j.i - 1], paper = `<div style="inset:0;background:radial-gradient(70% 50% at 75% 18%,#cfe0f4,transparent),radial-gradient(60% 50% at 15% 70%,#f6d9de,transparent),#f1efe9"></div><div style="inset:0;background:radial-gradient(circle,#8f9bb0 0 2.6px,transparent 3.1px) 0 0/15px 15px;-webkit-mask:linear-gradient(200deg,#000,transparent 48%,transparent 62%,#0009);opacity:.55"></div>${grain(.13, 'multiply')}`;
    const red = '#d3182b';
    if (!j.i) return page('#f1efe9', paper + T(j.title, `left:0;right:0;top:92px;text-align:center;font-size:322px;line-height:.98;font-family:KAnton;color:${red}`) + `<div class=t style="left:150px;top:330px;font:150px KYellowtail;color:#17110f;transform:rotate(-7deg)">${esc(j.script)}</div>` + j.items.map((q, k) => shirt(q, `left:${-36 + k * 186}px;top:${k % 2 ? 806 : 846}px;height:520px`, 0, '0 14px 14px rgba(0,0,0,.35)')).join(''));
    return page('#f1efe9', paper + T(`KOMBO ${j.i}`, `left:64px;top:56px;font-size:168px;font-family:KAnton;color:${red}`) + `<div class=t style="right:66px;top:112px;font:76px KYellowtail;color:#17110f;transform:rotate(-5deg)">${esc(x.flower)}</div><div style="left:64px;right:64px;top:262px;height:84px;display:flex">${x.combo.map(([n, c, i]) => `<div style="position:static;flex:1;background:${c};color:${i};font:40px/84px KAnton;letter-spacing:.06em;text-align:center">${esc(n)}</div>`).join('')}</div>` + shirt(x, 'left:135px;top:374px;height:936px', 0, '0 26px 22px rgba(0,0,0,.33)') + `<div class=t style="right:64px;bottom:44px;font:34px KAnton;color:${red}">${code(x)}</div>`);
  };

  // Lautan: tilted flat lay, tone on tone, nearly no words
  L.lautan = j => {
    const x = j.items[Math.max(0, j.i - 1)], [c1, c2] = x.tone, d = j.i ? [-13, 11, -9, 14, -12][j.i - 1] : -24;
    const water = `<svg width=1080 height=1350 style="left:0;top:0;mix-blend-mode:soft-light;opacity:.8"><filter id=w x=0 y=0 width=100% height=100%><feTurbulence type=turbulence baseFrequency=".0042 .0066" numOctaves=2 seed=${7 + j.i} /><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 -9 0 0 0 1.5"/></filter><rect width=1080 height=1350 filter="url(#w)"/></svg>`;
    const cr = (s, st = '') => `<div class=t style="right:58px;top:60px;text-align:right;font:27px/1.42 KGrotesk;color:${x.ink};${st}">${s.map(esc).join('<br>')}</div>`;
    return page(c1, `<div style="inset:0;background:linear-gradient(155deg,${c1},${c2})"></div>${water}` + shirt(x, j.i ? `left:88px;top:148px;height:1150px;transform:rotate(${d}deg)` : `left:-250px;top:-420px;height:1850px;transform:rotate(${d}deg)`, undefined, '26px 44px 34px rgba(4,20,40,.42)') + (j.i ? cr([x.name, code(x)]) : `<div style="inset:0;background:linear-gradient(0deg,${c2} 3%,transparent 34%)"></div>` + T(j.title, `left:60px;bottom:64px;font:72px/1.1 KGrotesk;color:#fff;letter-spacing:-.02em`)));
  };

  // Prisma: folded-paper facets in the shirt's own colours, colour name huge behind it
  L.prisma = j => {
    const x = j.items[Math.max(0, j.i - 1)], r = rnd(11 + j.i * 7), G = [], n = 7, m = 9; let o = '';
    for (let a = 0; a <= m; a++) for (let b = 0; b <= n; b++) G.push([b * 180 - 90 + (r() - .5) * 120, a * 170 - 70 + (r() - .5) * 110]);
    for (let a = 0; a < m; a++) for (let b = 0; b < n; b++) { const p = a * (n + 1) + b, q = [p, p + 1, p + n + 1, p + n + 2]; for (const t of r() > .5 ? [[0, 1, 2], [1, 3, 2]] : [[0, 1, 3], [0, 3, 2]]) o += `<path d="M${t.map(k => G[q[k]].map(v => v.toFixed(0)).join(' ')).join('L')}Z" fill="${x.pal[Math.floor(r() * x.pal.length)]}" stroke="${x.pal[0]}" stroke-width=1 /><path d="M${t.map(k => G[q[k]].map(v => v.toFixed(0)).join(' ')).join('L')}Z" fill="${r() > .5 ? '#fff' : '#000'}" opacity=${(r() * .22).toFixed(2)} />`; }
    const bg = `<svg width=1080 height=1350 style="left:0;top:0">${o}</svg>`;
    if (!j.i) return page(x.pal[0], bg + T(j.title, `left:0;right:0;top:84px;text-align:center;font-size:150px;line-height:1.02;font-family:KUnbounded;color:${x.ink}`) + j.items.slice(1, 3).map((q, k) => shirt(q, `left:${k ? 500 : -70}px;top:560px;height:690px;transform:rotate(${k ? 10 : -10}deg)`, 1)).join('') + shirt(x, 'left:205px;top:470px;height:860px', 1, '0 30px 30px rgba(0,0,0,.5)'));
    return page(x.pal[0], bg + T(x.name, `left:54px;top:74px;font:${x.fs || 88}px KUnbounded;color:${x.ink}`) + shirt(x, 'left:420px;top:120px;height:800px;transform:rotate(5deg)', 1) + shirt(x, 'left:40px;top:330px;height:930px;transform:rotate(-3deg)', 0, '0 34px 34px rgba(0,0,0,.5)') + `<div class=t style="right:56px;bottom:52px;font:36px KUnbounded;color:${x.ink}">${code(x)}</div>`);
  };

  // Songket: on a wooden hanger over a wire grid, wall painted in the shirt's colour
  const hanger = (cx, y, s = 1) => `<svg style="left:${cx - 300 * s}px;top:${y}px" width=${600 * s} height=${240 * s} viewBox="0 0 600 240"><path d="M300 104V72Q300 58 316 52Q344 40 336 16Q326 -8 298 2Q282 9 281 26" fill=none stroke="#b9bec4" stroke-width=9 stroke-linecap=round /><path d="M300 98Q330 98 372 128L560 214Q574 236 548 236L340 172Q300 160 260 172L52 236Q26 236 40 214L228 128Q270 98 300 98Z" fill="#b07a45" stroke="#7b4f28" stroke-width=4 /></svg>`;
  L.songket = j => {
    const x = j.items[Math.max(0, j.i - 1)], wall = x.wall, small = (s, c) => `<div class=t style="right:58px;top:58px;text-align:right;font:30px/1.35 KBodoni;color:${c}">${s.map(esc).join('<br>')}</div>`;
    const wallbg = `<div style="inset:0;background:url(${src('assets/bg-plaster.png')}) center/cover;filter:grayscale(1) contrast(.6) brightness(1.55)"></div><div style="inset:0;background:${wall};mix-blend-mode:multiply"></div><div style="inset:0;background:radial-gradient(80% 60% at 28% 20%,rgba(255,255,255,.28),transparent 70%),linear-gradient(120deg,transparent 55%,rgba(0,0,0,.3))"></div>`;
    if (!j.i) return page(wall, wallbg + `<div style="left:0;right:0;top:392px;height:22px;background:linear-gradient(#555,#111 60%,#333);box-shadow:0 26px 20px rgba(0,0,0,.28)"></div>` + j.items.map((q, k) => hanger(210 + k * 165, 388, .8) + shirt(q, `left:${210 + k * 165 - 312}px;top:484px;height:800px;transform:perspective(1500px) rotateY(${[34, 30, 26, 22, 0][k]}deg)`, 0, '18px 26px 18px rgba(0,0,0,.42)')).join('') + T(j.title, `left:60px;top:72px;font:136px/1.02 KBodoni;color:${x.ink}`));
    const grid = `<div style="left:70px;top:130px;width:940px;height:1140px;border:9px solid #17181a;border-radius:6px;background:repeating-linear-gradient(90deg,#17181a 0 6px,transparent 6px 102.4px),repeating-linear-gradient(0deg,#17181a 0 6px,transparent 6px 112px);filter:drop-shadow(20px 26px 7px rgba(0,0,0,.33))"></div>`;
    return page(wall, wallbg + grid + hanger(540, 160, 1.12) + shirt(x, 'left:146px;top:276px;height:1000px', 0, '18px 34px 26px rgba(0,0,0,.5)') + small([x.name + '  ·  ' + code(x)], x.ink));
  };

  // Denai: trail map; the dotted route runs through every slide, one checkpoint per design
  L.denai = j => {
    const x = j.items[Math.max(0, j.i - 1)], [bg, line, ink, acc] = x.map, r = rnd(31 + j.i * 13); let o = '';
    [[180, 260], [900, 520], [240, 1090], [860, 1180]].forEach(([cx, cy]) => { const f = [r() * 6, r() * 6, r() * 6]; for (let k = 1; k < 11; k++) { let d = ''; for (let a = 0; a <= 72; a++) { const t = a / 72 * 6.2832, q = k * 46 * (1 + .2 * Math.sin(2 * t + f[0]) + .12 * Math.sin(3 * t + f[1]) + .05 * Math.sin(5 * t + f[2])); d += `${a ? 'L' : 'M'}${(cx + Math.cos(t) * q * 1.15).toFixed(0)} ${(cy + Math.sin(t) * q * .85).toFixed(0)}`; } o += `<path d="${d}Z" fill=none stroke="${line}" stroke-width=${k % 5 ? 2.4 : 5} />`; } });
    const map = `<svg width=1080 height=1350 style="left:0;top:0;opacity:.75">${o}</svg>${grain(.14, 'multiply')}`;
    const trail = `<svg width=1080 height=1350 style="left:0;top:0"><path d="M${j.i ? -20 : 120} ${j.i ? 1010 : 1130}C200 ${j.i ? 760 : 900} 300 1290 540 1240S820 700 1100 1010" fill=none stroke="${acc}" stroke-width=13 stroke-dasharray="2 30" stroke-linecap=round />${j.i ? '' : `<circle cx=120 cy=1130 r=26 fill="${acc}"/>`}</svg>`;
    if (!j.i) return page(bg, map + trail + T(j.title, `left:62px;top:80px;font-size:158px;line-height:1.02;font-family:KBowlby;color:${ink}`) + shirt(x, 'left:400px;top:600px;height:720px;transform:rotate(7deg)') + logo('left:62px;bottom:50px;width:200px', x.dark ? 'w' : 'k'));
    return page(bg, map + trail + shirt(x, 'left:115px;top:190px;height:1085px', undefined, '0 30px 26px rgba(0,0,0,.42)') + `<div style="left:52px;top:52px;height:104px;padding:0 34px;background:${acc};border-radius:14px;font:58px/104px KBowlby;color:${bg}">CP ${j.i}</div>` + T(x.name, `right:58px;top:70px;font:46px/1.45 KBowlby;color:${ink}`) + T(code(x), `right:58px;bottom:44px;font:32px KBowlby;color:${ink}`));
  };

  // Gelanggang: shirt lying on the court floor, seen from above, with a score strip
  L.gelanggang = j => {
    const x = j.items[Math.max(0, j.i - 1)], [f1, f2] = x.floor, wh = 'stroke="#fff" stroke-width="13" fill="none"';
    const court = { futsal: `<path d="M-20 1080H1100" ${wh}/><path d="M140 1080A400 400 0 0 1 940 1080" ${wh}/><circle cx=540 cy=300 r=12 fill="#fff"/><path d="M80 -20V1370" ${wh}/>`, badminton: `<path d="M110 -20V1370M200 -20V1370M880 -20V1370M970 -20V1370M-20 1120H1100M-20 1235H1100M540 -20V1120M-20 170H1100" ${wh}/>`, handball: `<path d="M-20 1230H1100M60 1230V1080A480 480 0 0 1 1020 1080V1230" ${wh}/><path d="M-60 1000A620 620 0 0 1 1140 1000" ${wh} stroke-dasharray="54 40"/><path d="M470 640H610" ${wh}/>` }[x.sport];
    const floor = `<div style="inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 2px,transparent 2px 9px),radial-gradient(70% 45% at 68% 24%,rgba(255,255,255,.34),transparent),linear-gradient(160deg,${f1},${f2})"></div>${grain(.4)}<svg width=1080 height=1350 style="left:0;top:0;opacity:.93">${court}</svg>`;
    const led = (s, st, z = 60) => `<div class=t style="${st};background:#0c0d10;border-radius:12px;padding:12px 26px 4px;font:${z}px/1 KTeko;letter-spacing:.05em;color:#ffb21e;text-shadow:0 0 16px #ff8a00">${esc(s)}</div>`;
    if (!j.i) return page(f2, floor + j.items.map((q, k) => shirt(q, `left:${[-60, 550, 230, -40, 560][k]}px;top:${[330, 300, 560, 800, 780][k]}px;height:${620}px;transform:rotate(${[-14, 12, 3, 16, -11][k]}deg)`, k % 2, '10px 16px 12px rgba(0,0,0,.45)')).join('') + led(j.title, 'left:60px;right:60px;top:64px;text-align:center', 152));
    return page(f2, floor + shirt(x, `left:474px;top:140px;height:740px;transform:rotate(12deg)`, 0, '12px 18px 14px rgba(0,0,0,.45)') + shirt(x, `left:44px;top:330px;height:960px;transform:rotate(-8deg)`, 1, '14px 22px 16px rgba(0,0,0,.5)') + led(x.sport.toUpperCase(), 'left:52px;top:50px', 84) + led(code(x), 'right:52px;bottom:50px', 54));
  };

  // Urat: black page, thin white frame, one shirt on a hanger
  L.urat = j => {
    const x = j.items[Math.max(0, j.i - 1)], r = rnd(5 + j.i); let v = '';
    const vein = (X, Y, a, w, n) => { let d = `M${X} ${Y}`; for (let k = 0; k < n; k++) { a += (r() - .5) * .9; X += Math.cos(a) * 46; Y += Math.sin(a) * 46; d += `L${X.toFixed(0)} ${Y.toFixed(0)}`; if (w > 2 && r() < .3) vein(X, Y, a + (r() > .5 ? .8 : -.8), w * .55, n >> 1); } v += `<path d="${d}" stroke-width=${w.toFixed(1)} />`; };
    vein(-20, 180, .5, 5, 24); vein(1100, 1180, 3.5, 5, 24); vein(1100, 200, 2.4, 3.4, 16); vein(-20, 1200, -.7, 3.4, 16);
    const bg = `<div style="inset:0;background:radial-gradient(60% 40% at 70% 20%,#2b2b2d,transparent),radial-gradient(60% 40% at 20% 85%,#232326,transparent),#0c0c0d"></div>${grain(.6)}<svg width=1080 height=1350 style="left:0;top:0;opacity:.55;-webkit-mask:radial-gradient(46% 13% at 50% 93%,transparent 55%,#000)" fill=none stroke="${x.vein}" stroke-linejoin=round>${v}</svg>`;
    const wall = `radial-gradient(70% 60% at 40% 30%,${x.room[0]},${x.room[1]})`;
    const w = j.i ? [150, 200, 780, 940] : [150, 200, 780, 940];
    return page('#0c0c0d', bg + logo('left:435px;top:62px;width:210px') + `<div style="left:${w[0]}px;top:${w[1]}px;width:${w[2]}px;height:${w[3]}px;border:3px solid #fff;overflow:hidden;background:${wall}">${j.i ? `<div style="inset:0;clip-path:polygon(38% 0,62% 0,62% 18%,38% 18%)">${hanger(383, 46, .85)}</div>` + shirt(x, 'left:84px;top:136px;height:772px', undefined, '16px 26px 20px rgba(0,0,0,.6)') : shirt(x, 'left:-150px;top:-60px;height:1380px', undefined)}</div>` + `<div class=t style="left:0;right:0;bottom:104px;text-align:center;font:${j.i ? 54 : 66}px KCinzel;color:#fff;letter-spacing:.05em">${esc(j.i ? x.name : j.title)}</div>` + (j.i ? `<div class=t style="left:0;right:0;bottom:56px;text-align:center;font:27px KGrotesk;color:#c9c5bb">${code(x)}</div>` : ''));
  };
  return { katalog: j => L[j.look](j) };
};
