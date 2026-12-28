export const $ = (sel, root = document) => root.querySelector(sel);
export const esc = v => String(v ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
export const link = c => c.href
  ? `<a href="${esc(c.href)}" target="_blank" rel="noopener noreferrer">${esc(c.text)}</a>`
  : `<span>${esc(c.text)}</span>`;
export const fmtDate = ms => new Date(ms).toLocaleDateString('ms-MY', { day: 'numeric', month: 'short', year: 'numeric' });

let timer;
export function toast(text, action, run) {
  const el = $('#toast');
  clearTimeout(timer);
  el.replaceChildren(Object.assign(document.createElement('span'), { textContent: text }));
  if (action) {
    const b = Object.assign(document.createElement('button'), { type: 'button', textContent: action });
    b.onclick = () => { el.hidden = true; run(); };
    el.append(b);
  }
  el.hidden = false;
  timer = setTimeout(() => { el.hidden = true; }, action ? 8000 : 2500);
}
