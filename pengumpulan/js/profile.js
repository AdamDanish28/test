// Paparan profil (baca sahaja).
import { FIELDS, valuesOf } from './fields.js';
import { parseContacts } from './contact.js';
import { $, esc, link, fmtDate } from './util.js';

export function renderProfile(panel, r, { onEdit, onDelete, onClose }) {
  const value = f => {
    if (!valuesOf(r, f).length) return '<span class="blank">Belum diisi</span>';
    if (f.type === 'tags') return r[f.key].map(v => `<span class="tag">${esc(v)}</span>`).join('');
    if (f.type === 'contact') return parseContacts(r[f.key]).map(c =>
      `<div class="contact"><span>${esc(c.name)}</span>${link(c)}<button type="button" data-copy="${esc(c.text)}">Salin</button></div>`).join('');
    return esc(r[f.key]);
  };
  panel.innerHTML = `
    <div class="p-head"><h2 id="panel-title">${esc(r.name)}</h2><button type="button" id="p-close">Tutup</button></div>
    <div class="p-body"><dl>${FIELDS.filter(f => f.key !== 'name').map(f => `<div><dt>${esc(f.label)}</dt><dd>${value(f)}</dd></div>`).join('')}</dl>
      ${r.createdAt ? `<p class="meta">Ditambah ${fmtDate(r.createdAt)}${r.updatedAt > r.createdAt ? `, dikemas kini ${fmtDate(r.updatedAt)}` : ''}</p>` : ''}</div>
    <div class="p-foot"><button type="button" class="danger" id="p-delete">Padam</button><p class="status" id="p-status"></p><button type="button" class="primary" id="p-edit" autofocus>Kemas kini</button></div>`;
  $('#p-close', panel).onclick = onClose;
  $('#p-edit', panel).onclick = onEdit;
  const del = $('#p-delete', panel);
  del.onclick = () => {
    if (del.dataset.sure) return onDelete();
    del.dataset.sure = '1'; del.textContent = 'Ya, padam';
    setTimeout(() => { delete del.dataset.sure; del.textContent = 'Padam'; }, 4000);
  };
  $('dl', panel).onclick = async e => {
    const b = e.target.closest('[data-copy]');
    if (!b) return;
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = 'Disalin'; } catch { b.textContent = 'Gagal'; }
    setTimeout(() => { b.textContent = 'Salin'; }, 1500);
  };
}
