// Carian, tapisan, susunan dan jadual.
import { FIELDS, usedValues, valuesOf } from './fields.js';
import { parseContacts } from './contact.js';
import { $, esc, link } from './util.js';

const SORTS = { recent: 'Terbaru', az: 'Nama A–Z', za: 'Nama Z–A' };
const FILTERS = FIELDS.filter(f => f.filter);
const SORT_KEY = 'pengumpulan-sort';

export function createList({ onOpen }) {
  let records = [], sort = 'recent';
  const chosen = {};
  try { if (localStorage.getItem(SORT_KEY) in SORTS) sort = localStorage.getItem(SORT_KEY); } catch { /* tiada storan */ }

  const byName = (a, b) => a.name.localeCompare(b.name, 'ms', { sensitivity: 'base', numeric: true });
  const digits = s => s.replace(/[\s().+-]/g, '');

  function visible() {
    const words = $('#search').value.toLowerCase().split(/\s+/).filter(Boolean);
    const rows = records.filter(r => {
      if (!FILTERS.every(f => !chosen[f.key] || valuesOf(r, f).some(v => v.toLowerCase() === chosen[f.key].toLowerCase()))) return false;
      const text = FIELDS.map(f => valuesOf(r, f).join(' ')).join('\n').toLowerCase();
      // Nombor telefon juga dipadankan tanpa sengkang atau ruang.
      return words.every(w => text.includes(w) || (/^[\d+().-]{3,}$/.test(w) && digits(r.contact ?? '').includes(digits(w))))
        || (words.length > 1 && /^[\d\s+().-]+$/.test(words.join('')) && digits(r.contact ?? '').includes(digits(words.join(''))));
    });
    return rows.sort(sort === 'recent' ? (a, b) => (b.createdAt ?? 0) - (a.createdAt ?? 0) : sort === 'az' ? byName : (a, b) => byName(b, a));
  }

  function cell(r, f) {
    if (f.type === 'contact') {
      const [c, ...more] = parseContacts(r.contact);
      return c ? `${c.short ? `<span class="plat">${esc(c.short)}</span>` : ''}${link(c)}${more.length ? `<span class="more">+${more.length}</span>` : ''}` : '';
    }
    if (f.type === 'tags') return valuesOf(r, f).map(v => `<span class="tag">${esc(v)}</span>`).join('');
    return f.key === 'name' ? `<button type="button">${esc(r.name)}</button>` : esc(r[f.key]);
  }
  const cls = f => `c-${f.key}${f.filter && f.type === 'text' ? ' c-meta' : ''}`;

  function drawFilters() {
    const opt = (v, t, on) => `<option value="${esc(v)}"${on ? ' selected' : ''}>${esc(t)}</option>`;
    $('#filters').innerHTML = FILTERS.map(f => {
      const vals = usedValues(records, f).sort((a, b) => a.localeCompare(b));
      if (chosen[f.key] && !vals.includes(chosen[f.key])) chosen[f.key] = vals.find(v => v.toLowerCase() === chosen[f.key].toLowerCase()) ?? '';
      return `<select id="f-${f.key}" data-key="${f.key}" aria-label="Tapis ${esc(f.label)}" class="${chosen[f.key] ? 'on' : ''}">${opt('', f.label, false)}${vals.map(v => opt(v, v, v === chosen[f.key])).join('')}</select>`;
    }).join('')
      + `<select id="sort" aria-label="Susun">${Object.entries(SORTS).map(([k, t]) => opt(k, t, k === sort)).join('')}</select>`
      + (FILTERS.some(f => chosen[f.key]) ? '<button type="button" id="clear">Kosongkan</button>' : '');
  }

  function draw() {
    const rows = visible();
    $('#total').textContent = rows.length === records.length ? `${records.length} kenalan` : `${rows.length} daripada ${records.length} kenalan`;
    $('#list').innerHTML = !records.length
      ? '<p class="empty"><strong>Belum ada kenalan</strong>Tekan “+ Tambah Kenalan” untuk mula. Nama sahaja sudah memadai.</p>'
      : !rows.length ? '<p class="empty"><strong>Tiada padanan</strong>Cuba kata carian lain atau kosongkan tapisan.</p>'
      : `<table><thead><tr>${FIELDS.map(f => `<th class="${cls(f)}">${esc(f.label)}</th>`).join('')}</tr></thead><tbody>${
        rows.map(r => `<tr data-id="${esc(r.id)}">${FIELDS.map(f => `<td class="${cls(f)}">${cell(r, f)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  }

  $('#search').addEventListener('input', draw);
  $('#filters').addEventListener('change', e => {
    const id = e.target.id;
    if (id === 'sort') { sort = e.target.value; try { localStorage.setItem(SORT_KEY, sort); } catch { /* abaikan */ } }
    else chosen[e.target.dataset.key] = e.target.value;
    drawFilters(); draw(); document.getElementById(id)?.focus();
  });
  $('#filters').addEventListener('click', e => {
    if (e.target.id !== 'clear') return;
    for (const k in chosen) delete chosen[k];
    drawFilters(); draw();
  });
  $('#list').addEventListener('click', e => {
    const row = e.target.closest('tr[data-id]');
    if (row && !e.target.closest('a')) onOpen(row.dataset.id);
  });

  let filterSig = '';
  return {
    update(next) {
      records = next;
      // Jangan bina semula menu tapisan yang mungkin sedang terbuka jika pilihannya tidak berubah.
      const sig = JSON.stringify(FILTERS.map(f => usedValues(records, f).sort()));
      if (sig !== filterSig || !$('#sort')) { filterSig = sig; drawFilters(); }
      draw();
    },
  };
}
