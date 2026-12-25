// Chromium renderer. Usage:
//   node render.js svg W H            SVG on stdin -> PNG on stdout
//   node render.js jobs jobs.json     stills and reel frames (see studio.py)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = __dirname;
const font = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(root, 'assets/fonts', f)).toString('base64');
const fonts = `@font-face{font-family:Oswald;src:url(${font('oswald.woff2')});font-weight:200 700}@font-face{font-family:"Public Sans";src:url(${font('public-sans.woff2')});font-weight:100 900}@font-face{font-family:Barlow;src:url(${font('barlow.woff2')})}@font-face{font-family:Kaushan;src:url(${font('kaushan.woff2')})}`;
(async () => {
  const [mode, a, b] = process.argv.slice(2);
  const browser = await chromium.launch();
  if (mode === 'svg') {
    const page = await browser.newPage({ viewport: { width: +a, height: +b } });
    await page.setContent(`<style>${fonts}*{margin:0}svg{display:block}</style>` + fs.readFileSync(0, 'utf8'));
    await page.evaluate(() => document.fonts.ready);
    process.stdout.write(await page.screenshot({ omitBackground: true }));
  } else {
    const tpl = require('./templates.js');
    for (const j of JSON.parse(fs.readFileSync(a, 'utf8'))) {
      const page = await browser.newPage({ viewport: { width: j.w, height: j.h } });
      const tmp = path.join(root, `out/.page-${process.pid}.html`);
      fs.writeFileSync(tmp, `<!doctype html><meta charset=utf-8><style>${fonts}${tpl.css}</style><script>window.first=${!!j.first}</script>${tpl[j.template](j)}`);
      await page.goto('file://' + tmp);
      await page.evaluate(async () => { await document.fonts.load('700 40px Oswald'); await document.fonts.load('500 40px "Public Sans"'); await document.fonts.load('40px Barlow'); await document.fonts.load('40px Kaushan'); await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
      // Shrink a headline that is too wide instead of cropping it
      await page.evaluate(() => document.querySelectorAll('h1').forEach(h => { let z = parseFloat(getComputedStyle(h).fontSize); const wide = () => [...h.querySelectorAll('[data-fit]')].some(e => e.getBoundingClientRect().right > innerWidth - 60); while (z > 70 && wide()) h.style.fontSize = (z -= 3) + 'px'; }));
      const over = await page.evaluate(() => [...document.querySelectorAll('[data-fit]')].filter(e => { const r = e.getBoundingClientRect(); return r.left < 40 || r.right > innerWidth - 40 || r.top < 0 || r.bottom > innerHeight; }).map(e => e.textContent));
      if (over.length) { console.error(`${j.out}: text runs off the canvas: ${over}`); process.exitCode = 1; }
      if (!j.frames && await page.evaluate(() => !!window.seek)) await page.evaluate(() => window.seek(0));
      if (!j.frames) await page.screenshot({ path: j.out, omitBackground: !!j.clear });
      else {
        fs.mkdirSync(j.out, { recursive: true });
        for (let i = 0; i < j.frames; i++) {
          await page.evaluate(t => window.seek(t), i / j.fps);
          await page.screenshot(j.clear ? { path: `${j.out}/${String(i).padStart(4, '0')}.png`, omitBackground: true } : { path: `${j.out}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 94 });
        }
      }
      await page.close(); fs.unlinkSync(tmp);
    }
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
