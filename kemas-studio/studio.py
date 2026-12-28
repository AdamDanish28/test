#!/usr/bin/env python3
"""KEMAS studio: shirt designs, posters, reels and the posting queue.

  studio.py shirts              cut the owner's mockups out of their backgrounds
  studio.py build [post-id ...] make the media for plan.json (all posts by default)
  studio.py footage FILE        cut a raw video into a branded reel (see --help)
  studio.py check               test everything against Instagram's limits
  studio.py queue               write out/queue.json, what the scheduler needs
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo
import numpy as np

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / "out/media"
FPS = 30
BRAND = json.loads((ROOT / "brand.json").read_text())
SLOW = datetime(2027, 1, 2)
REEL, FEED = (1080, 1920), (1080, 1350)


def run(*cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, **kw)
    if r.returncode:
        sys.exit(f"{cmd[0]} failed:\n{r.stderr.decode()[-2500:]}")
    return r.stdout


def load_plan():
    return json.loads((ROOT / "plan.json").read_text())


def render(jobs):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(jobs, f)
    try:
        run("node", ROOT / "render.js", "jobs", f.name)
    finally:
        Path(f.name).unlink()


# ---------------------------------------------------------------- footage
def probe(p):
    d = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p))
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    return {"dur": float(d["format"]["duration"]), "w": v["width"], "h": v["height"], "codec": v["codec_name"],
            "pix": v.get("pix_fmt"), "audio": any(s["codec_type"] == "audio" for s in d["streams"]), "bytes": int(d["format"]["size"])}


def best_moments(video, count, length):
    """Start times of the sharpest, liveliest, best-lit parts, in story order."""
    dur, hz, w, h = probe(video)["dur"], 5, 360, 360
    raw = run("ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={hz},scale={w}:{h},format=gray", "-f", "rawvideo", "-")
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    fine = f[:, 1:-1, 1:-1] * 4 - f[:, :-2, 1:-1] - f[:, 2:, 1:-1] - f[:, 1:-1, :-2] - f[:, 1:-1, 2:]
    sharp = np.abs(fine).mean((1, 2))                                  # fine detail vanishes when focus is lost
    move = np.r_[0, np.abs(np.diff(f, axis=0)).mean((1, 2))]
    lum = f.mean((1, 2)); light = np.exp(-((lum - 122) / 62) ** 2)
    rank = lambda x: x.argsort().argsort() / max(1, len(x) - 1)
    score = (rank(sharp) + .7 * rank(np.minimum(move, 18))) * light - (move > 32) * 1.5   # a jump cut or whip pan
    score -= (sharp < .45 * np.percentile(sharp, 85)) * 1.5                                # blurry or nearly black
    span = max(1, int(round(length * hz))); picks = []
    last = max(0, min(len(f) - span, int((dur - length) * hz)))
    windows = sorted(range(0, last + 1), key=lambda i: -score[i:i + span].mean())
    for i in windows:
        if all(abs(i - j) >= span for j in picks): picks.append(i)
        if len(picks) == count: break
    if len(picks) < count:
        sys.exit(f"{Path(video).name} is too short for {count} cuts of {length}s. Use fewer --cuts.")
    return [i / hz for i in sorted(picks)]


def transcribe(video, start, dur, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Spoken captions need: pip install faster-whisper")
    raw = run("ffmpeg", "-v", "error", "-ss", start, "-t", dur, "-i", video, "-ac", 1, "-ar", 16000, "-f", "f32le", "-")
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.float32), language=lang, word_timestamps=True, initial_prompt="KEMAS Apparel, jersey, kelab, design.")
    words = [w for s in segs for w in s.words]
    out = []
    for i in range(0, len(words), 4):
        g = words[i:i + 4]; end = words[i + 4].start if i + 4 < len(words) else g[-1].end + .3
        out.append([round(g[0].start, 2), round(end, 2), "".join(w.word for w in g).strip()])
    return out


# ---------------------------------------------------------------- building
def scene_video(s, i, tmp):
    dur, frames = s["dur"], round(s["dur"] * FPS); dst = tmp / f"s{i}.mp4"; fr = tmp / f"f{i}"
    clip = s["template"] == "clip"
    render([{**s, "template": "overlay" if clip else s["template"], "clear": clip, "w": REEL[0], "h": REEL[1], "frames": frames, "fps": FPS, "first": i == 0, "out": str(fr)}])
    enc = ["-r", FPS, "-frames:v", frames, "-c:v", "libx264", "-preset", "medium", "-crf", 21 if s["template"] in ("film", "cross", "board") else 18, "-maxrate", "9M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-video_track_timescale", 15360, "-an", dst]
    if clip:
        look = "eq=contrast=1.06:saturation=1.08"
        run("ffmpeg", "-y", "-v", "error", "-ss", s["at"], "-t", dur + .2, "-i", ROOT / s["clip"], "-framerate", FPS, "-i", fr / "%04d.png", "-filter_complex",
            f"[0:v]fps={FPS},scale={REEL[0]}:{REEL[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={REEL[0]}:{REEL[1]},setsar=1,{look},tpad=stop_mode=clone:stop_duration=1[v];[v][1:v]overlay=format=auto,format=yuv420p", *enc)
    else:
        run("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", fr / "%04d.jpg", "-vf", "scale=out_range=tv,format=yuv420p", *enc)
    shutil.rmtree(fr)
    return dst


def chat_sounds(p, dst):
    """Our own soft message sounds for chat reels: a pop for each message, light ticks while typing."""
    import math, wave, array
    r, total = 44100, sum(s["dur"] for s in p["scenes"]); buf = array.array("f", bytes(4 * int(r * (total + .5)))); at = 0
    def tone(t, f0, f1, d, v):
        for n in range(int(d * r)):
            x = n / r; i = int(t * r) + n
            if i < len(buf): buf[i] += v * math.sin(2 * math.pi * (f0 * x + (f1 - f0) * x * x / (2 * d))) * math.exp(-x * 5 / d) * min(1, x * 400)
    for s in p["scenes"]:
        for m in s.get("rows", []) if s["template"] == "chatreel" else []:
            me = m["k"] == "me"; tone(at + m["t"], 520 if me else 780, 1050 if me else 620, .13, .5)
            for k in range(int(m["type"] / .085) if me else 0): tone(at + m["t"] - m["type"] + k * .085, 2100 + 300 * (k % 3), 1500, .018, .09)
        if s["template"] == "chatend": tone(at, 300, 720, .3, .35)
        at += s["dur"]
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes(array.array("h", (int(max(-1, min(1, v)) * 32000) for v in buf)).tobytes())


def build_reel(p):
    scenes = p["scenes"]; dst = MEDIA / f"{p['id']}.mp4"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with ThreadPoolExecutor(4) as ex:
            parts = list(ex.map(lambda a: scene_video(a[1], a[0], tmp), enumerate(scenes)))
        (tmp / "list.txt").write_text("".join(f"file '{x}'\n" for x in parts))
        total = sum(s["dur"] for s in scenes); talk = any(s.get("speech") for s in scenes)
        # No music in the file: the song in p["song"] is attached through Buffer, so Instagram's licence covers it
        inputs, filt, mix, at = ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=stereo"], ["[1:a]anull[m]"], ["[m]"], 0.0
        for s in scenes:
            if s.get("speech"):
                k = 1 + len(mix)
                inputs += ["-ss", str(s["at"]), "-t", str(s["dur"]), "-i", ROOT / s["clip"]]
                filt.append(f"[{k}:a]adelay={int(at * 1000)}:all=1[v{k}]"); mix.append(f"[v{k}]")
            at += s["dur"]
        if any(s["template"] == "chatreel" for s in scenes):
            chat_sounds(p, tmp / "chat.wav"); k = 1 + len(mix)
            inputs += ["-i", tmp / "chat.wav"]; filt.append(f"[{k}:a]aformat=channel_layouts=stereo[v{k}]"); mix.append(f"[v{k}]")
        filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{total}{',loudnorm=I=-14:TP=-1.5' if talk else ''},aresample=44100[a]")
        run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", 0, "-i", tmp / "list.txt", *inputs, "-filter_complex", ";".join(filt),
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", total, "-movflags", "+faststart", dst)
    run("ffmpeg", "-y", "-v", "error", "-ss", p.get("cover_at", 1), "-i", dst, "-frames:v", 1, "-q:v", 3, MEDIA / f"{p['id']}-cover.jpg")
    return [dst]


def media_files(p):
    if p["kind"] == "reel": return [MEDIA / f"{p['id']}.mp4"]
    n = len(p["slides"])
    return [MEDIA / (f"{p['id']}-{i + 1}.jpg" if n > 1 else f"{p['id']}.jpg") for i in range(n)]


def build(posts):
    MEDIA.mkdir(parents=True, exist_ok=True)
    if not (ROOT / "out/cut/logo.png").exists(): run(sys.executable, ROOT / "cutout.py")
    for p in posts:
        if p["kind"] == "reel":
            build_reel(p)
        else:
            w, h = REEL if p["kind"] == "story" else FEED
            tmp = [f.with_suffix(".png") for f in media_files(p)]
            render([{**s, "w": w, "h": h, "out": str(t)} for s, t in zip(p["slides"], tmp)])
            for t, f in zip(tmp, media_files(p)):
                run("ffmpeg", "-y", "-v", "error", "-i", t, "-q:v", 2, "-pix_fmt", "yuvj444p", f); t.unlink()
        print("built", p["id"], flush=True)


# ---------------------------------------------------------------- checks and queue
def check(posts):
    bad, last = [], {}
    for p in posts:
        e = lambda m: bad.append(f"{p['id']}: {m}")
        cap = p.get("caption", "")
        if p["kind"] != "story" and not cap: e("no caption")
        if len(cap) > 2200: e("caption over 2,200 characters")
        if len(re.findall(r"#\w+", cap)) > 5: e("more than 5 hashtags")
        blob = json.dumps(p).lower()
        for w in ("rm14", "commission", "komisen", "[", "todo"):
            if w in (cap.lower() if w == "[" else blob): e(f"contains '{w}'")
        for w in load_plan().get("hold", []):
            if re.search(rf"(?<![a-z]){re.escape(w)}", blob): e(f"shows an unpublished design: {w}")
        if p["kind"] == "reel" and not p.get("song") and not any(s.get("speech") for s in p["scenes"]): e("no song picked")
        when = datetime.fromisoformat(p["when"])
        kat = p["id"].startswith("k-")   # catalogue posts sit in the hour between two normal posts
        # From 2 Jan 2027 (about 100 posts): 3 to 4 hours between posts and reels; stories keep their own fast pace
        slow = when >= SLOW
        if slow and p["kind"] == "story":
            if len(p["slides"]) > 1 and len(p.get("times", [])) != len(p["slides"]): e("story set needs one time per picture")
            when = None
        elif slow and any(x >= SLOW and abs((when - x).total_seconds()) < 10800 for x in last.values()): e("less than 3 hours from another post")
        elif any(abs((when - x).total_seconds()) < (3600 if kat or k.startswith("k-") else 7200) for k, x in last.items()): e("too close to another post")
        if when: last[p["id"]] = when
        for f in media_files(p):
            if not f.exists(): e(f"{f.name} is not built"); continue
            v = probe(f); want = FEED if p["kind"] in ("poster", "carousel") else REEL
            if (v["w"], v["h"]) != want: e(f"{f.name} is {v['w']}x{v['h']}, not {want[0]}x{want[1]}")
            if f.suffix == ".mp4":
                if not 3 <= v["dur"] <= 90: e(f"reel is {v['dur']:.1f}s")
                if v["codec"] != "h264" or v["pix"] != "yuv420p" or not v["audio"]: e("reel is not H.264 with audio")
                if v["bytes"] > 100e6: e("reel is over 100 MB")
            elif v["bytes"] > 8e6: e(f"{f.name} is over 8 MB")
    print("\n".join(bad) or f"All {len(posts)} posts pass."); return not bad


def queue(posts):
    """Media URLs are pinned to the pushed commit, so a later edit can't change a scheduled post."""
    if not check(posts): sys.exit(1)
    git = lambda *a: run("git", "-C", ROOT, *a).decode().strip()
    # out/media is ignored so unapproved designs never reach the public repo. Once approved: git add -f, commit, push.
    posts = [p for p in posts if p["status"] == "approved"]; files = [str(f) for p in posts for f in media_files(p)]
    if not posts: sys.exit("No approved posts.")
    git("ls-files", "--error-unmatch", "--", *files)
    if git("status", "--porcelain", "--", "plan.json", *files): sys.exit("Commit and push the media first.")
    sha = git("rev-parse", "HEAD")
    if not git("branch", "-r", "--contains", sha): sys.exit("Push the commit first: the scheduler downloads media from GitHub.")
    repo = re.search(r"([\w.-]+/[\w.-]+?)(?:\.git)?$", git("remote", "get-url", "origin"))[1]
    top = Path(git("rev-parse", "--show-toplevel"))
    q = [{"id": p["id"], "kind": p["kind"], "status": p["status"], "caption": p.get("caption", ""), "song": p.get("song"),
          "due_utc": datetime.fromisoformat(p["when"]).replace(tzinfo=ZoneInfo(BRAND["timezone"])).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"),
          "media": [f"https://raw.githubusercontent.com/{repo}/{sha}/{quote(str(f.relative_to(top)))}" for f in media_files(p)]} for p in posts]
    (ROOT / "out/queue.json").write_text(json.dumps(q, indent=1, ensure_ascii=False)); print(f"out/queue.json: {len(q)} posts")


def footage(a):
    src = Path(a.file).resolve()
    if not src.is_relative_to(ROOT): sys.exit("Put the video in kemas-studio/inbox/ first.")
    rel = str(src.relative_to(ROOT)); texts = a.text or []
    if a.talking:
        d = min(probe(src)["dur"] - a.start, a.seconds)
        scenes = [{"template": "clip", "clip": rel, "at": a.start, "dur": int(d * FPS) / FPS, "speech": True, "captions": transcribe(src, a.start, d, a.lang)}]
    else:
        scenes = [{"template": "clip", "clip": rel, "at": t, "dur": a.each, **({"text": texts[i].replace("\\n", "\n")} if i < len(texts) else {})}
                  for i, t in enumerate(best_moments(src, a.cuts, a.each))]
    if a.hook: scenes.insert(0, {"template": "type", "theme": "gold", "dur": 1.5, "text": a.hook.replace("\\n", "\n")})
    scenes.append({"template": "end", "dur": 2, "text": a.end.replace("\\n", "\n")})
    post = {"id": a.id, "kind": "reel", "when": a.when, "status": "draft", "caption": a.caption, "scenes": scenes}
    MEDIA.mkdir(parents=True, exist_ok=True); build_reel(post)
    if a.add:
        plan = load_plan(); plan["posts"] = sorted([p for p in plan["posts"] if p["id"] != a.id] + [post], key=lambda p: p["when"])
        (ROOT / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    print(MEDIA / f"{a.id}.mp4")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("shirts", "check", "queue"): sub.add_parser(c)
    b = sub.add_parser("build"); b.add_argument("ids", nargs="*")
    f = sub.add_parser("footage"); f.add_argument("file"); f.add_argument("--id", required=True)
    f.add_argument("--hook", help="opening line, \\n for a new line"); f.add_argument("--text", action="append", help="text for each cut, in order")
    f.add_argument("--cuts", type=int, default=6); f.add_argument("--each", type=float, default=1.5, help="seconds per cut")
    f.add_argument("--talking", action="store_true", help="keep the voice, add spoken captions"); f.add_argument("--start", type=float, default=0)
    f.add_argument("--seconds", type=float, default=45); f.add_argument("--lang", default=None, help="ms or en; found automatically if left out")
    f.add_argument("--end", default="Follow\\nuntuk drop\\nseterusnya."); f.add_argument("--caption", default=""); f.add_argument("--when", default="2026-12-31T21:00")
    f.add_argument("--add", action="store_true", help="add it to plan.json as a draft")
    a = ap.parse_args()
    if a.cmd == "footage": footage(a)
    elif a.cmd == "shirts": print(run(sys.executable, ROOT / "cutout.py").decode())
    else:
        posts = load_plan()["posts"]
        if a.cmd == "build":
            miss = set(a.ids) - {p["id"] for p in posts}
            if miss: sys.exit(f"Not in plan.json: {', '.join(miss)}")
            build([p for p in posts if not a.ids or p["id"] in a.ids])
        elif a.cmd == "check": sys.exit(0 if check(posts) else 1)
        else: queue(posts)
