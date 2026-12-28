// Posts that start a conversation (from 100 posts on, owner 28 Dec 2026), and the story frames. One message per picture.
module.exports = ({ src, esc, lines, brand }) => {
  const x = {}, ff = (n, f) => `@font-face{font-family:${n};src:url(${src(`assets/fonts/kat/${f}.woff2`)})}`;
  const css = `<style>${ff('LBodoni', 'bodoni-moda')}${ff('LAnton', 'anton')}${ff('LGrotesk', 'space-grotesk')}${ff('LUnb', 'unbounded')}.q *{position:absolute}.q span,.q br{position:static}.q .t{line-height:1;white-space:nowrap}</style>`;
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
  // ---- stories, 1080 x 1920; text stays between y 260 and 1560
  x.sbesar = j => page(`radial-gradient(80% 55% at 50% 58%,${j.c[0]},${j.c[1]})`, im(j.image, `left:50%;transform:translateX(-50%);top:650px;height:1200px;width:auto;max-width:none`, '0 50px 60px rgba(0,0,0,.4)') + T(j.t, `left:70px;top:270px;font:${j.size || 170}px/1.05 LAnton;color:${j.ink || '#fff'}`));
  x.sdua = j => page('#111', j.sides.map(([s, c], i) => `<div style="left:0;right:0;top:${i * 960}px;height:960px;background:${c}"></div>` + im(s, `left:300px;top:${i ? 1000 : 230}px;width:740px;height:690px`) + T('AB'[i], `left:70px;top:${i ? 1110 : 340}px;font:380px/1 LAnton;color:#fff`)).join('') + `<div style="left:50%;transform:translateX(-50%);top:896px;background:#fff;border-radius:70px;padding:32px 54px"><span style="font:700 52px/1.2 'Public Sans';color:#111;white-space:nowrap">${esc(j.t)}</span></div>`);
  x.sfoto = j => { const [a, b, w] = j.at, k = 1080 / w; return page('#222', `<img src="${src(j.image)}" style="max-width:none;width:${900 * k}px;left:${-a * k}px;top:${-b * k}px"><div style="inset:0;background:linear-gradient(transparent 52%,rgba(0,0,0,.82) 78%)"></div>` + T(j.t, `left:70px;top:1270px;font:${j.size || 170}px/1.05 LAnton;color:#fff`)); };
  x.stanya = j => page(j.bg, T(j.t, `left:70px;top:520px;font:${j.size || 200}px/1.08 LUnb;font-weight:800;letter-spacing:-.05em;color:${j.ink}`) + T(j.sub, `left:74px;top:1330px;font:600 58px/1.25 'Public Sans';color:${j.ink}`));
  x.sbaru = j => page(j.bg, T(j.t, `left:70px;top:270px;font:130px/1.05 LAnton;color:${j.ink || '#fff'}`) + `<img src="${src(j.image)}" style="left:150px;top:600px;width:780px;height:975px;transform:rotate(${j.rot || -3}deg);box-shadow:0 40px 70px rgba(0,0,0,.4)">`);
  x.slima = j => page(j.bg, T(j.t, `left:70px;top:270px;font:150px/1.05 LAnton;color:${j.ink || '#fff'}`) + j.shirts.map((s, i) => im(s, `left:${i % 2 ? 550 : 60}px;top:${640 + (i / 2 | 0) * 520}px;width:470px;height:500px`) + T(String(i + 1), `left:${i % 2 ? 550 : 60}px;top:${640 + (i / 2 | 0) * 520}px;font:100px/1 LAnton;color:${j.ink || '#fff'}`)).join(''));
  return x;
};
