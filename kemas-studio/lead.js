// Posts that start a conversation (from 100 posts on, owner 28 Dec 2026), and the story frames. One message per picture.
module.exports = ({ src, esc, lines, brand }) => {
  const x = {}, ff = (n, f) => `@font-face{font-family:${n};src:url(${src(`assets/fonts/kat/${f}.woff2`)})}`;
  const css = `<style>${ff('LBodoni', 'bodoni-moda')}${ff('LAnton', 'anton')}${ff('LGrotesk', 'space-grotesk')}${ff('LUnb', 'unbounded')}${ff('LSlab', 'alfa-slab-one')}${ff('LGrad', 'graduate')}.q *{position:absolute}.q span,.q br{position:static}.q .t{line-height:1;white-space:nowrap}</style>`;
  const page = (bg, b) => `${css}<div class="p q" style="background:${bg}">${b}</div>`;
  const T = (s, st) => `<div class=t style="${st}">${lines(s).map(l => `<span data-fit>${l}</span>`).join('<br>')}</div>`;
  const im = (s, st, sh = '0 34px 34px rgba(0,0,0,.35)') => `<img src="${src(s)}" style="object-fit:contain;filter:drop-shadow(${sh});${st}">`;
  const at = (c, st = 'left:70px;bottom:56px') => T(brand.handle, `${st};font:700 32px/1 'Public Sans';color:${c}`);
  // One question, one huge answer
  x.soal = j => page(j.bg, T(j.q, `left:64px;top:70px;padding:30px 42px;border-radius:44px 44px 44px 10px;background:#fff;color:#16130f;font:600 50px/1.15 'Public Sans'`)
    + (j.image ? im(j.image, j.pos || 'left:190px;top:450px;width:860px;height:860px') : '')
    + T(j.a, `left:${j.image ? 60 : 64}px;top:${j.top || 220}px;font:${j.size || 330}px/1 LAnton;color:${j.ink || '#fff'}`) + at(j.ink || '#fff'));
  // A mood in the customer's words, the shirt very large
  x.nak = j => page(`radial-gradient(90% 70% at 60% 45%,${j.c[0]},${j.c[1]})`, (j.image ? im(j.image, `left:50%;transform:translateX(-50%) rotate(${j.rot || 0}deg);top:430px;height:1060px;width:auto;max-width:none`, '0 50px 60px rgba(0,0,0,.45)') : '')
    + T(j.t, `left:64px;top:${j.image ? 84 : 420}px;font:italic ${j.size || 150}px/1.02 LBodoni;color:${j.ink || '#fff'}`) + (j.image ? '' : at(j.ink || '#fff')));
  // Paper form with boxes to tick
  x.borang = j => page('#c9d6cf', `<div style="left:80px;top:80px;width:920px;height:1190px;background:#fffef9;box-shadow:0 26px 50px rgba(20,40,30,.28);transform:rotate(-1.2deg)"></div>`
    + T(j.t, `left:150px;top:160px;font:700 92px/1.04 LGrotesk;letter-spacing:-.03em;color:#17211c`)
    + j.rows.map((r, i) => `<div style="left:152px;top:${620 + i * 130}px;width:72px;height:72px;border:6px solid #17211c;border-radius:10px"></div>` + T(r, `left:266px;top:${626 + i * 130}px;font:500 60px/1 LGrotesk;color:#17211c`)).join('')
    + `<svg width=120 height=110 viewBox="0 0 120 110" style="left:146px;top:${584 + j.tick * 130}px" fill=none stroke="#1f5fd6" stroke-width=13 stroke-linecap=round stroke-linejoin=round><path d="M16 62Q34 72 46 94Q66 40 108 10"/></svg>` + at('#17211c', 'left:150px;bottom:140px'));
  // A message to copy, with blanks to fill
  x.salin = j => page('#ff7a59', T(j.t, `left:64px;top:76px;font:${j.size || 210}px/1.04 LAnton;color:#fff`)
    + `<div style="left:64px;right:64px;top:590px;height:560px;background:#fff;border-radius:64px 64px 14px 64px;box-shadow:0 30px 50px rgba(120,30,10,.28)"></div>`
    + j.rows.map((r, i) => T(r, `left:122px;top:${655 + i * 112}px;font:600 56px/1 'Public Sans';color:#241712`) + (i ? `<div style="left:${j.at[i]}px;right:122px;top:${708 + i * 112}px;height:5px;border-radius:3px;background:#ffb7a3"></div>` : '')).join('') + at('#fff'));
  // An empty shirt waiting for a name, with a text cursor
  x.nama = j => page('radial-gradient(80% 70% at 50% 45%,#ff9ec4,#e2528d)', im(j.image, 'left:50%;transform:translateX(-50%);top:150px;height:1300px;width:auto;max-width:none', '0 50px 60px rgba(90,10,50,.4)')
    + T(j.t, `left:0;right:0;text-align:center;top:560px;font:${j.size || 78}px/1.15 LGrad;color:#3b2a1a`) + `<div style="left:${j.cur[0]}px;top:${j.cur[1]}px;width:8px;height:88px;background:#e2528d"></div>`);
  // Old paper notice
  x.dicari = j => page('#5b3d26', `<div style="inset:44px;background:radial-gradient(75% 75% at 50% 45%,#f1dfb8,#d9ba82);box-shadow:0 24px 40px rgba(0,0,0,.45);transform:rotate(${j.rot || -1}deg)"></div>`
    + T(j.t || 'DICARI', `left:0;right:0;text-align:center;top:115px;font:${j.big || 212}px/1 LSlab;color:#3a2213`)
    + (j.image ? `<div style="left:215px;top:375px;width:650px;height:600px;border:7px solid #3a2213;background:#c79f63;overflow:hidden">${im(j.image, 'left:50%;transform:translateX(-50%);top:36px;height:760px;width:auto;max-width:none;filter:sepia(.55) contrast(1.05)')}</div>` : '')
    + T(j.s, `left:0;right:0;text-align:center;top:${j.image ? 1035 : 560}px;font:${j.size || 78}px/1.2 LSlab;color:#3a2213`) + at('#3a2213', 'left:0;right:0;text-align:center;bottom:84px'));
  // Two shirts cut down the middle into one
  x.belah = j => page(`linear-gradient(90deg,${j.c[0]} 50%,${j.c[1]} 50%)`, j.shirts.map((s, i) => `<div style="top:0;bottom:0;width:540px;left:${i * 540}px;overflow:hidden"><img src="${src(s)}" style="max-width:none;width:900px;top:230px;left:${i ? -450 : 90}px"></div>`).join('')
    + j.t.map((t, i) => T(t, `${i ? 'right' : 'left'}:60px;top:80px;font:${j.size || 120}px/1 ${i ? 'LUnb;font-weight:900;letter-spacing:-.05em' : 'LBodoni'};color:${j.ink[i]}`)).join(''));
  // A torn-off calendar page behind the shirt
  x.kalendar = j => page(j.bg, `<div style="left:110px;top:90px;width:860px;height:1010px;background:#fffdf6;border-radius:18px;box-shadow:0 30px 50px rgba(0,0,0,.28)"></div><div style="left:110px;top:90px;width:860px;height:190px;background:${j.head};border-radius:18px 18px 0 0"></div>`
    + [300, 740].map(l => `<div style="left:${l}px;top:52px;width:40px;height:96px;border-radius:20px;background:#22201c"></div>`).join('')
    + T(j.day, `left:0;right:0;text-align:center;top:168px;font:84px/1 LAnton;letter-spacing:.06em;color:#fff`) + T(j.t, `left:0;right:0;text-align:center;top:325px;font:${j.size || 190}px/1.02 LAnton;color:#22201c`)
    + (j.image ? im(j.image, 'left:50%;transform:translateX(-50%) rotate(-3deg);top:555px;height:900px;width:auto;max-width:none', '0 34px 40px rgba(0,0,0,.4)') : at('#22201c', 'left:0;right:0;text-align:center;bottom:300px')));
  // Museum wall
  x.muzium = j => page('radial-gradient(60% 55% at 50% 38%,#f6efe2,#b9ab93 75%,#8d8069)', `<div style="left:0;right:0;bottom:0;height:130px;background:linear-gradient(#5a4532,#3c2d20)"></div><div style="left:215px;top:80px;width:650px;height:850px;background:linear-gradient(135deg,#d8b25c,#8a6420 45%,#e6c878 60%,#7c591b);box-shadow:0 44px 60px rgba(40,25,10,.5)"></div><div style="left:253px;top:118px;width:574px;height:774px;background:#1f2b28;box-shadow:inset 0 0 40px #000"></div>`
    + im(j.image, 'left:290px;top:175px;width:500px;height:660px', '0 24px 28px rgba(0,0,0,.6)') + `<div style="left:300px;top:985px;width:480px;height:190px;background:#fffdf7;box-shadow:0 10px 16px rgba(40,25,10,.35)"></div>` + T(j.t, `left:0;right:0;text-align:center;top:1018px;font:${j.size || 58}px/1.12 LBodoni;color:#231c14`));
  // A note open in the phone's notes app, dark mode, keyboard up
  x.nota = j => {
    const Y = '#ffc62e', F = `'Public Sans'`, ic = (d, st, w = 5, v = 48) => `<svg width=${v} height=${v} viewBox="0 0 48 48" style="${st}" fill=none stroke="${Y}" stroke-width=${w} stroke-linecap=round stroke-linejoin=round>${d}</svg>`;
    const key = (c, l, t, w, bg = '#6b6b6f', z = 56) => `<div style="left:${l}px;top:${t}px;width:${w}px;height:112px;border-radius:13px;background:${bg};box-shadow:0 3px 0 #161618"></div><div style="left:${l}px;top:${t}px;width:${w}px;text-align:center;font:400 ${z}px/108px ${F};color:#fff">${c}</div>`;
    const row = (cs, x0, t) => [...cs].map((c, i) => key(c, x0 + i * 107, t, 92)).join('');
    return page('#000', T(j.time, `left:110px;top:42px;font:700 46px/1 ${F};color:#fff`)
      + [0, 1, 2, 3].map(i => `<div style="left:${800 + i * 15}px;top:${70 - i * 8}px;width:10px;height:${12 + i * 8}px;border-radius:3px;background:#fff"></div>`).join('')
      + `<div style="left:890px;top:43px;width:74px;height:38px;border:4px solid #8e8e93;border-radius:12px"></div><div style="left:898px;top:51px;width:22px;height:22px;border-radius:5px;background:#fff"></div><div style="left:967px;top:55px;width:5px;height:14px;border-radius:3px;background:#8e8e93"></div>`
      + ic('<path d="M30 8L14 24L30 40"/>', 'left:36px;top:134px', 6, 52) + T('Notes', `left:88px;top:136px;font:400 48px/1 ${F};color:${Y}`)
      + ic('<path d="M16 18H10V44H38V18H32M24 30V4M16 12L24 4L32 12"/>', 'left:742px;top:130px', 4, 56) + ic(`<circle cx=24 cy=24 r=20 /><g fill="${Y}" stroke=none><circle cx=15 cy=24 r=3 /><circle cx=24 cy=24 r=3 /><circle cx=33 cy=24 r=3 /></g>`, 'left:842px;top:132px', 4, 54) + T('Done', `right:44px;top:136px;font:700 46px/1 ${F};color:${Y}`)
      + T(j.date, `left:0;right:0;text-align:center;top:226px;font:400 31px/1 ${F};color:#8e8e93`)
      + T(j.t, `left:52px;top:288px;font:700 74px/1 ${F};color:#fff`) + T(j.rows, `left:52px;top:382px;font:400 50px/64px ${F};color:#fff`)
      + `<div style="left:${j.cur[0]}px;top:${j.cur[1]}px;width:6px;height:60px;border-radius:3px;background:${Y}"></div>`
      + `<div style="left:0;right:0;top:762px;bottom:0;background:#2b2b2e"></div>` + row('qwertyuiop', 12, 790) + row('asdfghjkl', 65, 928) + row('zxcvbnm', 172, 1066)
      + key('⇧', 12, 1066, 136, '#464649') + key('⌫', 932, 1066, 136, '#464649', 50) + key('123', 12, 1204, 250, '#464649', 42) + key('space', 277, 1204, 526, '#6b6b6f', 42) + key('return', 818, 1204, 250, '#464649', 42));
  };
  // A scene from an old open-world game (pictures from game.py), with a subtitle; `who` is the speaker, in colour
  x.game = j => page('#000', `<img src="${src(j.image)}" style="left:0;top:0;width:1080px;height:1350px">` + (!j.t ? '' : T(j.who, `left:0;right:0;text-align:center;top:${j.top || 1130}px;font:800 44px/1 'Public Sans';color:${j.c || '#ffd84d'};paint-order:stroke;-webkit-text-stroke:10px #0b0b0b`)
    + T(j.t, `left:0;right:0;text-align:center;top:${(j.top || 1130) + 56}px;font:700 52px/1.14 'Public Sans';color:#fff;paint-order:stroke;-webkit-text-stroke:10px #0b0b0b`)));
  // ---- stories, 1080 x 1920; text stays between y 260 and 1560
  x.sbesar = j => page(`radial-gradient(80% 55% at 50% 58%,${j.c[0]},${j.c[1]})`, im(j.image, `left:50%;transform:translateX(-50%);top:650px;height:1200px;width:auto;max-width:none`, '0 50px 60px rgba(0,0,0,.4)') + T(j.t, `left:70px;top:270px;font:${j.size || 170}px/1.05 LAnton;color:${j.ink || '#fff'}`));
  x.sdua = j => page('#111', j.sides.map(([s, c], i) => `<div style="left:0;right:0;top:${i * 960}px;height:960px;background:${c}"></div>` + im(s, `left:300px;top:${i ? 1000 : 230}px;width:740px;height:690px`) + T('AB'[i], `left:70px;top:${i ? 1110 : 340}px;font:380px/1 LAnton;color:#fff`)).join('') + `<div style="left:50%;transform:translateX(-50%);top:896px;background:#fff;border-radius:70px;padding:32px 54px"><span style="font:700 52px/1.2 'Public Sans';color:#111;white-space:nowrap">${esc(j.t)}</span></div>`);
  x.sfoto = j => { const [a, b, w] = j.at, k = 1080 / w; return page('#222', `<img src="${src(j.image)}" style="max-width:none;width:${900 * k}px;left:${-a * k}px;top:${-b * k}px"><div style="inset:0;background:linear-gradient(transparent 52%,rgba(0,0,0,.82) 78%)"></div>` + T(j.t, `left:70px;top:1270px;font:${j.size || 170}px/1.05 LAnton;color:#fff`)); };
  x.stanya = j => page(j.bg, T(j.t, `left:70px;top:520px;font:${j.size || 200}px/1.08 LUnb;font-weight:800;letter-spacing:-.05em;color:${j.ink}`) + T(j.sub, `left:74px;top:1330px;font:600 58px/1.25 'Public Sans';color:${j.ink}`));
  x.sbaru = j => page(j.bg, T(j.t, `left:70px;top:270px;font:130px/1.05 LAnton;color:${j.ink || '#fff'}`) + `<img src="${src(j.image)}" style="left:150px;top:600px;width:780px;height:975px;transform:rotate(${j.rot || -3}deg);box-shadow:0 40px 70px rgba(0,0,0,.4)">`);
  x.slima = j => page(j.bg, T(j.t, `left:70px;top:270px;font:150px/1.05 LAnton;color:${j.ink || '#fff'}`) + j.shirts.map((s, i) => im(s, `left:${i % 2 ? 550 : 60}px;top:${640 + (i / 2 | 0) * 520}px;width:470px;height:500px`) + T(String(i + 1), `left:${i % 2 ? 550 : 60}px;top:${640 + (i / 2 | 0) * 520}px;font:100px/1 LAnton;color:${j.ink || '#fff'}`)).join(''));
  // Football card for a real shirt
  x.kad = j => page(j.bg, `<div style="left:140px;top:60px;width:800px;height:1180px;border-radius:56px;background:linear-gradient(150deg,${j.c[0]},${j.c[1]} 52%,${j.c[0]});box-shadow:0 40px 60px rgba(0,0,0,.45)"></div><div style="left:166px;top:86px;width:748px;height:1128px;border-radius:36px;border:3px solid ${j.ink};opacity:.55;box-sizing:border-box"></div>`
    + T(j.n, `left:212px;top:128px;font:170px/1 LAnton;color:${j.ink}`)
    + im(j.image, 'left:250px;top:190px;width:640px;height:640px') + `<div style="left:215px;top:862px;width:650px;height:4px;background:${j.ink};opacity:.5"></div>`
    + T(j.t, `left:140px;width:800px;top:884px;text-align:center;font:118px/1 LAnton;color:${j.ink}`)
    + j.stats.map(([a, b], i) => T(String(a), `left:${205 + i * 224}px;width:222px;top:1030px;text-align:center;font:84px/1 LAnton;color:${j.ink}`) + T(b, `left:${205 + i * 224}px;width:222px;top:1126px;text-align:center;font:600 34px/1 'Public Sans';color:${j.ink}`)).join('') + at(j.foot || '#fff', 'left:0;right:0;text-align:center;bottom:40px'));
  // Knockout draw, champion still empty
  x.undi = j => { const c = j.ink || '#fff', L = (l, t, w, h) => `<div style="left:${l}px;top:${t}px;width:${w}px;height:${h}px;background:${c}"></div>`, P = [[50, 250], [590, 250], [50, 820], [590, 820]];
    return page(j.bg, T(j.t, `left:0;right:0;top:64px;text-align:center;font:${j.size || 150}px/1 LAnton;color:${c}`) + L(260, 640, 6, 54) + L(814, 640, 6, 54) + L(260, 690, 560, 6) + L(260, 840, 6, 54) + L(814, 840, 6, 54) + L(260, 836, 560, 6) + L(537, 690, 6, 150)
      + `<div style="left:440px;top:668px;width:200px;height:200px;border-radius:50%;background:${j.gold};box-shadow:0 14px 30px rgba(0,0,0,.35)"></div>` + T('?', `left:440px;width:200px;top:698px;text-align:center;font:140px/1 LAnton;color:${j.bg2 || '#111'}`)
      + P.map(([l, t], i) => im(j.shirts[i], `left:${l}px;top:${t + (i > 1 ? 60 : 0)}px;width:440px;height:380px`)).join('') + at(c, 'left:0;right:0;text-align:center;bottom:36px')); };
  // Incoming call, the shirt is the caller photo
  x.call = j => page(`radial-gradient(70% 55% at 50% 45%,${j.c[0]},${j.c[1]})`, T(j.t, `left:0;right:0;top:96px;text-align:center;font:600 112px/1 'Public Sans';letter-spacing:-.03em;color:#fff`) + T(j.s, `left:0;right:0;top:234px;text-align:center;font:500 46px/1 'Public Sans';color:rgba(255,255,255,.8)`)
    + im(j.image, 'left:170px;top:310px;width:740px;height:700px') + [['#ff3b30', 215, 135, j.no], ['#34c759', 705, 0, j.yes]].map(([c, l, r, w]) => `<div style="left:${l}px;top:1050px;width:160px;height:160px;border-radius:50%;background:${c}"></div><svg viewBox="0 0 24 24" style="left:${l + 40}px;top:1090px;width:80px;height:80px;transform:rotate(${r}deg)"><path fill="#fff" d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.600 21 3 13.400 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.300.2 2.500.6 3.600.1.3 0 .7-.2 1z"/></svg>` + T(w, `left:${l - 100}px;width:360px;top:1234px;text-align:center;font:500 40px/1 'Public Sans';color:#fff`)).join(''));
  // Shop receipt whose total is a shirt
  x.resit = j => page(j.bg, `<div style="left:90px;top:0;width:600px;height:1180px;background:#fffdf7;box-shadow:0 30px 50px rgba(0,0,0,.3);clip-path:none;transform:rotate(-2deg);transform-origin:50% 0"><div style="left:0;right:0;top:110px;text-align:center;font:84px/1 LAnton;color:#16130f">RESIT</div>`
    + j.rows.map(([a, b], i) => `<div style="left:50px;top:${260 + i * 104}px;font:500 40px/1 LGrotesk;color:#16130f;white-space:nowrap">${esc(a)}</div><div style="right:50px;top:${260 + i * 104}px;font:700 40px/1 LGrotesk;color:#16130f">${esc(b)}</div>`).join('')
    + `<div style="left:50px;right:50px;top:${260 + j.rows.length * 104}px;border-top:4px dashed #16130f"></div><div style="left:50px;top:${300 + j.rows.length * 104}px;font:64px/1 LAnton;color:#16130f;white-space:nowrap">${esc(j.t)}</div></div>` + im(j.image, 'left:330px;top:810px;width:740px;height:520px') + at(j.ink || '#fff'));
  return x;
};
