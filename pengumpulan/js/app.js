// Titik mula: menyambungkan stor, senarai, profil dan borang.
import { FIELDS, emptyRecord, clean } from './fields.js';
import { createStore, errorText } from './store.js';
import { createList } from './list.js';
import { renderProfile } from './profile.js';
import { renderForm } from './form.js';
import { $, toast } from './util.js';

const store = createStore('contacts');
const list = createList({ onOpen: openProfile });
const panel = $('#panel');
const hot = globalThis.claude?.hot;

let records = [], ready = false;
let view = null;               // { mode: 'profile' | 'add' | 'edit', id, draft }
let form = null, newDraft = null, restored = null, saveTimer = 0, busy = false;

const find = id => records.find(r => r.id === id);
const pick = r => ({ ...emptyRecord(), ...Object.fromEntries(FIELDS.filter(f => r[f.key] != null).map(f => [f.key, structuredClone(r[f.key])])) });
const diff = (next, base) => Object.fromEntries(Object.entries(next).filter(([k, v]) => JSON.stringify(v) !== JSON.stringify(base[k])));
const filled = d => FIELDS.some(f => d[f.key].length);
const status = (text, err) => { const s = $('#p-status'); if (s) { s.textContent = text; s.classList.toggle('err', !!err); } };
const show = () => { if (!panel.open) panel.showModal(); };

function openProfile(id) {
  const r = find(id);
  if (!r) return;
  view = { mode: 'profile', id }; form = null;
  renderProfile(panel, r, { onEdit: () => openEdit(id), onDelete: () => removeRecord(r), onClose: close });
  show();
}

/* ---- Tambah ---- */
function openAdd(message) {
  newDraft ??= emptyRecord();
  view = { mode: 'add', draft: newDraft };
  form = renderForm(panel, { draft: newDraft, records, isNew: true, onChange() { status(''); }, onSubmit: saveNew, onClose: close });
  show(); $('#i-name').focus();
  if (message) status(message);
}
async function saveNew(again) {
  if (busy) return;
  const mine = view, data = clean(newDraft, records);
  if (!data.name) { status('Nama wajib diisi.', true); $('#i-name').focus(); return; }
  busy = true; status('Menyimpan…');
  // Id kekal pada draf supaya cubaan semula tidak menghasilkan rekod berganda.
  mine.id ??= store.newId();
  const now = Date.now();
  try {
    await store.put({ id: mine.id, ...data, createdAt: now, updatedAt: now });
    newDraft = null;
    if (view !== mine) { toast(`${data.name} disimpan`); return; }
    if (again) openAdd(`${data.name} disimpan.`);
    else { view = null; panel.close(); toast(`${data.name} disimpan`); }
  } catch (e) {
    if (view === mine) status(errorText(e), true); else toast(errorText(e));
  } finally { busy = false; }
}

/* ---- Kemas kini (simpan automatik) ---- */
function openEdit(id, draft) {
  const r = find(id);
  if (!r) return;
  view = { mode: 'edit', id, draft: draft ?? pick(r), base: pick(r) };
  form = renderForm(panel, { draft: view.draft, records, isNew: false, onSubmit: finishEdit, onClose: close,
    onChange() { clearTimeout(saveTimer); status('Menyimpan…'); saveTimer = setTimeout(autosave, 700); } });
  show(); status('Disimpan secara automatik');
  if (draft) autosave();
}
async function autosave() {
  clearTimeout(saveTimer);
  const v = view;
  if (v?.mode !== 'edit') return true;
  const next = clean(v.draft, records.filter(r => r.id !== v.id));
  if (!next.name) { status('Nama wajib diisi.', true); return false; }
  const changes = diff(next, v.base);
  if (!Object.keys(changes).length) { status('Disimpan'); return true; }
  const before = v.base;
  v.base = next;
  try {
    await store.patch(v.id, { ...changes, updatedAt: Date.now() });
    if (view === v && v.base === next) status('Disimpan');
    return true;
  } catch (e) {
    // Medan yang gagal dihantar semula pada simpanan berikutnya.
    v.base = { ...v.base, ...Object.fromEntries(Object.keys(changes).map(k => [k, before[k]])) };
    if (view === v) status(errorText(e), true); else toast(errorText(e));
    return false;
  }
}
async function finishEdit() {
  const id = view.id;
  if (await autosave() && view?.id === id) openProfile(id);
}

async function removeRecord(r) {
  view = null; panel.close();
  try {
    await store.remove(r.id);
    toast(`${r.name} dipadam`, 'Buat asal', () => store.put(r).catch(e => toast(errorText(e))));
  } catch (e) { toast(errorText(e)); }
}

/* ---- Tutup ---- */
async function close() {
  if (view?.mode === 'edit') { form.commit(); if (!await autosave()) return; }
  if (view?.mode === 'add') { form.commit(); if (!filled(newDraft)) newDraft = null; else toast('Draf disimpan sementara', 'Sambung', () => openAdd()); }
  const id = view?.id;
  view = null; form = null; panel.close();
  if (id) $(`tr[data-id="${CSS.escape(id)}"] button`)?.focus();
}
panel.addEventListener('cancel', e => { e.preventDefault(); close(); });
let downOnBackdrop = false;
panel.addEventListener('pointerdown', e => { downOnBackdrop = e.target === panel; });
panel.addEventListener('click', e => { if (e.target === panel && downOnBackdrop) close(); });
$('#add').addEventListener('click', () => openAdd());

/* ---- Data ---- */
const notice = text => { $('#notice').textContent = text; $('#notice').hidden = !text; };
const slow = setTimeout(() => notice('Data belum dapat dicapai atau mungkin tidak terkini. Sedang mencuba lagi…'), 10000);

function start(state) {
  restored = state?.view ?? null;
  store.subscribe((next, stale) => {
    records = next;
    if (stale && !next.length) return; // belum disahkan kosong
    if (!stale) { clearTimeout(slow); notice(''); }
    list.update(records);
    if (!ready) { ready = true; $('#add').disabled = false; }
    if (restored) {
      const v = restored; restored = null;
      if (v.mode === 'add') { newDraft = v.draft; openAdd(); } else if (v.mode === 'edit') openEdit(v.id, v.draft); else openProfile(v.id);
    } else if (view?.mode === 'profile') {
      if (find(view.id)) openProfile(view.id); else { view = null; panel.close(); }
    }
  }, e => {
    clearTimeout(slow);
    $('#add').disabled = true;
    if (!ready) $('#list').innerHTML = '<p class="empty"><strong>Data peribadi</strong>Log masuk ke Claude dengan akaun pemilik untuk melihat senarai kenalan.</p>';
    else notice('Sambungan ke pangkalan data terputus. Buka semula halaman ini.');
    if (e?.code !== 'signed_out') console.error(e);
  }).catch(e => { clearTimeout(slow); notice('Pangkalan data tidak dapat dibuka. Buka semula halaman ini.'); console.error(e); });
}
hot?.snapshot(() => ({ view: view ? { mode: view.mode, id: view.id, draft: view.draft } : newDraft ? { mode: 'add', draft: newDraft } : null }));
if (hot?.ready) hot.ready(start); else start(hot?.data);
