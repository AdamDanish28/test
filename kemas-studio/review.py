#!/usr/bin/env python3
"""Build the owner's approval page from plan.json: review.py OUTDIR (then publish the folder as the artifact).
Approvals are saved in the page's db as approvals/<post id> = {status, note, v}. An approval counts only while v matches."""
import hashlib, html, json, shutil, sys
from datetime import datetime
from pathlib import Path
import studio
R, O = studio.ROOT, Path(sys.argv[1]); shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True)
DONE = {"sent": ("Posted", "Posted"), "scheduled": ("Scheduled in Buffer", "Scheduled"), "queued": ("Approved. Goes into Buffer when there is space", "Approved")}
e = html.escape; posts = sorted(studio.load_plan()["posts"], key=lambda p: (p["status"] in DONE, p["status"] == "sent"))  # waiting ones first
NAME = {"reel": "Reel", "poster": "Poster", "carousel": "Carousel", "story": "Story"}


def version(p):
    h = hashlib.sha256(json.dumps([p.get("caption"), p["when"], p.get("song")] + ([p["times"]] if p.get("times") else [])).encode())
    for f in studio.media_files(p): h.update(f.read_bytes())
    return h.hexdigest()[:12]


def clock(p):
    f = lambda t: f"{t.hour % 12 or 12}:{t:%M} {'am' if t.hour < 12 else 'pm'}"; ts = p.get("times")
    return f"{len(ts)} stories, {f(datetime.strptime(ts[0], '%H:%M'))} to {f(datetime.strptime(ts[-1], '%H:%M'))}" if ts else f(datetime.fromisoformat(p["when"]))


def card(p):
    fs = studio.media_files(p); i = p["id"]; t = datetime.fromisoformat(p["when"]); alts = p.get("alt", [])
    alt = lambda k: e(alts[k] if k < len(alts) else p["title"])
    gone = p["kind"] == "reel" and p["status"] == "sent"   # posted reels keep only their cover: the page may hold 256 MB
    for f in fs if not gone else []: shutil.copy(f, O / f.name)
    if gone:
        shutil.copy(R / f"out/media/{i}-cover.jpg", O)
        m = f'<img src="{i}-cover.jpg" alt="{alt(0)}" loading="lazy" width="1080" height="1920">'; m2 = '<p class="song">This reel is on Instagram.</p>'
    elif p["kind"] == "reel":
        shutil.copy(R / f"out/media/{i}-cover.jpg", O)
        m = f'<video controls playsinline preload="none" poster="{i}-cover.jpg" src="{i}.mp4" aria-label="{alt(0)}"></video>'
        s = p["song"]; m2 = f'<p class="song"><b>Song: {e(s["title"])}</b> by {e(s["displayArtist"])}. {"You hear only the message sounds here" if p["scenes"][0]["template"] == "chatreel" else "The video is silent here"}; Buffer adds the song when it posts. <a href="https://www.instagram.com/reels/audio/{s["audioId"]}/" target="_blank" rel="noopener">Listen on Instagram</a></p>'
    elif len(fs) > 1:
        m = f'<div class="car" id="car-{i}" tabindex="0" role="region" aria-label="{len(fs)} slides, swipe sideways">' + "".join(f'<img src="{f.name}" alt="Slide {k + 1} of {len(fs)}: {alt(k)}" loading="lazy" width="1080" height="{1920 if p["kind"] == "story" else 1350}">' for k, f in enumerate(fs)) + f'</div><div class="nav"><button type="button" data-go="-1" data-car="car-{i}">Previous</button><span aria-hidden="true">{len(fs)} slides</span><button type="button" data-go="1" data-car="car-{i}">Next</button></div>'; m2 = ""
    else:
        w, h = (1080, 1920) if p["kind"] == "story" else (1080, 1350)
        m = f'<img src="{fs[0].name}" alt="{alt(0)}" loading="lazy" width="{w}" height="{h}">'; m2 = ""
    cap = f'<details open><summary>Caption</summary><p class="cap" lang="ms">{e(p["caption"])}</p></details>' if p.get("caption") else '<p class="cap">Stories have no caption.</p>'
    return f'''<article id="{i}" data-v="{version(p)}" data-s="{"sent" if p["status"] == "sent" else "scheduled" if p["status"] in DONE else p["status"]}" data-t="{p["when"][:11] + p.get("times", [p["when"][11:]])[-1]}:00+08:00" class="{p["kind"]}" aria-labelledby="h-{i}"><div class="media">{m}</div><div class="info"><p class="when">{t:%A %-d %b}, {clock(p)} · {NAME[p["kind"]]}</p><h2 id="h-{i}">{e(p["title"])}</h2>{m2}{cap}
<div class="act">{f'<p class="sch">{DONE[p["status"]][0]}</p>' if p["status"] in DONE else f'<button type="button" class="ok" data-ok="{i}" aria-pressed="false" disabled>Approve</button>'}<button type="button" class="ch" data-ch="{i}" aria-expanded="false" aria-controls="f-{i}" disabled>Ask for a change</button></div>
<form id="f-{i}" data-form="{i}" hidden><label for="n-{i}">What should change?</label><textarea id="n-{i}" rows="3"></textarea><button type="submit" class="ok">Send change</button></form><p class="st" id="s-{i}" role="status"></p></div></article>'''


def tile(p):
    t = datetime.fromisoformat(p["when"]); f = f'{p["id"]}-cover.jpg' if p["kind"] == "reel" else studio.media_files(p)[0].name
    return f'<li id="l-{p["id"]}"><a href="#{p["id"]}"><img src="{f}" alt="" loading="lazy"><span><b>{e(p["title"])}</b>{t:%a %-d %b}, {clock(p)} · {NAME[p["kind"]]}</span><em id="t-{p["id"]}">{DONE.get(p["status"], ("", "Waiting"))[1]}</em></a></li>'


CSS = '''@font-face{font-family:Oswald;src:url(oswald.woff2);font-weight:200 700}@font-face{font-family:"Public Sans";src:url(public-sans.woff2);font-weight:100 900}
:root{color-scheme:dark}*{box-sizing:border-box;min-width:0}html{scroll-padding-top:84px}[hidden]{display:none!important}
body{margin:0;background:#14110e;color:#f3ece0;font:17px/1.55 "Public Sans",system-ui,sans-serif;overflow-x:clip;padding-bottom:calc(96px + env(safe-area-inset-bottom))}
h1,h2,b,button,summary{font-family:Oswald,Impact,sans-serif}h1,h2{line-height:1.1;margin:0;font-weight:700}h1{font-size:clamp(34px,9vw,52px)}h2{font-size:29px}
header,main{max-width:1080px;margin:auto;padding:0 16px}header{padding-top:24px}header p{max-width:60ch;margin:10px 0 18px}
ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:0 28px}
li a{display:grid;grid-template-columns:52px minmax(0,1fr) auto;gap:12px;align-items:center;padding:9px 0;min-height:70px;color:inherit;text-decoration:none;border-bottom:1px solid #4a4036}li img{width:52px;height:52px;object-fit:cover;border-radius:4px}
li b{display:block;font-size:18px;line-height:1.25;font-weight:600}li span{font-size:15px;color:#d8ccb9}li b{color:#f3ece0}em{font-style:normal;font-weight:700;font-size:15px;color:#e5bd74}em.y{color:#8fe3b0}em.c{color:#ffb59a}
article{padding:36px 0 40px;border-bottom:1px solid #4a4036;display:grid;gap:18px}.media img,video{width:100%;height:auto;display:block;border-radius:6px;background:#000}video{aspect-ratio:9/16;max-height:82vh;object-fit:contain}.story .media img{max-width:340px;margin:auto}
.car{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px}.media .car img{flex:0 0 90%;width:90%;scroll-snap-align:start}.nav{display:flex;justify-content:space-between;align-items:center;margin-top:10px}
.when{margin:0 0 4px;color:#e5bd74;font-weight:600}.song{margin:12px 0 0}a{color:#f0cd8b}summary{font-size:19px;padding:12px 0;min-height:48px;cursor:pointer}.cap{white-space:pre-line;margin:0 0 10px;overflow-wrap:anywhere}
button{font-size:19px;font-weight:600;min-height:52px;padding:8px 20px;border-radius:6px;border:2px solid #e5bd74;background:none;color:#f3ece0;cursor:pointer;touch-action:manipulation}button.ok{background:#e5bd74;color:#14110e}button[aria-pressed=true]{background:#8fe3b0;border-color:#8fe3b0}button:disabled{opacity:.55;cursor:default}
.sch{margin:0;align-self:center;font-weight:700;color:#8fe3b0}.act{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px}form{margin-top:16px;display:grid;gap:10px}form[hidden]{display:none}label{font-weight:700}textarea{font:17px/1.5 "Public Sans",sans-serif;width:100%;padding:12px;border-radius:6px;border:2px solid #b9a88e;background:#fff;color:#14110e}.st{margin:12px 0 0;min-height:1.5em}
.tabs{position:sticky;top:0;z-index:2;background:#14110e;border-bottom:1px solid #4a4036}.tabs div{max-width:1080px;margin:auto;padding:8px 16px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.tabs button{padding:6px 4px;font-size:18px;border-color:#4a4036}.tabs button[aria-pressed=true]{background:#f3ece0;border-color:#f3ece0;color:#14110e}.none{margin:0;padding:22px 0}
:focus-visible{outline:3px solid #fff;outline-offset:3px}.bar{position:fixed;inset:auto 0 0;background:#2a221b;border-top:2px solid #e5bd74;padding:12px 16px calc(12px + env(safe-area-inset-bottom));display:flex;justify-content:center;align-items:center;gap:20px}.bar p{margin:0;font-weight:700}
@media(min-width:760px){article{grid-template-columns:minmax(0,400px) minmax(0,1fr);gap:36px}}@media(max-width:380px){.act{grid-template-columns:1fr}}@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}'''
JS = '''{const $=i=>document.getElementById(i),A=[...document.querySelectorAll('article')],S={},TB=[...document.querySelectorAll('[data-tab]')],G={};let col=null,done=false,tab='',key='';
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const W=A.filter(a=>!['scheduled','sent'].includes(a.dataset.s)),cur=a=>{const d=S[a.id];return d&&d.v===a.dataset.v&&d.status!=='waiting'?d:null};
const show=t=>{tab=t;for(const b of TB)b.setAttribute('aria-pressed',b.dataset.tab===t);for(const a of A)a.hidden=$('l-'+a.id).hidden=G[a.id]!==t;$('none').hidden=A.some(a=>G[a.id]===t);$('none').textContent={ask:'Nothing to approve right now.',next:'Nothing is scheduled.',gone:'Nothing has been posted yet.'}[t];document.querySelector('.bar').hidden=t!=='ask'||!W.length;for(const v of document.querySelectorAll('article[hidden] video'))v.pause()};
const place=()=>{const now=Date.now();for(const a of A){const late=now>+new Date(a.dataset.t)+6e5;G[a.id]=W.includes(a)?'ask':a.dataset.s==='sent'||late?'gone':'next';if(G[a.id]==='gone'){const c=a.querySelector('.act'),q=a.querySelector('.sch');q.textContent=a.dataset.s==='sent'?'Posted':'Its time has passed, so it should be on Instagram';c.querySelector('.ch')?.remove();a.querySelector('form')?.remove()}}
const g=A.filter(a=>G[a.id]==='gone').sort((x,y)=>y.dataset.t.localeCompare(x.dataset.t)),k=g.map(a=>a.id).join();if(k!==key){key=k;for(const a of g){$('l-'+a.id).parentNode.append($('l-'+a.id));a.parentNode.append(a)}}
for(const b of TB)b.querySelector('span').textContent=A.filter(a=>G[a.id]===b.dataset.tab).length;show(tab||(W.length?'ask':'next'))};
const jump=()=>{const a=$(decodeURIComponent(location.hash.slice(1)));if(a&&G[a.id]){show(G[a.id]);a.scrollIntoView()}};
const draw=()=>{place();let n=0,m=0;for(const a of A){const d=cur(a),sch=!W.includes(a),gone=G[a.id]==='gone',ok=d?.status==='approved',ch=d?.status==='change',t=$('t-'+a.id),b=a.querySelector('[data-ok]');if(!sch){n+=ok;m+=!d}if(b){b.setAttribute('aria-pressed',ok);b.textContent=ok?'Approved':'Approve'}
t.textContent=gone?'Posted':ch?'Change asked':sch?'Scheduled':ok?'Approved':'Waiting';t.className=!gone&&ch?'c':sch||ok?'y':'';$('s-'+a.id).textContent=gone?'':ch?'Saved: “'+d.note+'” Nothing has changed yet. Send “done” to Claude in the chat and Claude will make the new version.':sch?'':ok?'Approved. Tap again to undo.':S[a.id]&&S[a.id].v!==a.dataset.v?'Updated since your last answer. Please check it again.':''}
$('count').textContent=m?m+(m===1?' post':' posts')+' waiting for you':'All answered';const nc=A.filter(a=>G[a.id]!=='gone'&&cur(a)?.status==='change').length;if(col)$('msg').textContent=nc||!m&&W.length?'Now send "done" to Claude in the chat.':'';const all=$('all');all.disabled=!col||!m;all.hidden=!W.length};
const save=async(id,status,note)=>{const s=$('s-'+id);s.textContent='Saving…';try{await col.doc(id).set({status,note:note||'',v:$(id).dataset.v,at:new Date().toISOString()});return true}catch{draw();s.textContent='That did not save. Check your connection and try again.';return false}};
const off=()=>{if(done)return;$('msg').textContent='Approve buttons are not available in this view. Open this page while signed in to Claude, or reply in the chat.'};
document.addEventListener('click',async ev=>{const b=ev.target.closest('button');if(!b)return;if(b.dataset.tab){show(b.dataset.tab);if($('tabs').getBoundingClientRect().top<=0)$('tabs').previousElementSibling.scrollIntoView({block:'end'});return}if(b.dataset.ok){const on=b.getAttribute('aria-pressed')==='true';b.disabled=true;await save(b.dataset.ok,on?'waiting':'approved');b.disabled=false}
else if(b.dataset.ch){const f=$('f-'+b.dataset.ch);f.hidden=!f.hidden;b.setAttribute('aria-expanded',!f.hidden);if(!f.hidden)f.querySelector('textarea').focus()}
else if(b.dataset.car){const c=$(b.dataset.car);c.scrollBy({left:b.dataset.go*c.clientWidth*.92,behavior:still?'auto':'smooth'})}
else if(b.id==='all'){b.disabled=true;for(const a of W){if(cur(a))continue;if(!await save(a.id,'approved'))break}draw()}});
document.addEventListener('submit',async ev=>{ev.preventDefault();const id=ev.target.dataset.form,t=$('n-'+id),v=t.value.trim();if(!v){t.focus();$('s-'+id).textContent='Write what should change first.';return}if(await save(id,'change',v)){t.value='';try{localStorage.removeItem('n-'+id)}catch{}ev.target.hidden=true;const c=$(id).querySelector('[data-ch]');c.setAttribute('aria-expanded','false');c.focus()}});
document.querySelectorAll('textarea').forEach(t=>{try{t.value=localStorage.getItem(t.id)||''}catch{}t.oninput=()=>{try{localStorage.setItem(t.id,t.value)}catch{}}});
draw();jump();addEventListener('hashchange',jump);setInterval(draw,6e4);setTimeout(off,10000);(async()=>{const db=await window.claude?.use?.('db');if(!db)return off();const c=db.collection('approvals');c.onSnapshot(q=>{for(const k in S)delete S[k];for(const d of q.docs)S[d.id]=d.data();if(!q.metadata?.fromCache&&!done){done=true;col=c;document.querySelectorAll('.act button').forEach(b=>b.disabled=false)}draw()},off)})().catch(off)}'''
for f in ("oswald", "public-sans"): shutil.copy(R / f"assets/fonts/{f}.woff2", O)
shutil.copy(R / "plan.json", O)   # private backup: unapproved plans are not pushed to the public repo
(O / "index.html").write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>KEMAS post approvals</title>
<meta name="claude:search" content="Approval page for KEMAS APPAREL Instagram posts. Lists each reel, poster, carousel and story with its date, caption and song, has buttons to approve a post or ask for a change, and keeps posts to approve, scheduled posts and posted ones in three tabs. Phone-first, dark brown and gold. A social media content calendar and sign-off board.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>{CSS}</style></head><body>
<header><h1>Approve your posts</h1><p>Approve each post or ask for a change, then send “done” to Claude in the chat. Claude does not see your answers until you do. If you ask for a change, the new version appears here for you to approve. Times are Malaysia time.</p></header>
<nav class="tabs" id="tabs" aria-label="Which posts to show"><div><button type="button" data-tab="ask" aria-pressed="false">Approve <span></span></button><button type="button" data-tab="next" aria-pressed="false">Scheduled <span></span></button><button type="button" data-tab="gone" aria-pressed="false">Posted <span></span></button></div></nav>
<main><p class="none" id="none" role="status" hidden></p><ul>{"".join(map(tile, posts))}</ul>{"".join(map(card, posts))}</main>
<div class="bar"><div><p id="count" role="status"></p><p id="msg" role="status" style="font-weight:500;font-size:15px"></p></div><button type="button" class="ok" id="all" disabled>Approve the rest</button></div><script>{JS}</script></body></html>''')
print("\n".join(sorted(f.name for f in O.iterdir())))
