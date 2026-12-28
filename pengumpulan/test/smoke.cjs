// Ujian menyeluruh UI dengan pangkalan data tiruan dalam memori.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '..'), shots = process.env.SHOTS;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const server = http.createServer((q, s) => {
  const f = path.join(root, q.url === '/' ? 'index.html' : q.url);
  fs.readFile(f, (e, b) => { s.writeHead(e ? 404 : 200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); s.end(b); });
});
function mock(seed) {
  const m = new Map(seed.map(({ id, ...d }) => [id, d])), subs = [];
  const emit = () => subs.forEach(f => f({ docs: [...m].map(([id, d]) => ({ id, exists: true, data: () => Object.freeze({ ...d }) })), metadata: { fromCache: false } }));
  const doc = (id = 'n' + Math.random().toString(36).slice(2)) => ({ id,
    async set(d) { if (window.failNext) { window.failNext = 0; throw { code: 'quota_exceeded' }; } m.set(id, d); emit(); },
    async update(d) { if (window.failNext) { window.failNext = 0; throw { code: 'quota_exceeded' }; } if (!m.has(id)) throw { code: 'invalid_argument' }; m.set(id, { ...m.get(id), ...d }); emit(); },
    async delete() { m.delete(id); emit(); } });
  window.rows = () => [...m.values()];
  window.claude = { use: async () => ({ collection: () => ({ doc, onSnapshot(f) { subs.push(f); setTimeout(emit); } }) }) };
}
const seed = [
  { id: 'a', name: 'Contoh Aiman', contact: '012-345 6789, @aiman.contoh', course: 'Kejuruteraan Awam', kolej: 'Kolej 9', negeri: 'Kelantan', niche: ['Futsal', 'Fotografi'], notes: 'Jumpa di kafe, minat join futsal Rabu', createdAt: 1, updatedAt: 1 },
  { id: 'b', name: 'Contoh Zul <b>x</b>', contact: 'tiktok: zul.contoh', course: 'Perakaunan', kolej: 'Kolej 12', negeri: 'Johor', niche: ['Gaming'], notes: '', createdAt: 3, updatedAt: 3 },
  { id: 'c', name: 'Contoh Hakim', contact: '', course: '', kolej: '', negeri: '', niche: [], notes: '', createdAt: 2, updatedAt: 2 },
];
(async () => {
  await new Promise(r => server.listen(0, r));
  const browser = await chromium.launch(), errors = [];
  const open = async (w, h, data, scheme = 'light') => {
    const p = await browser.newPage({ viewport: { width: w, height: h }, colorScheme: scheme });
    await p.route(/fonts\.g/, r => r.abort());
    p.on('pageerror', e => errors.push(e.message));
    await p.addInitScript(mock, data);
    await p.goto(`http://localhost:${server.address().port}/`);
    await p.waitForSelector('#add:enabled');
    return p;
  };
  const shot = (p, n) => shots && p.screenshot({ path: `${shots}/${n}.png` });
  const names = p => p.locator('td.c-name').allTextContents();

  const p = await open(1280, 720, seed);
  await shot(p, 'desktop');
  assert.deepEqual(await names(p), ['Contoh Zul <b>x</b>', 'Contoh Hakim', 'Contoh Aiman']);
  await p.selectOption('#sort', 'az'); assert.equal((await names(p))[0], 'Contoh Aiman');
  for (const q of ['kafe', '0123456', '012 345', 'fotografi kelantan']) { await p.fill('#search', q); assert.deepEqual(await names(p), ['Contoh Aiman'], q); }
  await p.fill('#search', '');
  for (const [k, v] of [['course', 'Perakaunan'], ['kolej', 'Kolej 12'], ['negeri', 'Johor'], ['niche', 'Gaming']]) {
    await p.selectOption('#f-' + k, v); assert.equal((await names(p)).length, 1, k); await p.click('#clear');
  }
  assert.equal(await p.locator('tr[data-id=a] a').getAttribute('href'), 'https://wa.me/60123456789');
  assert.equal(await p.locator('tr[data-id=b] a').getAttribute('href'), 'https://www.tiktok.com/@zul.contoh');

  // Tambah: nama wajib, kegagalan mengekalkan borang, ejaan diselaraskan, tag belum ditekan Enter disimpan.
  await p.click('#add'); await p.click('text="Simpan"'); assert.match(await p.textContent('#p-status'), /wajib/);
  await p.fill('#i-name', 'Contoh Baru'); await p.fill('#i-negeri', 'johor');
  await p.fill('#i-niche', 'futsal'); await p.keyboard.press('Enter'); await p.keyboard.type('Kopi');
  await p.evaluate(() => { window.failNext = 1; });
  await p.click('text="Simpan"'); await p.waitForSelector('.status.err'); assert.equal(await p.inputValue('#i-name'), 'Contoh Baru');
  await p.click('#p-again'); await p.waitForFunction(() => /disimpan/.test(document.querySelector('#p-status').textContent));
  assert.equal(await p.inputValue('#i-name'), '');
  await p.fill('#i-name', 'Contoh Dua'); await p.keyboard.press('Enter'); await p.waitForSelector('#panel', { state: 'hidden' });
  let rows = await p.evaluate(() => rows()); assert.equal(rows.length, 5);
  const baru = rows.find(r => r.name === 'Contoh Baru'); assert.equal(baru.negeri, 'Johor'); assert.deepEqual(baru.niche, ['Futsal', 'Kopi']);

  // Draf yang ditutup boleh disambung.
  await p.click('#add'); await p.fill('#i-name', 'Draf'); await p.keyboard.press('Escape'); await p.click('text="Sambung"');
  assert.equal(await p.inputValue('#i-name'), 'Draf'); await p.fill('#i-name', ''); await p.click('#p-close');

  // Profil → kemas kini automatik → tutup terus menyimpan.
  await p.click('tr[data-id=a] .c-course'); await shot(p, 'profile'); await p.click('#p-edit'); await shot(p, 'edit');
  await p.fill('#i-kolej', 'Kolej 5'); await p.waitForFunction(() => rows().some(r => r.kolej === 'Kolej 5'));
  await p.evaluate(() => { window.failNext = 1; });
  await p.fill('#i-course', 'Undang-undang'); await p.waitForSelector('.status.err');
  await p.fill('#i-notes', 'susulan'); await p.keyboard.press('Escape'); await p.waitForSelector('#panel', { state: 'hidden' });
  rows = await p.evaluate(() => rows()); const a = rows.find(r => r.name === 'Contoh Aiman');
  assert.equal(a.notes, 'susulan'); assert.equal(a.course, 'Undang-undang'); assert.equal(a.createdAt, 1);

  // Padam dan buat asal.
  await p.click('tr[data-id=a] button'); await p.click('#p-delete'); await p.click('#p-delete');
  await p.waitForFunction(() => rows().length === 4); await p.click('text="Buat asal"'); await p.waitForFunction(() => rows().length === 5);

  for (const [n, w, h, s] of [['phone', 390, 760, 'light'], ['ipad', 820, 1000, 'light'], ['phone-dark', 360, 700, 'dark']]) {
    const m = await open(w, h, seed, s); await shot(m, n);
    assert.ok(await m.evaluate(() => document.documentElement.scrollWidth <= innerWidth), n + ' overflow');
    await m.click('#add'); await shot(m, n + '-add');
    assert.ok(await m.evaluate(() => panel.scrollWidth <= innerWidth), n + ' panel overflow');
  }
  assert.deepEqual(errors, []);
  await browser.close(); server.close(); console.log('OK');
})().catch(e => { console.error(e); process.exit(1); });
