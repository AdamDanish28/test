# KEMAS APPAREL

A job board for shirt projects. Track every project from design to delivery, along with sales, profit and money still owed.

## Features
- **Board**: projects grouped by stage (Designing → Waiting on client → At the printer → Ready to deliver → Delivered, plus On hold). One tap moves a job to the next stage. Client, material and collar type show when you hover a card, or tap Details.
- **Order builder with real costs**: base cost (RM14: round neck + free fabric, what Kemas pays) + fabric (free, premium +RM2, Lycra +RM4/6/10), and one or more shirt types per order, each with its own collar (round, V-neck, polo, NFL, retro, mandarin, raglan round neck, raglan collar), add-ons (Muslimah, oversize, backtape, numbering/naming, DTF label tag, pen pocket) and sizes XS–5XL. 3XL and above costs +RM4 (and the customer pays +RM4 by default, adjustable per project), long sleeve +RM2. Each shirt type also has a selling price, so sales, cost and profit work themselves out.
- **Cost list** for the supplier KOK WEI (Board → Cost list), locked until you tap Edit costs. Each project keeps the costs it was made with.
- **Design photos**: add mockups or artwork to each project (stored on the device, and synced as private Gists when sync is on). The first photo shows on the board card.
- **Google Form maker**: builds an Apps Script that creates a clean order form (name, phone, pickup point, a size grid per shirt type) and its responses sheet.
- **Buyers from Google Forms**: paste the form responses, a one-row-per-shirt order record, or a CSV into a project. The app reads each order (colours, sizes, combos, price, receipt), totals sizes per colour for the printer, tracks paid and collected, flags orders to check, and copies a pickup list.
- **Self shirt projects** (your own shirts): a tab next to Board, All jobs and Money with orders, shirts, sales, profit and an agent leaderboard per project. Each one gets a generated Apps Script that makes a main order form, one form per agent (copies of the main form), and one spreadsheet with a tab per agent, an ALL tab that combines them, and an Agents tab with every form link. Deployed as a web app with a secret key, it lets the app sync orders and make agent forms directly. Projects are marked Client order or Self shirt project, and the board can filter by either.
- **Invoices**: Generate invoice (Order tab) makes an A4 PDF invoice in Bahasa Melayu with the KEMAS logo, numbered KA-INV-0001 onwards, with each shirt type, a separate 3XL+ line, discount, deposit and balance, payment note and QR, signature and a colour note. Business details are set once and reused.
- **Project tabs**: Details, Order, Money, Agents, Buyers and (for self shirt projects) Google Form, with a pieces · sales · profit summary in the header.
- **Agent leaderboard**: a shareable PNG ranking agents by shirts sold, with commission, a paid badge and optional payout receipts (each agent can have several payout receipts with amounts and dates; the app tracks paid vs owed). No buyer details on it. Includes Al-Baqarah 2:148 ("So race to all that is good") by default.
- **Open / close orders**: one button on the Google Form tab closes (or reopens) the main form and every agent form together, with a custom closed message.
- **Agents**: name, code, phone, task (promote / distribute), commission per shirt, % of their sales or fixed. Buyers pick an agent code on the Google Form; commission is worked out per agent and counted as a cost. The app also writes a script that updates the form's agent list.
- **Pictures on forms**: pick a design photo per shirt type and save a payment QR once; generated scripts add them as image items (fetched from the private sync Gists). A File upload question still has to be added by hand once, because Apps Script cannot create one.
- **Copy order for printer** (no prices) and **Copy quote for client**, ready to paste into WhatsApp.
- **Projects**: opening one shows a clean overview: status, client with a WhatsApp button, fabric, shirt types, sizes, supplier, deadline, payment and activity. Change the status, set the deadline or add a note right there; tap **Edit project** for everything else. Notes are dated and kept in one history with the stage changes.
- **All jobs**: search and filter by stage.
- **Money**: sales, costs, profit, collected and owed, a 6-month chart, who still owes you, and profit per project.
- **Designs tab**: every design photo from all projects in one place. With Google Drive connected, each photo is copied into *KEMAS Content Materials › 5 Final designs (from app)*, one folder per project, through a small Apps Script web app you deploy once.
- Works offline, has dark mode, and installs on your phone as an app.

## Live link
`https://adamdanish28.github.io/test/kemas/` (once GitHub Pages is on; see the root `docs/README.md`).

## Sync between phone and laptop
Tap **Connect sync** at the top of the app and paste a GitHub key. The key only needs the `gist` permission:
make one at <https://github.com/settings/tokens/new?scopes=gist&description=KEMAS%20APPAREL%20sync>.

The app keeps your projects in one secret Gist (`kemas-data.json`) on your GitHub account. Every connected device reads and saves that file:
- a second after you save a change
- when you open or return to the app
- every minute while it's open

It also works offline. Changes are kept on the device and sync when you're back online.
If both devices edit the same project, the newer save wins.

## Backup
**Money → Export backup / Import backup** saves or loads a JSON copy of everything.
