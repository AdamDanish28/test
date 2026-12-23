# KEMAS studio

Turns KEMAS's own shirt mockups and phone videos into finished Instagram posts for @kemas.apparel, on a schedule.

    Google Drive -> shirts/ -> cutout.py -> plan.json -> studio.py build -> review.py (owner approves) -> studio.py queue -> Buffer -> Instagram

Needs `ffmpeg`, Node with Playwright and Chromium, and `pip install -r requirements.txt`.

## Making posts
| Step | Command |
|---|---|
| Cut the shirts and logo out of the mockups in `shirts/` | `python3 studio.py shirts` |
| Turn raw video into a reel | `python3 studio.py footage inbox/clip.mp4 --id packing --hook "Dari kain\nke jersey" --add` (add `--talking --lang ms` for someone speaking) |
| Build all posts, or some | `python3 studio.py build [post-id ...]` |
| Test size, length, caption, hashtags, song and private words | `python3 studio.py check` |
| Build the approval page | `python3 review.py some-folder` |

`shirts/`, `out/` and `plan.json` are not in git (the current plan is saved in the private approval page). Download the mockups from the Drive folder "KEMAS Content Materials" first.

## Approving and posting
1. Posts start as `draft` in `plan.json`. Claude updates the private approval page.
2. The owner taps Approve or asks for a change on their phone.
3. Claude sets approved posts to `approved`, adds their media with `git add -f out/media/<files>`, commits and pushes.
4. `python3 studio.py queue` writes `out/queue.json` with the caption, time, song and public file links.
5. Claude schedules them through Buffer with the song attached, checks them, and sets them to `scheduled`.

Reels are silent files. The song in `plan.json` comes from Buffer's Instagram audio search.

## Layouts
Stills: `feature`, `lineup`, `versus`, `statement`. Reel scenes: `swap`, `shot`, `type`, `clip`, `overlay`, `end`. Headlines shrink to fit.
