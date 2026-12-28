// Satu-satunya tempat medan ditakrifkan. Jadual, carian, tapisan, borang dan
// profil semuanya dibina daripada senarai ini.
// type: text | contact | tags | long
const NEGERI = ['Johor', 'Kedah', 'Kelantan', 'Melaka', 'Negeri Sembilan', 'Pahang', 'Perak', 'Perlis',
  'Pulau Pinang', 'Sabah', 'Sarawak', 'Selangor', 'Terengganu', 'Kuala Lumpur', 'Labuan', 'Putrajaya'];

export const FIELDS = [
  { key: 'name', label: 'Nama', type: 'text', required: true },
  { key: 'contact', label: 'Contact', type: 'contact' },
  { key: 'course', label: 'Course', type: 'text', filter: true, half: true },
  { key: 'kolej', label: 'Kolej', type: 'text', filter: true, half: true },
  { key: 'negeri', label: 'Negeri Asal', type: 'text', filter: true, options: NEGERI },
  { key: 'niche', label: 'Niche', type: 'tags', filter: true },
  { key: 'notes', label: 'Notes', type: 'long' },
];

export const emptyRecord = () => Object.fromEntries(FIELDS.map(f => [f.key, f.type === 'tags' ? [] : '']));
export const valuesOf = (rec, f) => [].concat(rec[f.key] ?? []).filter(Boolean);
const same = (a, b) => a.localeCompare(b, 'ms', { sensitivity: 'base' }) === 0;

/** Nilai unik yang pernah digunakan, paling kerap dahulu. */
export function usedValues(records, f) {
  const seen = new Map();
  for (const r of records) for (const v of valuesOf(r, f)) {
    const k = v.toLowerCase(), e = seen.get(k) ?? { v, n: 0 };
    e.n++; seen.set(k, e);
  }
  return [...seen.values()].sort((a, b) => b.n - a.n || a.v.localeCompare(b.v)).map(e => e.v);
}

/** Kemaskan ejaan supaya "selangor" dan "Selangor" tidak jadi dua pilihan tapisan. */
export function clean(draft, records) {
  const out = {};
  for (const f of FIELDS) {
    const known = f.filter ? [...(f.options ?? []), ...usedValues(records, f)] : [];
    const canon = v => { const t = v.trim().replace(/\s+/g, ' '); return known.find(k => same(k, t)) ?? t; };
    if (f.type === 'tags') {
      out[f.key] = [];
      for (const v of draft[f.key].map(canon)) if (v && !out[f.key].some(x => same(x, v))) out[f.key].push(v);
    } else out[f.key] = f.type === 'long' || f.type === 'contact' ? draft[f.key].trim() : canon(draft[f.key]);
  }
  return out;
}
