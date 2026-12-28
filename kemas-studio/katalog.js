// Design catalogue carousels: every collection has its own poster style. Slide 0 is the cover, then one design per slide.
// Job: {template:'katalog', look, i (0 = cover), items:[{k, a, b?, view, name, ...}], title, note}
module.exports = ({ src, esc, lines, LOGO }) => {
  const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const ff = { anton: 'Anton', shrikhand: 'Shrikhand', 'chakra-petch': 'Chakra', 'alfa-slab-one': 'Alfa', yellowtail: 'Yellowtail', unbounded: 'Unbounded', 'bodoni-moda': 'Bodoni', 'bowlby-one': 'Bowlby', teko: 'Teko', cinzel: 'Cinzel', 'space-grotesk': 'Grotesk', 'pirata-one': 'Pirata', graduate: 'Graduate', 'black-ops-one': 'Ops', 'squada-one': 'Squada', 'russo-one': 'Russo' };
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
  // Kad: white card with a big title, both views cut out like stickers, giant words down the sides
  L.kad = j => {
    const x = j.items[Math.max(0, j.i - 1)], c = x.c, st = 'drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 26px 22px rgba(0,0,0,.35))';
    const stick = (q, v, s) => `<img src="${cut(q, v)}" style="filter:${st};${s}">`;
    const side = (s, p) => `<div class=t style="${p};font:210px/1 KAnton;color:${c};opacity:.42;writing-mode:vertical-rl">${s}</div>`;
    const bg = `<div style="inset:0;background:linear-gradient(165deg,#f4f7f8 8%,${c} 96%)"></div><div class=t style="right:-90px;top:-150px;font:640px/1 KAnton;color:${c};filter:blur(16px);opacity:.5">K</div><div class=t style="left:-80px;bottom:-190px;font:640px/1 KAnton;color:#fff;filter:blur(16px);opacity:.35">A</div>`;
    const card = `<div style="left:190px;top:120px;width:700px;height:1090px;background:#fff;border-radius:0 0 350px 350px;box-shadow:0 30px 60px rgba(0,0,0,.22);overflow:hidden"><div style="left:26px;top:270px;width:648px;height:794px;border-radius:0 0 324px 324px;background:linear-gradient(rgba(255,255,255,.28) 2px,transparent 2px) 0 40px/108px 108px,linear-gradient(90deg,rgba(255,255,255,.28) 2px,transparent 2px) 0 0/108px 108px,${c}"></div></div>`;
    const frame = `<div style="left:84px;top:44px;right:84px;bottom:44px;border:5px solid #fff"></div>`;
    const title = T(j.i ? x.name : j.title, `left:190px;width:700px;top:150px;text-align:center;font:${j.i ? x.fs || 200 : 158}px/1 KAnton;color:${c}`);
    const pics = j.i ? stick(x, 1, 'left:508px;top:396px;height:700px') + stick(x, 0, 'left:28px;top:500px;height:710px')
      : stick(j.items[3], 0, 'left:-30px;top:430px;height:640px') + stick(j.items[2], 0, 'left:610px;top:430px;height:640px') + stick(x, 0, 'left:236px;top:440px;height:790px');
    return page('#fff', bg + side('KEMAS', 'left:-46px;top:90px') + side('APPAREL', 'right:-46px;bottom:60px') + frame + card + title + pics + (j.i ? T(code(x), 'left:0;right:0;text-align:center;bottom:66px;font:34px KAnton;letter-spacing:.06em;color:#fff') : ''));
  };

  // Panel: grid paper fading to dark, a thick coloured frame with a tab, front above and back below on the diagonal
  L.panel = j => {
    const x = j.items[Math.max(0, j.i - 1)], c = x.c;
    const bg = `<div style="inset:0;background:linear-gradient(#0002 2px,transparent 2px) 0 30px/90px 90px,linear-gradient(90deg,#0002 2px,transparent 2px) 0 0/90px 90px,#fbfbfa"></div><div style="inset:0;background:linear-gradient(transparent 46%,#0d0e10 94%)"></div>`;
    const P = `M100 90H700Q740 90 740 130V190Q740 230 780 230H940Q980 230 980 270V1190Q980 1230 940 1230H100Q60 1230 60 1190V130Q60 90 100 90ZM150 300Q104 300 104 346V800Q104 846 150 846H190Q236 846 236 892V1130Q236 1176 282 1176H890Q936 1176 936 1130V346Q936 300 890 300Z`;
    const frame = `<svg width=1080 height=1350 style="left:20px;top:0;filter:drop-shadow(0 20px 24px rgba(0,0,0,.35))"><path d="${P}" fill="${c}" fill-rule=evenodd /></svg><svg width=130 height=130 viewBox="0 0 100 100" style="left:838px;top:78px" fill=none stroke="#111" stroke-width=13><path d="M84 14L20 80M18 28V82H72"/></svg>`;
    const title = T(j.i ? x.name : j.title, `left:122px;width:${j.i ? 600 : 610}px;top:116px;font:${j.i ? 150 : 150}px/1 KSquada;color:#fff`);
    const pics = j.i ? shirt(x, 'left:470px;top:560px;height:700px', 1, '0 26px 26px rgba(0,0,0,.5)') + shirt(x, 'left:70px;top:290px;height:700px', 0, '0 26px 26px rgba(0,0,0,.45)')
      : shirt(j.items[4], 'left:36px;top:300px;height:600px', 0) + shirt(j.items[2], 'left:560px;top:380px;height:600px', 0) + shirt(x, 'left:240px;top:520px;height:740px', 0, '0 26px 34px rgba(0,0,0,.6)');
    return page('#fff', bg + frame + title + pics + (j.i ? T(code(x), 'left:0;right:0;text-align:center;bottom:42px;font:44px KSquada;letter-spacing:.06em;color:#fff') : ''));
  };

  // Rel: grey studio, shirts hanging from two steel rods at different depths
  L.rel = j => {
    const x = j.items[Math.max(0, j.i - 1)];
    const room = `<div style="inset:0;background:radial-gradient(70% 50% at 52% 36%,#8b8a87,transparent 80%),linear-gradient(#4b4a49 0 78%,#2c2b2b 80%,#6d6b69 100%)"></div>${grain(.22)}<div style="left:40px;top:40px;right:40px;bottom:40px;border:2px solid rgba(255,255,255,.45)"></div>`;
    const rod = (y, l, w, h = 14) => `<div style="left:${l}px;top:${y}px;width:${w}px;height:${h}px;border-radius:9px;background:linear-gradient(#fafafa,#85868a 45%,#3b3c3f);box-shadow:0 16px 14px rgba(0,0,0,.3)"></div>`;
    const wire = (cx, y, s) => `<svg style="left:${cx - 150 * s}px;top:${y - 8}px" width=${300 * s} height=${190 * s} viewBox="0 0 300 190" fill=none stroke="#17181a" stroke-linecap=round><path stroke-width=9 d="M150 92V60Q150 46 164 38Q184 24 172 9Q160 -3 144 6"/><path stroke-width=17 d="M150 92L262 168M150 92L38 168"/></svg>`;
    const hang = (q, cx, y, h, v, f = '') => wire(cx, y, h / 760) + `<img src="${cut(q, v)}" style="left:${cx}px;top:${y + h * .135}px;height:${h}px;transform:translateX(-50%);filter:${f} drop-shadow(0 34px 26px rgba(0,0,0,.5))">`;
    if (!j.i) return page('#555', room + rod(420, 0, 1080) + j.items.slice(1).map((q, k) => hang(q, [70, 1010, 270, 810][k], 420, 640, 0, `brightness(${k < 2 ? .74 : .88})`)).join('') + hang(x, 540, 420, 740, 0, 'brightness(1.08)') + T(j.title, 'left:84px;top:96px;font:210px/1 KTeko;color:#fff'));
    return page('#555', room + rod(168, 420, 660, 12) + hang(x, 745, 168, 720, 1, 'brightness(.9)') + rod(300, 0, 545, 16) + hang(x, 352, 300, 820, 0, 'brightness(1.08)') + `<div style="left:120px;top:1262px;width:840px;height:34px;border-radius:50%;background:#000;opacity:.4;filter:blur(18px)"></div>` + T(code(x), 'right:76px;bottom:64px;font:44px KTeko;color:#fff'));
  };

  // Gantung: one shirt on a wooden hanger against a ribbed metal wall
  L.gantung = j => {
    const x = j.items[Math.max(0, j.i - 1)], w = x.wall;
    const wall = `<div style="inset:0;background:${w}"></div><div style="inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.15) 0 4px,rgba(255,255,255,.03) 10px 78px,rgba(0,0,0,.72) 88px 100px,rgba(0,0,0,.28) 116px 134px,rgba(255,255,255,.15) 135px)"></div><div style="inset:0;background:url(${src('assets/bg-plaster.png')}) center/cover;filter:grayscale(1);mix-blend-mode:overlay;opacity:.45"></div>${[[130, 210], [940, 210], [130, 1010], [940, 1010]].map(([a, b]) => `<div style="left:${a}px;top:${b}px;width:17px;height:17px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#aaa,#222 70%);box-shadow:3px 5px 5px #000a"></div>`).join('')}<div style="inset:0;background:radial-gradient(70% 60% at 34% 24%,rgba(255,255,255,.2),transparent 70%),linear-gradient(125deg,transparent 50%,rgba(0,0,0,.5))"></div>`;
    const nail = `<div style="left:530px;top:86px;width:22px;height:22px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ddd,#444 75%);box-shadow:5px 9px 8px #000b"></div>`;
    if (!j.i) return page(w, wall + `<div style="left:0;top:330px;width:1080px;height:500px">` + hanger(540, -10, 1.05) + `</div>` + shirt(x, 'left:50%;top:430px;height:960px;transform:translateX(-50%)', 0, '30px 40px 26px rgba(0,0,0,.65)') + T(j.title, `left:64px;top:66px;font:98px/1 KBowlby;color:#fff`));
    return page(w, wall + nail + hanger(540, 86, 1.12) + shirt(x, 'left:50%;top:196px;height:1040px;transform:translateX(-50%) rotate(-1deg)', j.i % 2 ? 0 : 1, '34px 44px 26px rgba(0,0,0,.65)') + T(code(x), 'right:54px;bottom:44px;font:34px KBowlby;color:#fff'));
  };

  // Langit: open sky, a rush of blur below, giant blackletter running off the page
  L.langit = j => {
    const x = j.items[Math.max(0, j.i - 1)], s = x.sky, r = rnd(11 + j.i * 7);
    let blob = ''; for (let k = 0; k < 46; k++) blob += `<div style="left:${(r() * 1300 - 150).toFixed(0)}px;top:${(1010 + r() * 330).toFixed(0)}px;width:${(180 + r() * 420).toFixed(0)}px;height:${(20 + r() * 70).toFixed(0)}px;border-radius:50%;background:${s.land[r() * s.land.length | 0]};opacity:.75"></div>`;
    const sky = `<div style="inset:0;background:linear-gradient(${s.top},${s.mid} 62%,${s.low})"></div><div style="inset:-60px;background:url(${src('assets/bg-clouds.png')}) center/cover;mix-blend-mode:screen;filter:contrast(3.2) brightness(.62) blur(10px);opacity:.5"></div><div style="inset:0;filter:blur(20px);transform:rotate(-4deg) scale(1.08)">${blob}</div><div style="inset:0;background:radial-gradient(60% 40% at 82% 12%,rgba(255,255,255,.55),transparent 70%)"></div>`;
    const W = (t, st, c) => `<div class=t style="left:0;right:0;text-align:center;font:${st};color:${c};white-space:nowrap">${t}</div>`;
    const [a, b] = j.i ? [x.day, ''] : j.title.split('\n');
    const words = j.i ? `<div style="left:0;right:0;top:-24px;height:420px">${W(a, `${x.fs || 390}px/1 KPirata`, s.ink)}</div>` : `<div style="left:0;right:0;top:-10px;height:400px">${W(a, '430px/1 KPirata', s.ink)}</div><div style="left:0;right:0;bottom:-60px;height:430px">${W(b, '430px/1 KPirata', s.ink2)}</div>`;
    const body = hanger(540, j.i ? 296 : 268, .8) + `<img src="${cut(x, 1)}" style="left:50%;top:${j.i ? 374 : 346}px;height:${j.i ? 870 : 770}px;transform:translateX(-50%) rotate(${[2, -2, 2, -1.5, 2, -2][j.i]}deg);filter:drop-shadow(0 40px 34px rgba(10,30,60,.42))">`;
    return page(s.mid, sky + (j.i ? words + body : words.split('<div style="left:0;right:0;bottom')[0] + body + '<div style="left:0;right:0;bottom' + words.split('<div style="left:0;right:0;bottom')[1]) + grain(.18) + (j.i ? T(code(x), 'left:0;right:0;text-align:center;bottom:44px;font:46px KPirata;color:#fff;text-shadow:0 2px 14px #0008') : ''));
  };

  // Nombor: name and number lettering sheet on a soft blurred colour
  L.nombor = j => {
    const x = j.items[Math.max(0, j.i - 1)], f = `K${x.f}`, bold = q => q.f === 'Graduate' ? '-webkit-text-stroke:.035em currentColor;' : '', C = `left:0;right:0;text-align:center;${j.i ? bold(x) : ''}`;
    const bg = `<div style="inset:0;background:radial-gradient(60% 34% at 18% 30%,${x.bg[1]},transparent),radial-gradient(70% 30% at 88% 62%,${x.bg[1]},transparent),radial-gradient(60% 26% at 30% 96%,${x.bg[1]},transparent),${x.bg[0]}"></div>${grain(.2)}`;
    if (!j.i) return page(x.bg[0], bg + j.items.map((q, k) => `<div class=t style="left:${[70, 390, 710, 230, 550][k]}px;width:300px;text-align:center;top:${k < 3 ? 450 : 780}px;font:${q.cs || 330}px/1 K${q.f};color:${x.ink};${bold(q)}">${k + 1}</div>`).join('') + T(j.title, `${C}top:130px;font:128px/1.05 KSquada;color:${x.ink}`) + logo('left:450px;bottom:70px;width:180px'));
    return page(x.bg[0], bg + T(x.nm, `${C}top:112px;font:${x.s[0]}px/1 ${f};color:${x.ink}`) + T(x.no, `${C}top:250px;font:${x.s[1]}px/1 ${f};color:${x.ink}`) + `<div style="left:330px;top:776px;width:420px;height:76px;background:${x.bar}"></div>` + T('FONT ' + j.i, `${C}top:790px;font:48px/1 ${f};color:${x.barink || '#fff'}`) + T('ABCDEFGHIJKLM\nNOPQRSTUVWXYZ', `${C}top:912px;font:${x.s[2]}px/1.12 ${f};color:${x.ink}`) + T('1234567890', `${C}top:1146px;font:${x.s[2] * 1.15}px/1 ${f};color:${x.ink}`));
  };

  // Tag: a giant black woven label sewn on the shirt's own fabric colour
  L.tag = j => {
    const x = j.items[Math.max(0, j.i - 1)];
    const cloth = `<div style="inset:0;background:${x.c}"></div><div style="inset:0;background:repeating-linear-gradient(45deg,rgba(255,255,255,.07) 0 3px,transparent 3px 8px),repeating-linear-gradient(-45deg,rgba(0,0,0,.13) 0 2px,transparent 2px 8px)"></div><div style="inset:-80px;filter:blur(34px);background:linear-gradient(112deg,transparent 12%,rgba(0,0,0,.34) 20%,rgba(255,255,255,.2) 27%,transparent 40%,rgba(0,0,0,.26) 58%,rgba(255,255,255,.16) 65%,transparent 80%)"></div>${grain(.2)}`;
    const label = (st, w, h, body) => { const e = Math.round(w * .022); return `<div style="${st};width:${w}px;height:${h}px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.055) 0 2px,transparent 2px 5px),repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 2px,transparent 2px 4px),#101113;border-radius:${e / 2}px;box-shadow:0 ${e}px ${e * 1.6}px rgba(0,0,0,.5),inset 0 0 0 2px #2b2c30"><div style="inset:${e}px;border:${Math.max(3, e / 3.4)}px dashed rgba(240,236,224,.62);border-radius:4px"></div>${body}</div>`; };
    if (!j.i) return page(x.c, cloth + label('left:70px;top:370px;transform:rotate(-4deg)', 940, 430, logo('left:130px;width:680px;top:50%;transform:translateY(-50%)')) + T(j.title, 'left:80px;bottom:76px;font:132px/1 KSquada;color:#fff'));
    return page(x.c, cloth + shirt(x, 'left:486px;top:64px;height:765px', 1, '0 26px 24px rgba(0,0,0,.42)') + shirt(x, 'left:2px;top:362px;height:860px', 0, '0 34px 30px rgba(0,0,0,.5)') + label('right:56px;bottom:66px;transform:rotate(-4deg)', 330, 132, T(code(x), 'left:0;right:0;text-align:center;top:39px;font:56px/1 KSquada;letter-spacing:.04em;color:#f3efe2')));
  };

  // Cip: paint colour cards, one shirt per colour
  L.cip = j => {
    const chip = (q, s, st, both) => `<div style="${st};width:${860 * s}px;height:${1190 * s}px;background:#fdfcf8;border-radius:${22 * s}px;box-shadow:0 ${26 * s}px ${44 * s}px rgba(40,30,20,.3);overflow:hidden"><div style="left:0;top:0;right:0;height:${930 * s}px;background:${q.c}"></div>${both ? shirt(q, `left:${392 * s}px;top:${60 * s}px;height:${600 * s}px`, 1, '0 18px 18px rgba(0,0,0,.3)') + shirt(q, `left:${24 * s}px;top:${190 * s}px;height:${710 * s}px`, 0, '0 24px 22px rgba(0,0,0,.36)') : shirt(q, `left:${110 * s}px;top:${60 * s}px;height:${815 * s}px`, 0, '0 18px 18px rgba(0,0,0,.34)')}<div class=t style="left:${46 * s}px;top:${976 * s}px;font:${104 * s}px/1 KUnbounded;font-weight:700;letter-spacing:-.05em;color:#17171a">${q.name}</div><div class=t style="left:${50 * s}px;top:${1098 * s}px;font:${36 * s}px/1 KGrotesk;color:#17171a">${q.k}</div></div>`;
    const x = j.items[Math.max(0, j.i - 1)], desk = `<div style="inset:0;background:${j.i ? x.d : '#ded6c8'}"></div>${grain(.18)}`;
    if (!j.i) return page('#ded6c8', desk + j.items.map((q, k) => chip(q, .45, `left:${k % 2 ? 572 : 112}px;top:${k < 2 ? 206 : 772}px;transform:rotate(${[-2, 1.6, 1.4, -1.8][k]}deg)`)).join('') + T(j.title, 'left:0;right:0;text-align:center;top:70px;font:84px/1 KUnbounded;font-weight:700;letter-spacing:-.05em;color:#17171a'));
    return page(x.d, desk + chip(x, 1, `left:110px;top:80px;transform:rotate(${[0, -2, 1.6, -1.4, 2][j.i]}deg)`, 1));
  };

  // Lif: a lift opens floor by floor; the mirror at the back shows the back of the shirt
  L.lif = j => {
    const x = j.items[Math.max(0, j.i - 1)], g = j.i ? 700 : 360, l = 540 - g / 2;
    const steel = (a, w, o) => `<div style="left:${a}px;top:250px;width:${w}px;height:960px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 1px,transparent 1px 4px),linear-gradient(180deg,rgba(255,255,255,.12),transparent 40%,rgba(0,0,0,.22)),linear-gradient(90deg,#96989c,#b9bbbe 45%,#aaacb0 80%,#8a8c90)"></div>`;
    const inside = `<div style="left:140px;top:250px;width:800px;height:960px;background:linear-gradient(#f3e3c4,#b89a6c 74%,#4a3a2a 74.2%,#6b563d)"></div><div style="left:200px;top:300px;width:680px;height:560px;background:linear-gradient(135deg,#dfe3e1,#aeb7b6 45%,#e6e9e6 60%,#a3adad);box-shadow:inset 0 0 0 6px #8a744f,inset 0 0 50px #0005"></div><div style="left:140px;top:250px;width:800px;height:26px;background:#fffbe9;box-shadow:0 0 70px 26px #fff3c8"></div>`;
    const wall = `<div style="inset:0;background:linear-gradient(90deg,#1b1d20,#33363a 30%,#2a2c30 70%,#17181b)"></div>${grain(.2)}`;
    const mask = `<svg width=1080 height=1350 style="left:0;top:0"><defs><linearGradient id=lw><stop offset=0 stop-color="#1b1d20"/><stop offset=.3 stop-color="#33363a"/><stop offset=.7 stop-color="#2a2c30"/><stop offset=1 stop-color="#17181b"/></linearGradient></defs><path fill="url(#lw)" fill-rule=evenodd d="M0 0H1080V1350H0ZM140 250V1210H940V250Z"/><path d="M126 1210V236H954V1210" fill=none stroke="#b9bbbf" stroke-width=28 /><path d="M100 1210H980V1232H100Z" fill="#8c8e92"/></svg><div style="left:0;top:1232px;width:1080px;height:118px;background:linear-gradient(#5a5650,#2b2926)"></div>`;
    const disp = `<div style="left:${j.i ? 430 : 780}px;top:70px;width:220px;height:110px;background:#0a0a0b;border-radius:12px;box-shadow:inset 0 0 0 4px #55585d"></div><div class=t style="left:${j.i ? 430 : 780}px;width:220px;top:84px;text-align:center;font:88px/1 KChakra;color:#ff5a2b;text-shadow:0 0 22px #ff5a2b">${j.i || 'G'}</div>`;
    const doors = steel(140, l - 140) + steel(l + g, 940 - l - g, 1) + `<div style="left:${l - 5}px;top:250px;width:6px;height:960px;background:#2a2b2e"></div><div style="left:${l + g}px;top:250px;width:6px;height:960px;background:#2a2b2e"></div>`;
    const mirror = j.i ? `<div style="left:206px;top:306px;width:668px;height:548px;overflow:hidden"><img src="${cut(x, 1)}" style="left:318px;top:26px;height:560px;opacity:.86;filter:brightness(.92) blur(.6px)"></div>` : '';
    const body = j.i ? shirt(x, 'left:212px;top:440px;height:740px', 0, '0 34px 26px rgba(0,0,0,.5)') : shirt(x, 'left:50%;top:380px;height:760px;transform:translateX(-50%)', 0, '0 30px 26px rgba(0,0,0,.5)');
    return page('#222', wall + inside + mirror + body + doors + mask + disp + (j.i ? T(code(x), 'left:0;right:0;text-align:center;bottom:36px;font:46px KChakra;color:#fff') : T(j.title, 'left:112px;top:78px;font:104px/1 KChakra;color:#fff')));
  };

  // Gerbang: plaster arches in afternoon sun
  L.gerbang = j => {
    const x = j.items[Math.max(0, j.i - 1)];
    const arch = (l, t, w, h, c, body) => `<div style="left:${l}px;top:${t}px;width:${w}px;height:${h}px;border-radius:${w / 2}px ${w / 2}px 0 0;background:linear-gradient(100deg,rgba(0,0,0,.3),transparent 34%),${c};box-shadow:inset 34px 26px 44px rgba(0,0,0,.36),inset -10px 0 0 rgba(255,255,255,.22);overflow:hidden">${body}</div>`;
    const wall = c => `<div style="inset:0;background:${c}"></div><div style="inset:0;background:url(${src('assets/bg-plaster.png')}) center/cover;filter:grayscale(1);mix-blend-mode:soft-light;opacity:.7"></div>`;
    const sun = `<div style="inset:0;clip-path:polygon(0 0,62% 0,100% 58%,100% 100%,46% 100%,0 34%);background:linear-gradient(135deg,rgba(255,244,214,.5),rgba(255,236,190,.2));mix-blend-mode:soft-light;opacity:.55"></div><div style="inset:0;background:url(${src('assets/bg-leaves.png')}) center/cover;filter:grayscale(1) contrast(1.6) blur(5px);mix-blend-mode:multiply;opacity:.24"></div>`;
    const floor = c => `<div style="left:0;right:0;top:1190px;height:160px;background:linear-gradient(rgba(0,0,0,.26),rgba(0,0,0,.06)),${c}"></div>`;
    const S0 = '-26px 30px 24px rgba(40,20,10,.42)';
    if (!j.i) return page(x.w, wall(x.w) + [0, 1, 2].map(k => arch(60 + k * 330, 460, 300, 730, j.items[k].n, '')).join('') + floor(x.w) + sun + [0, 1, 2].map(k => shirt(j.items[k], `left:${210 + k * 330}px;top:690px;height:410px;transform:translateX(-50%)`, 0, S0)).join('') + T(j.title, 'left:64px;top:92px;font:150px/1 KBodoni;color:#3a1a14'));
    return page(x.w, wall(x.w) + arch(520, 90, 490, 1100, x.n, shirt(x, 'left:50%;top:230px;height:640px;transform:translateX(-50%)', 1, S0)) + floor(x.w) + sun + shirt(x, 'left:26px;top:330px;height:880px', 0, S0) + T(code(x), 'left:64px;bottom:60px;font:52px KBodoni;color:' + (x.ink || '#fff')));
  };
  return { katalog: j => L[j.look](j) };
};
