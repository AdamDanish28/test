# Sistem Pengumpulan

A private directory of people met during pentajmikan: add, view, search, filter, update.

It runs as a private claude.ai artifact. The artifact's `db` capability stores the records, claude.ai sign-in
provides authentication, and an access rule makes the data readable and writable by the owner only.
There is no build step. Opened anywhere else (e.g. GitHub Pages) it has no database and shows a sign-in message.

| File | Responsibility |
| --- | --- |
| `js/fields.js` | The field list. Table, search, filters, form and profile are all built from it |
| `js/store.js` | The only code that touches the database. Replace it to move to another backend |
| `js/contact.js` | Turns free text into WhatsApp / Instagram / TikTok / … links |
| `js/list.js` | Search, filters, sorting, table |
| `js/profile.js` | Read-only profile |
| `js/form.js` | Add / edit form |
| `js/app.js` | Wires the modules together: opening, saving, undo |

**Add a field:** one line in `fields.js` (`type`: `text`, `contact`, `tags` or `long`; `filter: true` adds a filter).

**Add a feature with its own data:** `createStore('collection-name')` in a new module. The declared rule
covers the whole database, so new collections are owner-only too:

```json
{ "db": { "rules": [{ "path": "", "read": "owner", "write": "owner" }] }, "ui": { "claims": "all" } }
```

**Test:** `node test/smoke.cjs` drives the UI in Chromium against an in-memory stand-in for the database.
