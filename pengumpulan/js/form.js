// Borang tambah / kemas kini. Mengubah objek `draft` terus dan memanggil onChange.
import { FIELDS, usedValues } from './fields.js';
import { parseContacts } from './contact.js';
import { $, esc } from './util.js';

const PREFIX = ['ig', 'tiktok', 'telegram'];

export function renderForm(panel, { draft, records, isNew, onChange, onSubmit, onClose }) {
  const suggestions = f => [...new Set([...usedValues(records, f), ...(f.options ?? [])])];
  const control = f => {
    const id = `i-${f.key}`, v = draft[f.key];
    if (f.type === 'long') return `<textarea id="${id}" rows="3">${esc(v)}</textarea>`;
    if (f.type === 'contact') return `<textarea id="${id}" rows="1" style="min-height:44px" placeholder="012-345 6789, @instagram" autocapitalize="off" spellcheck="false">${esc(v)}</textarea>
      <div class="chips">${PREFIX.map(p => `<button type="button" data-prefix="${p}">+ ${p === 'ig' ? 'Instagram' : p === 'tiktok' ? 'TikTok' : 'Telegram'}</button>`).join('')}</div><p class="preview" id="contact-preview"></p>`;
    if (f.type === 'tags') return `<div class="tagbox"><span id="tags-${f.key}" style="display:contents"></span><input id="${id}" autocomplete="off" enterkeyhint="enter" placeholder="Tambah, cth. futsal"></div><div class="chips" id="sug-${f.key}"></div>`;
    return `<input id="${id}" value="${esc(v)}" autocomplete="off" ${f.required ? 'required autofocus autocapitalize="words"' : ''} ${f.filter ? `list="l-${f.key}"` : ''}>${
      f.filter ? `<datalist id="l-${f.key}">${suggestions(f).map(o => `<option value="${esc(o)}">`).join('')}</datalist>` : ''}`;
  };
  const field = f => `<div class="field"><label for="i-${f.key}">${esc(f.label)}${f.required ? ' <i>*</i>' : ''}</label>${control(f)}</div>`;
  const half = FIELDS.filter(f => f.half);
  panel.innerHTML = `
    <form novalidate style="display:contents">
    <div class="p-head"><h2 id="panel-title">${isNew ? 'Tambah Kenalan' : 'Kemas kini'}</h2><button type="button" id="p-close">Tutup</button></div>
    <div class="p-body">${FIELDS.map(f => !f.half ? field(f) : f === half[0] ? `<div class="two">${half.map(field).join('')}</div>` : '').join('')}</div>
    <div class="p-foot"><p class="status" id="p-status" role="status"></p>${isNew
      ? '<button type="button" class="quiet" id="p-again">Simpan & tambah lagi</button><button class="primary">Simpan</button>'
      : '<button class="primary">Siap</button>'}</div></form>`;

  const tagInputs = [];
  for (const f of FIELDS) {
    const input = $(`#i-${f.key}`, panel);
    if (f.type === 'tags') { tagInputs.push(bindTags(f, input)); continue; }
    input.addEventListener('input', () => { draft[f.key] = input.value; if (f.type === 'contact') preview(); onChange(); });
  }

  function preview() {
    $('#contact-preview', panel).textContent = parseContacts(draft.contact).map(c => `${c.name}: ${c.text}`).join('  |  ');
  }
  preview();
  for (const b of panel.querySelectorAll('[data-prefix]')) b.onclick = () => {
    const el = $('#i-contact', panel), cur = el.value.trim().replace(/,$/, '');
    el.value = `${cur ? cur + ', ' : ''}${b.dataset.prefix}: `;
    draft.contact = el.value; el.focus(); preview(); onChange();
  };

  function bindTags(f, input) {
    const has = v => draft[f.key].some(t => t.toLowerCase() === v.toLowerCase());
    const drawTags = () => {
      $(`#tags-${f.key}`, panel).innerHTML = draft[f.key].map((t, i) => `<button type="button" data-i="${i}" aria-label="Buang ${esc(t)}">${esc(t)} ×</button>`).join('');
      const q = input.value.trim().toLowerCase();
      $(`#sug-${f.key}`, panel).innerHTML = suggestions(f).filter(v => !has(v) && v.toLowerCase().includes(q)).slice(0, 6)
        .map(v => `<button type="button" data-v="${esc(v)}">${esc(v)}</button>`).join('');
    };
    const add = text => {
      const vals = text.split(/[,\n]/).map(s => s.trim()).filter(Boolean);
      for (const v of vals) if (!has(v)) draft[f.key] = [...draft[f.key], v];
      input.value = ''; drawTags(); if (vals.length) onChange();
    };
    input.addEventListener('input', () => /[,\n]/.test(input.value) ? add(input.value) : drawTags());
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.isComposing && input.value.trim()) { e.preventDefault(); add(input.value); }
      if (e.key === 'Backspace' && !input.value && draft[f.key].length) { draft[f.key] = draft[f.key].slice(0, -1); drawTags(); onChange(); }
    });
    $(`#tags-${f.key}`, panel).onclick = e => {
      const b = e.target.closest('button'); if (!b) return;
      draft[f.key] = draft[f.key].filter((_, i) => i !== +b.dataset.i); drawTags(); input.focus(); onChange();
    };
    $(`#sug-${f.key}`, panel).onclick = e => { const b = e.target.closest('button'); if (b) { add(b.dataset.v); } };
    drawTags();
    return () => { if (input.value.trim()) add(input.value); };
  }

  // Teks niche yang belum ditekan Enter turut diambil kira semasa simpan.
  const commit = () => tagInputs.forEach(fn => fn());
  $('form', panel).onsubmit = e => { e.preventDefault(); commit(); onSubmit(false); };
  if (isNew) $('#p-again', panel).onclick = () => { commit(); onSubmit(true); };
  $('#p-close', panel).onclick = onClose;
  return { commit };
}
