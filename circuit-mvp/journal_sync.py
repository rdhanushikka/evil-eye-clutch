"""Pull new entries off the brooch over Wi-Fi, turn the audio into text, and add them to the journal.

Before running: join the laptop to the Wi-Fi network "Brooch-Servo" (password brooch123).
Use (from the project folder):
    .venv/bin/python circuit-mvp/journal_sync.py
    .venv/bin/python circuit-mvp/journal_sync.py --render    rebuild the journal page from the saved entries (no brooch needed)
    .venv/bin/python circuit-mvp/journal_sync.py --clear     empty the brooch's card WITHOUT transcribing (cannot be undone)

For every recording on the brooch it:
  1. downloads the audio and its photo,
  2. transcribes the audio on this laptop (faster-whisper, base.en; nothing is sent anywhere),
  3. adds the text and the photo to journal/journal.md and journal/index.html,
  4. deletes the audio and photo from the brooch, and deletes the audio from the laptop.
The audio is only deleted after its text is safely in the journal.
The brooch has no clock, so each entry gets the date and time of the sync, not of the recording.
"""
import datetime, html, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
from pathlib import Path

BASE = os.environ.get('BROOCH_URL', 'http://192.168.4.1')
OUT = Path(os.environ.get('JOURNAL_DIR', Path(__file__).resolve().parent.parent / 'journal'))
os.environ.setdefault('HF_HUB_OFFLINE', '1')        # the laptop has no internet while it is on the brooch's Wi-Fi
PHOTO_TURN = 180                                    # the camera sits upside down in the eye: turn every new photo by this many degrees (0 = leave as is)

def upright(jpg):
    """The photo turned by PHOTO_TURN degrees. If that fails for any reason, the photo as it came."""
    if not PHOTO_TURN: return jpg
    try:
        import io
        from PIL import Image
        out = io.BytesIO()
        Image.open(io.BytesIO(jpg)).rotate(PHOTO_TURN, expand=True).save(out, 'JPEG', quality=92)
        return out.getvalue()
    except Exception:
        return jpg

def get(path, timeout=60):
    """Fetch from the brooch. It answers 409 while it is recording: wait for it to finish instead of giving up."""
    told = False
    for _ in range(130):                                   # a recording is 5 minutes at most
        try:
            with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 409: raise
            if not told: print('  The brooch is recording right now. Waiting for it to finish (press its button to stop it)...'); told = True
            time.sleep(3)
    raise OSError('the brooch stayed busy')

AUTO = '--auto' in sys.argv        # run by the background helper every minute: stay silent unless there is something to do

def notify(text):
    if AUTO: subprocess.run(['osascript', '-e', f'display notification "{text}" with title "Brooch journal"'], capture_output=True)

def main():
    if '--render' in sys.argv:                             # rebuild the page from the saved entries; the brooch is not needed
        f = OUT / 'entries.json'
        write_pages(json.loads(f.read_text()) if f.exists() else [])
        print(f'Journal: {OUT / "index.html"}'); return
    try:
        # Other networks can also have something at 192.168.4.1. Only talk to it if it answers like the brooch does.
        if not re.match(r'^\d+,\d+,\d+,[01],[01],', get('/state', 3).decode(errors='replace')): raise OSError('not the brooch')
        names = [n for n in get('/list', 8).decode().split('\n') if re.fullmatch(r'entry_\d{4}\.wav', n.strip())]
    except (urllib.error.URLError, OSError, ValueError):
        if AUTO: return
        sys.exit('Cannot reach the brooch. Is this laptop on the "Brooch-Servo" Wi-Fi, and is the brooch switched on?')
    if not names:
        if not AUTO: print('No new recordings on the brooch.')
        return
    if '--clear' in sys.argv:                              # throw the recordings away without transcribing them
        gone = 0
        for name in sorted(names):
            for n in (name, name[:-4] + '.jpg'):
                try: gone += get('/del?f=' + urllib.parse.quote(n), 10) == b'deleted'
                except (urllib.error.URLError, OSError): print(f'  could not delete {n}')
        left = [n for n in get('/list', 8).decode().split('\n') if n.strip()]
        print(f'Deleted {gone} file(s) from the brooch. Recordings still on it: {len(left)}.'); return
    print(f'{len(names)} recording(s) on the brooch. Loading the speech model...')
    from faster_whisper import WhisperModel
    try:
        model = WhisperModel('base.en', device='cpu', compute_type='int8')
    except Exception:
        sys.exit('The speech model is not on this laptop yet. Connect to the internet once and run:\n'
                 '  HF_HUB_OFFLINE=0 .venv/bin/python -c "from faster_whisper import WhisperModel; WhisperModel(\'base.en\')"')
    (OUT / 'photos').mkdir(parents=True, exist_ok=True)
    # Two syncs at once take each other's files and overwrite each other's journal: allow only one.
    import fcntl
    lock = open(OUT / '.sync.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(0 if AUTO else 'A journal sync is already running in another window. Let that one finish.')
    data_file = OUT / 'entries.json'
    entries = json.loads(data_file.read_text()) if data_file.exists() else []

    added = 0
    for i, name in enumerate(sorted(names)):
        q = urllib.parse.quote(name)
        try:
            wav = get('/wav?f=' + q, 300)
        except (urllib.error.URLError, OSError) as e:
            print(f'  {name}: could not download ({e}); left on the brooch'); continue
        # The brooch writes 16 kHz, 16-bit mono after a 44-byte header. The audio stays in memory: no file on the laptop.
        audio = np.frombuffer(wav[44:len(wav) - (len(wav) - 44) % 2], dtype='<i2').astype(np.float32) / 32768
        segments, _ = model.transcribe(audio)
        text = ' '.join(s.text.strip() for s in segments).strip()
        now = datetime.datetime.now() + datetime.timedelta(seconds=i)
        stamp = now.strftime('%Y-%m-%d_%H%M%S')
        photo = ''
        jpg_name = name[:-4] + '.jpg'
        try:
            jpg = get('/jpg?f=' + urllib.parse.quote(jpg_name), 120)
            if jpg[:2] == b'\xff\xd8':
                photo = f'photos/{stamp}.jpg'
                (OUT / photo).write_bytes(upright(jpg))
        except (urllib.error.URLError, OSError):
            pass                                             # an entry without a photo is fine
        secs = max(0, len(wav) - 44) / 32000
        entries.append(dict(when=now.strftime('%Y-%m-%d %H:%M'), text=text or '(no speech heard)', photo=photo, seconds=round(secs, 1)))
        data_file.write_text(json.dumps(entries, indent=1))
        write_pages(entries)
        added += 1
        for n in (name, jpg_name):                           # only now is it removed from the brooch
            try: get('/del?f=' + urllib.parse.quote(n), 10)
            except (urllib.error.URLError, OSError): print(f'  could not delete {n} from the brooch')
        print(f'  {entries[-1]["when"]}  ({secs:.0f} s{", photo" if photo else ""}): {entries[-1]["text"][:90]}')
    print(f'Journal: {OUT / "index.html"}')
    if added: notify(f'{added} new entr{"y" if added == 1 else "ies"} added to the journal')

# ---------- the journal page ----------
# Design rules borrowed from tasteskill (github.com/leonxlnx/taste-skill): photographs lead, no captions under
# pictures, flat grounds, one type scale and one radius, equal left and right edges, a single entrance on load,
# quiet hover feedback, nothing fading in on scroll, no violet, reduced motion respected. Fonts are system fonts
# because the page is often opened while the laptop has no internet.
# Layout: a slim masthead, then each entry as a time rail beside one column that the photograph and the transcript
# share on the left edge (the photograph is capped at --photo wide on a wide screen). On a phone the entry stacks: photograph, time, transcript.
CSS = """
:root{--bg:#f6f3ec;--ink:#14171f;--muted:#5d6470;--blue:#1238a8;--sky:#8fc3ea;--white:#fff;--line:#dcd7ca;--r:6px;
--rail:132px;--gap:32px;--col:680px;--photo:420px;--pad:32px;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:19px;line-height:1.6}
::selection{background:var(--sky);color:var(--ink)}
.wrap{max-width:calc(var(--rail) + var(--gap) + var(--col) + 2*var(--pad));margin:0 auto;padding-left:var(--pad);padding-right:var(--pad)}
.top{display:flex;flex-wrap:wrap;align-items:center;column-gap:12px;padding-top:28px}
.top::after{content:"";flex:0 0 100%;height:2px;background:var(--ink);margin-top:20px}
.eye{flex:none;width:28px;height:28px;border-radius:50%;
background:radial-gradient(circle,#0b0d12 0 17%,var(--sky) 18% 36%,var(--white) 37% 60%,var(--blue) 61%)}
h1{font-size:20px;line-height:28px;letter-spacing:-.01em;margin:0;font-weight:600}
.fact{font-size:15px;line-height:28px;color:var(--muted);margin:0 0 0 auto}
.day{padding-top:48px}
h2{font-size:14px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--blue);margin:0 0 12px}
.entry{display:grid;grid-template-columns:var(--rail) minmax(0,1fr);grid-template-rows:auto 1fr;
grid-template-areas:"time photo" "time text";column-gap:var(--gap);padding:32px 0;border-top:1px solid var(--line)}
h3{grid-area:time;align-self:start;position:sticky;top:24px;font-size:28px;font-weight:600;line-height:1.1;letter-spacing:-.01em;margin:0;font-variant-numeric:tabular-nums}
.len{display:block;font-size:14px;font-weight:400;letter-spacing:0;color:var(--muted);margin-top:8px}
.frame{grid-area:photo;justify-self:start;width:100%;max-width:var(--photo);display:block;overflow:hidden;border-radius:var(--r);margin-bottom:24px;background:var(--white);aspect-ratio:4/3}
.frame img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .5s cubic-bezier(.2,.7,.2,1)}
.frame:hover img,.frame:focus-visible img{transform:scale(1.03)}
.frame:focus-visible{outline:3px solid var(--blue);outline-offset:4px}
.entry p{grid-area:text;margin:0;white-space:pre-wrap;overflow-wrap:anywhere}
.quiet{color:var(--muted);font-style:italic}
.none{padding-top:56px;padding-bottom:56px;color:var(--muted)}
footer{margin-top:72px;padding-bottom:64px;font-size:14px;color:var(--muted)}footer p{margin:0;padding-top:24px;border-top:2px solid var(--ink)}
@media (max-width:700px){:root{--pad:20px;--photo:none}body{font-size:17px}.top{padding-top:20px}.top::after{margin-top:16px}
.fact{flex:0 0 100%;margin:4px 0 0;line-height:1.4}.day{padding-top:36px}
.entry{grid-template-columns:minmax(0,1fr);grid-template-rows:auto;grid-template-areas:"photo" "time" "text";padding:24px 0}
h3{position:static;font-size:17px;line-height:1.4;margin-bottom:6px}.len{display:inline;margin:0 0 0 10px}.frame{margin-bottom:16px}
footer{margin-top:48px;padding-bottom:40px}}
@media (prefers-reduced-motion:no-preference){.top,main>.day:first-child{animation:in .6s cubic-bezier(.2,.7,.2,1) both}
main>.day:first-child{animation-delay:.08s}@keyframes in{from{opacity:0;transform:translateY(10px)}}}
@media (prefers-reduced-motion:reduce){.frame img{transition:none}}
"""

def nice_len(sec):
    sec = int(round(sec))
    return f'{sec} s' if sec < 60 else f'{sec // 60} min {sec % 60:02d} s'

def write_pages(entries):
    md = ['# Journal\n']
    days = {}                                               # newest day first, newest entry first within a day
    for e in reversed(entries):
        md.append(f'## {e["when"]}\n\n' + (f'![photo]({e["photo"]})\n\n' if e['photo'] else '') + e['text'] + '\n')
        t = datetime.datetime.strptime(e['when'], '%Y-%m-%d %H:%M')
        days.setdefault(t.date(), []).append((t, e))
    (OUT / 'journal.md').write_text('\n'.join(md))
    long = lambda d: f'{d.strftime("%A")} {d.day} {d.strftime("%B %Y")}'
    parts = []
    for day, items in days.items():
        rows = []
        for t, e in items:
            pic = ''
            if e['photo']:
                src = html.escape(e['photo'])
                pic = (f'<a class="frame" href="{src}"><img src="{src}" loading="lazy" '
                       f'alt="Photograph taken with the entry of {t.strftime("%H:%M")} on {long(day)}"></a>')
            quiet = ' class="quiet"' if e['text'].startswith('(') else ''
            rows.append(f'<article class="entry"><h3><time datetime="{t.isoformat(timespec="minutes")}">{t.strftime("%H:%M")}</time>'
                        f'<span class="len">{nice_len(e.get("seconds", 0))}</span></h3>'
                        f'{pic}<p{quiet}>{html.escape(e["text"])}</p></article>')
        parts.append(f'<section class="day wrap"><h2>{long(day)}</h2>\n' + '\n'.join(rows) + '\n</section>')
    n = len(entries)
    if n:
        first, last = min(days), max(days)
        span = long(last) if first == last else f'{first.day} {first.strftime("%B %Y")} to {last.day} {last.strftime("%B %Y")}'
        fact = f'{n} entr{"y" if n == 1 else "ies"}, {span}'
    else:
        fact = 'No entries yet'
        parts.append('<p class="wrap none">Press the button on the clutch, say something, press again. The entry shows up here after the next sync.</p>')
    (OUT / 'index.html').write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Journal</title><meta name="description" content="Spoken journal entries and the photographs taken with them.">
<meta name="theme-color" content="#f6f3ec"><style>{CSS}</style></head>
<body><header class="wrap top"><span class="eye" aria-hidden="true"></span><h1>Journal</h1><p class="fact">{fact}</p></header>
<main>
""" + '\n'.join(parts) + """
</main>
<footer class="wrap"><p>Spoken into the evil-eye clutch. Transcribed on this laptop.</p></footer>
</body></html>
""")

if __name__ == '__main__':
    main()
