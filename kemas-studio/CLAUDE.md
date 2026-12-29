# KEMAS studio: rules for Claude
- Read README.md first. `plan.json` is the source of truth for posts.
- Never schedule or publish a post the owner has not approved, in chat or on the approval page.
- Never publish base costs, margins, commission, agent codes, or buyers' names and numbers. This repository is public.
- Use only facts the owner gave: no made-up reviews, order counts, prices or deadlines.
- The 117 orders figure is NOT for UM Legacy (owner, 24 Dec 2026). Do not use it until the owner says which shirt it is.
- Captions: follow "Caption voice" below. At most 5 hashtags.
- No bought followers, follow/unfollow bots or mass DMs.
- After any change: build, look at the output, then run `studio.py check`.
- Do not repeat a shirt within a post, and rotate designs between posts (owner's request).
- Leave out the Petronas F1 shirt (Mercedes, F1 and Petronas trademarks) unless the owner confirms they have the rights.
- Show only KEMAS's own shirt designs, supplied by the owner. Never invent designs.
- The owner supplies designs, videos, logo and references in the Google Drive folder "KEMAS Content Materials". Look there first and use only what is in it. On 24 Dec 2026 the owner also cleared the designs already on the KEMAS Instagram; `cutout_feed.py` cuts them out (UMS, Data Science, Agriscience, UNIMAS, UniSZA, UTM, FBIM).
- Reels use trending Gen Z songs attached through Buffer (`search_instagram_audio`). This needs Instagram connected to Buffer through Facebook Login.
- The owner's only job is to approve. Do the rest: choose, edit, write, pick the song, schedule.
- In Drive, never open buyers' payment receipts or the contact lists. Designs are in "5 Final designs (from app)".
- `shirts/` and `out/` stay out of git: client designs may be unreleased. Add a post's media with `git add -f` only once that post is approved.
- Approvals: the owner approves on their phone, on the private "KEMAS post approvals" artifact built by `review.py`. Its database holds `approvals/<post id>`. Count an approval only if its `v` matches the `data-v` now on the page. Keep the page phone-first and accessible: 44px+ buttons, readable text, alt text. Posts sit in three tabs (Approve, Scheduled, Posted) and move to Posted by themselves ten minutes after their time; set status `sent` once Buffer confirms it.
- Leave out PASUM (another brand's hem tag) and UM LE (low-resolution file) unless the owner sends new files.
- `plan.json` is not in git: the repo is public and it holds captions for unapproved client designs. `review.py` puts the current `plan.json` in the private artifact; restore from there if the container was reset.
- House style from now on (the owner's references, 24 Dec 2026): framed rounded card, huge white slanted title crossing the frame, script word over it, front and back of the shirt together, angled shards and halftone, vertical text down the sides, colour chips, bottom row with MOQ and DM. Templates `drop`, `vote`; reel scenes `flash`, `dropr`, `grid`, `say`. Also liked: real shirts photographed flat or worn, short feedback clips, dark fabric close-ups with a small logo. Use the style only, never other brands' logos, slogans, claims or designs.
- Reels should follow the owner's reference video (confirmed 24 Dec 2026): dark, slow push-ins, moving light, small logo, quick cuts. Scenes `film`, `cross`, `board`. People come only from the owner's real clips. Since 25 Dec 2026 the owner wants fabric movement in shirt reels: use `cloth` and `live` (below).
- When a scheduled post is remade, the old one stays in Buffer until the owner approves the new one; then replace it. If the owner asked for the change on the page, take the old one out of the queue at once.
- Read the page's answers at the start of every turn: the owner often answers without saying "done".
- Never show the designs listed in `hold` in `plan.json`: they are unpublished. Check every shirt in a post against it, approved posts included.
- The approval page does not alert Claude. The owner sends "done" in the chat; read the database then. Tell them this whenever you ask for approval.

## Mockup faults to keep off camera
- UMS crest (feed `ums-0/1`): the ring lettering is misspelled in the mockup. No close-ups; whole-shirt views only until the owner sends a corrected file.
- UTP sleeves carry a dark chevron logo and a race-track outline of unknown origin. Ask before zooming in on them.
- `cutout_feed.py` `PAIR` shirts had poster lettering over the hem, which is painted out. Keep hem close-ups short.
- The UTM 2026 shirt with gold shoulders (`utm-gold`) is MAROON and gold, never "hitam/black" (owner, 24 Dec). Check colour names against the owner before writing them.
- `um26-film` fades the front hem (poster lettering and a hem tag there); use `um26-whole` only for small whole-shirt views.
- Film reels: on-screen text is serious but nonchalant, few words (owner, 24 Dec). No playful hooks such as "Cuba zoom"; those broke the mood.

## Posting rhythm (owner, 24 Dec)
- Several posts a day, grouped in phases by style: cinematic reels together, design carousels/posters together, votes together, order info together.
- Start in the morning (just after 10:00) and leave exactly 2 hours between posts; make more posts when a day needs filling (owner, 25 Dec). The start minute varies by day.

### Slower rhythm (owner, 28 Dec 2026)
- The fast pace above was only to fill the account. Posts and reels are 3 to 4 hours apart; stories keep the fast pace. The owner first said from the 100th post, then "slow down now" (28 Dec), so it starts on 29 December 2026 (`SLOW` in `studio.py`; `check` enforces 3 hours).
- Slots: 10:05, 13:05, 16:35, 20:15. The strongest post of the day goes at 20:15. Move them when the account's own numbers say so.
- The aim is leads, not a catalogue: posts that answer a question, start a reply or get sent to a friend, with a soft DM line. Catalogue designs go in stories. The catalogue posts approved earlier are spread out at one a day (10:05) until 19 January; 13:05 and 20:15 from 4 January are kept free for new lead posts.
- Why: on 26 Dec five posts reached 28 to 440 people each; on 28 Dec, with a post nearly every hour, 11 of 12 reached under 25 (measured the same night). The best posts so far are the group chats, university drops people shared, and real finished shirts.
- Layouts are in `lead.js`: `soal`, `nak`, `borang`, `salin`, `nama`, `dicari`, `belah`, `kalendar`, `muzium`, `nota`; stories `sbesar`, `sdua`, `sfoto`, `stanya`, `sbaru`, `slima`. A day of stories is one plan entry (`st-<day>`) with a `times` list, one time per picture: the owner approves it once, and each picture is its own story in Buffer.

- Data Science crest (`data-0`) has the same misspelled ring as UMS: whole-shirt views only.

## Goal (owner, 25 Dec 2026)
- 200 followers by 31 December 2026 (was 2,000). Make as much effort as possible; the owner will send more materials.
- Reach came from shares, not from design close-ups. Favour posts people send to a friend: name several universities, ask people to tag someone from that uni, save-able checklists.
- Also post general printing services, and keep them broad (owner, 25 Dec). Use a different layout each time: `service.js` has `studio` (white, from the owner's 1 Dec post), `rack` (from the owner's poster), `spec`, `words`, `receipt` and the `sketch` reel scene. Services the owner has listed: jerseys, corporate wear, cotton shirts; minimum 10; delivery to Semenanjung, Sabah and Sarawak. Do not label a shirt with a fabric the owner has not confirmed.
- Keep posts clean (owner, 25 Dec): one short message per picture, few words, short captions. Do not repeat "MOQ 10 helai" or "konsultasi percuma". Set `"clean": 1` on every new `drop`, `ask` and `service.js` still. Say "cotton", not "kapas". Fabrics and add ons come from the owner's Instagram posts of 12 and 19 September.
- The ASiD (UiTM) shirt has a retro collar. Never call it a polo.
- Film reels: put text on the dark area above the collar, never over the shirt.
- `share.js` holds layouts made to be sent to a friend (`chat`, `bingo`, `search`, `score`, `mag`, `cuts`, `wall`). One idea per picture. Chats are jokes with no names: never write a made-up customer message.
- Buffer is on Essentials since 25 Dec: no 10-post limit. Schedule approved posts straight away, not as drafts.

## Video references for January (owner approved, 25 Dec 2026)
- TikTok: @jerseycustommalaya (a personality ordering shirts), @fifty7k.sportswear (cover the event, not the shirt), @jim_apparel (photo slides by occasion, such as Family Day), @otusscreenprinting and @lprg.store (how it is made). Retak Apparel stays a style reference only.
- Pattern: people, events and process got the views; "order now" promos got a few hundred. Some big numbers were ads.
- Copy the idea, never their footage, designs, slogans or claims. Process and people scenes need the owner's real clips.

## 3D shirts in videos
The owner wants every shirt in reels and videos to look 3D; flat drawings are fine for posters only. `python3 warp3d.py [usm utp fbim unisza utm26 unimas]` bends the owner's flat artwork onto the UM shirt body with real folds (no redrawing, no AI images) and writes `out/cut/<name>3-0.png` (front), `<name>3-1.png` (back), `<name>3-duo.png` and `utm263-film.png`. Use those names in scenes. Run `cutout_feed.py` first if `out/cut` is empty. On backs, the part hidden behind the front shirt is mirrored from the visible side, so avoid close-ups of the left sleeve on a back.

## Real photos and new designs (26 Dec 2026)
The owner sent more of their own designs. `shirts/real/*.jpg` are photos of finished shirts on a mannequin (UMS short and long sleeve, UniSZA long sleeve, UNIMAS striped front); use them with the `real` scene (reel) and the `pair` / `photo` slides. Crop out the biscuit tin under the mannequin and any person in the background. Mockups: `cutout_new.py` writes `burung-duo`, `burung-film` (UNIMAS hornbill) and `krim-0/1/duo` (UNIMAS cream; low resolution, no close-ups, the tagline is unreadable). `bands` is an A/B/C poster.
Not in use until the owner sends clean files: the UTM / ASIMED mosque muslimah shirt (misspelt text in the picture) and the Da Vinci Club shirt (the UMS logo is overprinted).

The owner confirmed (25 Dec 2026) that the UNIMAS striped shirt with the JEDX logo can be shown.

## Caption voice (owner, 25 Dec 2026; for every future caption)
Write as a Gen Z social media manager for a custom shirt brand, texting a close friend, not advertising:
- All lowercase. Short, punchy sentences. No full stops at the end of sentences.
- Casual, self-aware, slightly unhinged. Mix Malay and English from time to time.
- Subtle current phrasing ("lowkey", "real", "rent-free", "not me doing x", "it's giving"). Never "lit", "fam", "fleek", "yeet", "slay" or "bussin".
- Most captions have no emoji (owner, 26 Dec: likes the text, but an emoji on every caption is too much). About one post in five gets a single one (💀 😭 ✨ 👀), where it helps the joke, never two posts in a row. Never 🚀 or 🔥.
- Subtle, low-pressure call to action ("dm je if u care", "and run").
- The fact rules above still apply: no invented claims, even as a joke.
On 26 Dec 2026 the owner agreed to rewrite the captions of every scheduled post in this voice; all are done.

## Moving shirts in reels (owner, 25 Dec 2026)
Every shirt reel should feel filmed: uneven wind, ripples, turning, moving light and shadow, slow camera, motion blur, soft background. 6 to 8 seconds for a single-shirt reel. Never change the design. `cloth.js`:
- `cloth`: the owner's picture on a moving 3D body (WebGL, no AI video). Pictures are `out/cut/x-*.png`, made by `skin.py` (after `warp3d.py`, `cutout_feed.py`, `cutout_new.py`). Backgrounds: `wall` (leaf shadows), `sky`, `net` (goal net), `spot` (one bold wall, spotlight), `cd`, `paper`, `aura`, `pitch`, `studio`; textures come from `backdrops.py`. Give each shirt in a reel its own background, and all of them the same `zoom` so the sizes match. Turn right round only with shirts made by `warp3d.py`.
- `live`: a real photo filmed by a moving hand-held camera, with a breeze. Needs `<photo>-map.png` from `photo_layers.py`. Cut fast (0.7 to 0.9 s) with `whip`.
- Background ideas come from Pinterest (allowed in this environment since 25 Dec 2026): look for the idea, never copy a picture.
- `mood`: words only, on one of the backgrounds.
Do not go back to the lightning-frame look (`dropr`, `flash`, `say`) for new reels: the owner is tired of it.
A shirt next to a tilted one (UMS) should be tilted too.
Shirts shown together must all be 3D with the same angle (owner, 26 Dec), never flat drawings beside 3D ones:
- Tilted like UMS: `render.js` job with `template: cloth`, `image: out/cut/x-<name>-0.png`, `yaw [15,15]`, `roll -12`, `pitch -6`, `clear 1`, 1300 x 1300, then trim to `out/cut/<name>-tilt-0.png`. Scale the colours after, because the light turns whites cream.
- Front-on like UTP and ASiD: rotate the tilted ones upright (`ums-up`, `data-up`, `agri-up`). One shirt per cell, front only.

## Group AJK series (owner, 27 Dec 2026)
The group chat poster (26 Dec, about 300 views in its first hours) became a story told in episodes. The owner wants them as pictures or carousels in the look of the first one, NOT reels: `chat` in `share.js`, two slides each (setup, then punchline), with an `ep` tag. One episode a night around 8 pm. No names and no roles; only KEMAS is labelled. The badly drawn shirt is a joke, not a KEMAS design. It is fiction: never present it as a real customer chat. `chatreel` in `chat.js` is the rejected moving version.
Last episode: the owner asked (27 Dec) for a new design, the one exception to "never invent designs". The first try (green dragon-headed knight, gold trim, full print) was rejected; the owner wanted black and white on a black shirt, "simple and neat". Now: a dragon coiled round a chess rook (the owner did not want the king), colours flipping on a 2 x 2 board (`naga3-0/1`, drawn in code by `naga.py`, no AI images). It is labelled "Concept design"; never say it was ordered or printed. Slides `versus` and `finale` in `share.js`. Any other new design needs the owner's request.

## Design catalogue (owner, 28 Dec 2026)
Drive folder "KEMAS Apparel - 1000 Shirt Designs": 20 collections of 50 designs, codes KA0001 to KA1000 (Pusaka, Arus, Protokol, Taring, Urat, Songket, Paddock, Larat, Bara, Falak, Klasik, Gelanggang, Denai, Kota, Pecut, Kembang, Lautan, Prisma, Rentak, Jelajah). The owner cleared them for later content. They have no club or client: use them only to show the range of options ("pick one, we put your name on it"), never as a finished order, a real club's shirt or something customers bought.
The collection PDFs open through the Drive connector (front and back pictures of 960 x 640, fine for grids and votes, too small for one big shirt). The zips with larger JPG and SVG files are over its 10 MB limit. Look at each design before use (text, Arabic wording, other brands' marks).
- Catalogue posts (`k-<collection>`, `katalog.js`): one carousel per collection, a cover plus five designs. They fill the hours between the normal posts, so about one post an hour.
- Never literal (owner rejected these as "slop", 28 Dec): no ball, shuttlecock, court or flower-label posters, no sport word that repeats what is on the shirt. Pick pattern designs and a calm layout, and let the shirt be the picture.
- Some catalogue shirts have broken Arabic digits (a solid box or bar): KA0004, 0009, 0013, 0016, 0022, 0045, 0048, 0452, 0454, 0461, 0477, 0493. Check every number before using a back view, and never cut an Arabic word in half.
- Every collection gets its own poster style. Never reuse a style from another collection or from the older posters.
- Styles already used also include `kad`, `panel`, `rel`, `gantung`, `langit`, `nombor` (from the owner's references of 28 Dec: card with stickers, tab frame, clothes rail, metal wall, blackletter sky, font sheet).
- Leave out shirts with three parallel sleeve bars (KA0871-0880 and others): too close to Adidas.
- Never mention how many designs there are.
- Pictures: extract from the collection PDF to `shirts/kat/<code>.jpg` with `names.json`, enlarge 2x, then `katalog.py` cuts out front (`-0`) and back (`-1`).
- "Hem Tag Series 01" (KA1001 to KA1050, added by the owner 28 Dec 2026): ten collections, each shirt with a small KEMAS tag above the front hem. The PDF and zip are both over the Drive connector's 10 MB limit; twelve designs were cut from the preview JPG. Eight are used in the looks `tag` and `cip`. Left out: KA1001, KA1004 and KA1021 (real Universiti Malaya name or crest) and KA1046 (three shoulder stripes).
- Styles used since: `tag` (woven label on cloth), `cip` (paint cards), `lif` (lift with a mirror), `gerbang` (sunlit arches).
- Never call the hem tag shirts a "series" in posts (owner, 28 Dec): the KEMAS tag on the hem is simply how the shirts should have been branded from the start, replacing the odd printed logo.
- `armpit.py` hides the pale sliver under the arms of dark cut-outs.

### Game look and hem tag shirts (owner, 30 Dec 2026)

- New content uses hem tag shirts (KA1001 to KA1050). The KA0001 to KA1000 shirts carry the KEMAS logo awkwardly on the chest: before using one, run `python3 retag.py <code> ...`, which removes the printed logo (front and back) and sews the hem tag on. Originals stay in `out/cut/logo/`. Look at every result; small words under the logo (MARBLE, KUCHING) need removing by hand.
- Put the shirts KEMAS really made first (UMS, USM, UTP, UTM, UNIMAS, UniSZA, FBIM, UNITEN, ASiD, UM): they were ordered and worn, while the KA shirts are only designs (owner, 30 Dec: "dont forget the first few designs"). `game.py real` puts them in the game scenes.
- The owner likes scenes in the look of an early-2000s open-world game. `game.py` puts the real cut-outs into the scenes `out/cut/scene-*.png` ; `game` in `lead.js` shows them. Generate each scene WITHOUT shirts and add the owner's cut-outs in code, so designs and tags stay exact. These invented game characters are the one exception to "people come only from the owner's real clips".
- Stick to the look of the owner's references (30 Dec: "stick with the gta ones, no need to change it"): sunny 1990s Los Angeles streets and backyards, palms, old cars, a man in a white tank top and jeans, big shirts, NO text on the picture. Current scenes: `bags`, `yard`, `fence`. The Malaysian versions (kampung, pasar, abang, flat) are not in use.
- Original characters, plain clothes and shoes. Never the characters, logo, lettering or map of a real game, and never another clothing brand's name.
- Scenes come from Canva `generate-image` (the preview is tiny): put them on pages of one Canva design with `update_fill`, then export at 1080 x 1350. When Canva refuses (its free monthly allowance), Figma `generate_image` works and uses Figma AI credits.
