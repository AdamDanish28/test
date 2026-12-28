// Tukar teks bebas ("012-345 6789, @ali, tiktok: ali") kepada pautan.
const SOCIAL = [
  { re: /^(ig|insta|instagram)$/i, host: /(^|\.)instagram\.com$/, name: 'Instagram', short: 'IG', url: h => `https://www.instagram.com/${h}` },
  { re: /^(tt|tiktok|tik tok)$/i, host: /(^|\.)tiktok\.com$/, name: 'TikTok', short: 'TikTok', url: h => `https://www.tiktok.com/@${h}` },
  { re: /^(tg|tele|telegram)$/i, host: /^t\.me$/, name: 'Telegram', short: 'TG', url: h => `https://t.me/${h}` },
  { re: /^(fb|facebook)$/i, host: /(^|\.)facebook\.com$/, name: 'Facebook', short: 'FB', url: h => `https://www.facebook.com/${h}` },
  { re: /^(x|twitter)$/i, host: /(^|\.)(x|twitter)\.com$/, name: 'X', short: 'X', url: h => `https://x.com/${h}` },
  { re: /^threads?$/i, host: /(^|\.)threads\.(net|com)$/, name: 'Threads', short: 'Threads', url: h => `https://www.threads.net/@${h}` },
  { re: /^linkedin$/i, host: /(^|\.)linkedin\.com$/, name: 'LinkedIn', short: 'LinkedIn', url: h => `https://www.linkedin.com/in/${h}` },
];

function phone(text) {
  if (!/^\+?[\d\s().-]+$/.test(text)) return null;
  let d = text.replace(/\D/g, '');
  if (d.length < 8 || d.length > 15) return null;
  if (!text.startsWith('+')) {
    if (d.startsWith('00')) d = d.slice(2);
    else if (d.startsWith('0')) d = '6' + d;
    else if (/^1\d{8,9}$/.test(d)) d = '60' + d;
  }
  // Talian tetap Malaysia tiada WhatsApp.
  if (d.startsWith('60') && !d.startsWith('601')) return { name: 'Telefon', short: 'Tel', text, href: `tel:+${d}` };
  return { name: 'WhatsApp', short: 'WA', text, href: `https://wa.me/${d}` };
}

function parseOne(raw) {
  const text = raw.trim();
  if (/^[^\s@:]+@[^\s@]+\.[^\s@]+$/.test(text)) return { name: 'E-mel', short: 'E-mel', text, href: `mailto:${text}` };
  if (/^(https?:\/\/|www\.)\S+$/i.test(text) || /^([a-z\d-]+\.)+[a-z]{2,}\/\S*$/i.test(text)) {
    try {
      const u = new URL('https://' + text.replace(/^https?:\/\//i, ''));
      const s = SOCIAL.find(p => p.host.test(u.hostname));
      return { name: s?.name ?? 'Pautan', short: s?.short ?? 'Web', text: text.replace(/^https?:\/\/(www\.)?/i, ''), href: u.href };
    } catch { /* teks biasa */ }
  }
  const [, label, rest] = text.match(/^([\p{L} ]{1,12})\s*:\s*(.+)$/u) ?? [];
  if (label) {
    const s = SOCIAL.find(p => p.re.test(label.trim()));
    const h = rest.replace(/^@/, '');
    if (s && /^https?:\/\//i.test(rest)) return parseOne(rest);
    if (s) return { name: s.name, short: s.short, text: rest, href: /^[\w.-]+$/.test(h) ? s.url(h) : null };
    const p = phone(rest);
    if (p) return /^(tel|call|telefon)$/i.test(label.trim()) ? { ...p, name: 'Telefon', short: 'Tel', href: 'tel:+' + p.href.replace(/\D/g, '') } : p;
    return { name: label.trim(), short: label.trim(), text: rest, href: null };
  }
  if (/^@[\w.]+$/.test(text)) return { ...SOCIAL[0], text, href: SOCIAL[0].url(text.slice(1)) };
  return phone(text) ?? { name: 'Lain-lain', short: '', text, href: null };
}

export const parseContacts = value => (value ?? '').split(/[\n,;]+/).filter(s => s.trim()).map(parseOne);
