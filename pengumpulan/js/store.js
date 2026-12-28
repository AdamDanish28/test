// Satu-satunya fail yang tahu tentang pangkalan data. Modul baharu (cth. "followups")
// boleh guna createStore('nama-koleksi') — lihat README untuk peraturan akses.
export const errorText = e => ({
  quota_exceeded: 'Pangkalan data penuh.',
  resource_exhausted: 'Terlalu banyak permintaan. Cuba sebentar lagi.',
  invalid_argument: 'Tidak dibenarkan menyimpan. Hanya pemilik boleh mengubah data.',
}[e?.code] ?? 'Tidak dapat disimpan. Semak sambungan internet dan cuba lagi.');

export function createStore(name) {
  let col = null;
  const queue = new Map(); // satu tulisan pada satu masa bagi setiap rekod
  const write = (id, job) => {
    const p = (queue.get(id) ?? Promise.resolve()).catch(() => {}).then(async () => {
      try { return await job(col.doc(id)); } catch (e) {
        if (e?.code !== 'unavailable') throw e;
        await new Promise(r => setTimeout(r, 500 + Math.random() * 500));
        return job(col.doc(id));
      }
    });
    queue.set(id, p);
    return p;
  };
  return {
    /** onData(records, isStale) dipanggil setiap kali data berubah, termasuk dari peranti lain. */
    async subscribe(onData, onError) {
      const db = await globalThis.claude?.use?.('db');
      if (!db) return onError({ code: 'signed_out' });
      col = db.collection(name);
      col.onSnapshot(s => onData(s.docs.map(d => ({ ...d.data(), id: d.id })), s.metadata.fromCache), onError);
    },
    newId: () => col.doc().id,
    put: ({ id, ...data }) => write(id, ref => ref.set(data)),
    patch: (id, data) => write(id, ref => ref.update(data)),
    remove: id => write(id, ref => ref.delete()),
  };
}
