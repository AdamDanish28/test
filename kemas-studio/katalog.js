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

  // Arus: one colour per page, taken from the shirt; the cover is one shirt cut into all five
  L.arus = j => {
    const n = j.items.length, w = 1080 / n;
    if (!j.i) return page('#111', j.items.map((q, k) => `<div style="left:${k * w}px;top:0;width:${w + 1}px;height:1350px;overflow:hidden;background:linear-gradient(180deg,${q.tone[0]},${q.tone[1]})"><img src="${cut(q, 0)}" style="left:${-k * w}px;top:105px;height:1140px;width:1080px;object-fit:contain;filter:drop-shadow(0 26px 26px rgba(0,0,0,.35))"></div>`).join('') + grain(.16));
    const x = j.items[j.i - 1];
    return page(x.tone[0], `<div style="inset:0;background:radial-gradient(70% 50% at 50% 38%,rgba(255,255,255,.3),transparent 75%),linear-gradient(180deg,${x.tone[0]},${x.tone[1]})"></div>` + shirt(x, 'left:50%;top:96px;height:1110px;transform:translateX(-50%)', 0, '0 44px 40px rgba(0,0,0,.36)') + grain(.16) + T(code(x), `left:0;right:0;text-align:center;bottom:52px;font:30px KGrotesk;color:${x.ink}`));
  };

  // Rentak: quiet lookbook page. A close-up of the fabric on top, the whole shirt stepping out of it
  L.rentak = j => {
    const x = j.items[Math.max(0, j.i - 1)], macro = (q, st, im) => `<div style="overflow:hidden;${st}"><img src="${cut(q, 0)}" style="${im}"></div>`;
    if (!j.i) return page(x.wall, macro(x, 'inset:0', 'left:-760px;top:-1560px;height:3300px') + `<div style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.28),transparent 40%)"></div>` + T(j.title, `left:64px;top:60px;font:118px/1 KBodoni;color:#fff4dc`));
    const r = j.i % 2;
    return page(x.wall, macro(x, `${r ? 'left' : 'right'}:0;top:0;width:430px;height:1350px`, 'left:-900px;top:-1500px;height:3000px') + shirt(x, `${r ? 'right' : 'left'}:44px;top:190px;height:960px`, 0, `${r ? -26 : 26}px 40px 34px rgba(30,24,20,.34)`) + T(code(x), `${r ? 'right' : 'left'}:60px;bottom:54px;font:34px KBodoni;color:${x.ink}`));
  };

  // Larat: pale wall, hard window light falling across the shirt
  L.larat = j => {
    const x = j.items[Math.max(0, j.i - 1)], d = [0, 26, -14, 38, 8, -26][j.i];
    const pane = (l, t) => `<div style="left:${l}px;top:${t}px;width:300px;height:470px;background:#fff"></div>`;
    const sun = (o, m) => `<div style="inset:0;overflow:hidden;opacity:${o};mix-blend-mode:${m}"><div style="left:${160 + d * 4}px;top:-120px;width:640px;height:1500px;transform:skew(-24deg,9deg);filter:blur(5px)">${[0, 500, 1000].map(t => pane(0, t) + pane(330, t)).join('')}</div></div>`;
    const wall = `<div style="inset:0;background:linear-gradient(160deg,${x.wall[0]},${x.wall[1]})"></div>${sun(.5, 'soft-light')}${sun(.22, 'normal')}${grain(.18, 'multiply')}`;
    if (!j.i) return page(x.wall[0], wall + j.items.slice(0, 3).map((q, k) => shirt(q, `left:${[-150, 500, 150][k]}px;top:${[470, 470, 540][k]}px;height:${[760, 760, 840][k]}px`, 0, '30px 40px 26px rgba(50,35,25,.34)')).join('') + sun(.2, 'soft-light') + T(j.title, `left:64px;top:64px;font:112px/1.05 KGrotesk;letter-spacing:-.05em;color:${x.ink}`));
    return page(x.wall[0], wall + shirt(x, 'left:50%;top:120px;height:1080px;transform:translateX(-50%)', 0, '44px 52px 26px rgba(50,35,25,.36)') + sun(.32, 'soft-light') + T(code(x), `left:64px;bottom:54px;font:32px KGrotesk;color:${x.ink}`));
  };

  // Pecut: the shirt leaves copies of itself behind, on one loud flat colour
  L.pecut = j => {
    const x = j.items[Math.max(0, j.i - 1)], n = 7, dir = j.i % 2 ? 1 : -1;
    const run = (q, top, h, cx, v, step) => Array.from({ length: n }, (_, k) => { const b = n - 1 - k; return `<img src="${cut(q, v)}" style="left:${cx - b * step * dir}px;top:${top}px;height:${h}px;transform:translateX(-50%);opacity:${b ? (.62 - b * .085).toFixed(2) : 1};${b ? '' : 'filter:drop-shadow(0 30px 30px rgba(0,0,0,.35))'}">`; }).join('');
    if (!j.i) return page(x.bg, run(x, 330, 980, 440, 1, 74) + T(j.title, `left:58px;top:70px;font:italic 178px KAnton;color:${x.ink}`));
    return page(x.bg, run(x, 140, 1060, dir > 0 ? 650 : 430, j.i % 2 ? 1 : 0, 78) + T(code(x), `${dir > 0 ? 'left' : 'right'}:58px;bottom:48px;font:italic 44px KAnton;color:${x.ink}`));
  };

  // Falak: dark studio, one soft light from above
  L.falak = j => {
    const x = j.items[Math.max(0, j.i - 1)], c = x.c;
    const room = `<div style="inset:0;background:radial-gradient(62% 46% at 50% 40%,${c},transparent 78%),#08080a"></div><div style="left:-200px;top:1090px;width:1480px;height:420px;border-radius:50%;background:radial-gradient(closest-side,${c},transparent);opacity:.55"></div>`;
    const fade = `<div style="inset:0;background:linear-gradient(180deg,transparent 52%,rgba(8,8,10,.62) 92%),radial-gradient(75% 65% at 50% 42%,transparent 55%,rgba(8,8,10,.6))"></div>`;
    if (!j.i) return page('#08080a', room + [[3, 0, -330, 620], [4, 0, 330, 620], [1, 0, -180, 760], [2, 0, 180, 760], [0, 0, 0, 920]].map(([k, v, dx, h]) => `<img src="${cut(j.items[k], v)}" style="left:${540 + dx}px;top:${1190 - h}px;height:${h}px;transform:translateX(-50%);filter:brightness(${h < 700 ? .72 : h < 900 ? .92 : 1.12}) drop-shadow(0 20px 40px #000)">`).join('') + fade + T(j.title, 'left:0;right:0;text-align:center;top:84px;font:92px KUnbounded;color:#f3ead6'));
    return page('#08080a', room + `<img src="${cut(x, 0)}" style="left:50%;top:110px;height:1090px;transform:translateX(-50%);filter:brightness(1.12) contrast(1.05) drop-shadow(0 40px 50px #000)">` + fade + T(code(x), 'left:0;right:0;text-align:center;bottom:50px;font:26px KUnbounded;color:#f3ead6'));
  };

  // Kota: product sheet, four tiles: the back, the front, and two close-ups
  L.kota = j => {
    const box = (l, t, w, h, bg, im) => `<div style="left:${l}px;top:${t}px;width:${w}px;height:${h}px;overflow:hidden;background:${bg}">${im}</div>`, G = 18;
    const im = (q, v, st, f = 'drop-shadow(0 22px 20px rgba(0,0,0,.3))') => `<img src="${cut(q, v)}" style="filter:${f};${st}">`;
    if (!j.i) { const w = (1080 - 3 * G) / 2, h = (1350 - 4 * G) / 3; const cell = (k, c) => [G + (k % 2) * (w + G), G + (k / 2 | 0) * (h + G), w, h];
      return page(j.items[0].paper, j.items.map((q, k) => box(...cell(k), q.tile[k % 2], im(q, 1, `left:50%;top:-150px;height:900px;transform:translateX(-50%)`, 'none'))).join('') + box(...cell(5), j.items[0].ink, '') + T(j.title, `left:${G * 2 + w + 36}px;bottom:${G + 34}px;font:64px/1.05 KGrotesk;letter-spacing:-.04em;color:${j.items[0].paper}`)); }
    const x = j.items[j.i - 1], L1 = 700, H1 = 880;
    return page(x.paper, box(G, G, L1, H1, x.tile[0], im(x, 1, 'left:50%;top:44px;height:800px;transform:translateX(-50%)')) + box(G * 2 + L1, G, 1080 - L1 - 3 * G, H1, x.tile[1], im(x, 0, 'left:-250px;top:60px;height:1240px', 'none'))
      + box(G, G * 2 + H1, 1080 - L1 - 3 * G, 1350 - H1 - 3 * G, x.tile[1], im(x, 0, 'left:50%;top:26px;height:380px;transform:translateX(-50%)')) + box(G * 2 + 1080 - L1 - 3 * G, G * 2 + H1, L1, 1350 - H1 - 3 * G, x.tile[0], im(x, 1, 'left:50%;top:-560px;height:1500px;transform:translateX(-50%)', 'none'))
      + T(code(x), `left:${G + 26}px;top:${G + 24}px;font:30px KGrotesk;color:${x.ink}`));
  };

  // Pusaka: two-colour page, back above and front below, both whole (never cut Arabic words)
  L.pusaka = j => {
    const x = j.items[Math.max(0, j.i - 1)];
    const ground = q => `<div style="left:0;top:0;width:540px;height:1350px;background:${q.two[0]}"></div><div style="left:540px;top:0;width:540px;height:1350px;background:${q.two[1]}"></div>${grain(.2)}`;
    if (!j.i) return page(x.two[0], ground(x) + shirt(j.items[1], 'left:-330px;top:300px;height:1000px') + shirt(j.items[2], 'left:640px;top:300px;height:1000px') + shirt(x, 'left:50%;top:360px;height:960px;transform:translateX(-50%)', 0, '0 34px 44px rgba(0,0,0,.6)') + T(j.title, 'left:0;right:0;text-align:center;top:84px;font:100px/1.05 KCinzel;color:#f6e8c8'));
    return page(x.two[0], ground(x) + shirt(x, 'left:760px;top:84px;height:800px;transform:translateX(-50%)', 1, '0 30px 30px rgba(0,0,0,.42)') + shirt(x, 'left:392px;top:352px;height:900px;transform:translateX(-50%)', 0, '14px 34px 34px rgba(0,0,0,.55)') + T(code(x), `right:60px;bottom:54px;font:32px KCinzel;color:${x.two[2]}`));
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
