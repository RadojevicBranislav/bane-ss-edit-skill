"""Pravi Instagram karusel 1080x1350 od spec.json i theme.json (PNG preko headless Edge).

python build.py spec.json IZLAZNI_FOLDER [--theme theme.json]
Putanje slika u spec.json su relativne u odnosu na spec.json.
U tekstu: [tekst] = žuto mesto za popunjavanje, *tekst* = žuto isticanje.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("out")
ap.add_argument("--theme", default=str(Path(__file__).with_name("theme.json")))
a = ap.parse_args()

spec_path = Path(a.spec).resolve()
S = json.loads(spec_path.read_text(encoding="utf-8"))
T = json.loads(Path(a.theme).read_text(encoding="utf-8"))
OUT = Path(a.out).resolve()
(OUT / "html").mkdir(parents=True, exist_ok=True)

Y, BG, CARD, LINE, MUTED = (T[k] for k in ("accent", "bg", "card", "line", "muted"))
HANDLE = T["handle"]
TOTAL = len(S["items"]) + 3


def rgb(h):
    return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def img(p):
    f = (spec_path.parent / p).resolve()
    if not f.is_file():
        sys.exit(f"Nema slike: {f}")
    return f.as_uri()


def tx(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]", rf'<span style="color:{Y};font-weight:700">[\1]</span>', s)
    return re.sub(r"\*([^*]+)\*", rf'<span style="color:{Y}">\1</span>', s)


GROT = "font-family:'Space Grotesk',sans-serif"
ROOT = (f"width:1080px;height:1350px;box-sizing:border-box;padding:80px 88px;background:{BG};color:#fff;"
        "font-family:Inter,sans-serif;display:flex;flex-direction:column;gap:32px")


def page(body):
    return f"""<!doctype html><html lang="sr"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&family=Montserrat:wght@700;800;900&display=swap" rel="stylesheet">
<style>html,body{{margin:0;width:1080px;height:1350px;overflow:hidden}}</style></head><body>{body}</body></html>"""


def topbar(n):
    return (f'<div style="display:flex;justify-content:space-between;font-size:26px;font-weight:600;color:{MUTED}">'
            f"<span>@{HANDLE}</span><span>{n:02d}/{TOTAL}</span></div>")


def cover():
    c = S["cover"]
    cap = ("margin:0;font-weight:800;text-transform:uppercase")
    pills = ""
    if c.get("pre_post"):
        pill = "position:absolute;top:40px;font-size:30px;font-weight:900;padding:10px 22px;border-radius:999px"
        pills = (f'<span style="{pill};left:40px;background:{BG}">PRE</span>'
                 f'<span style="{pill};left:586px;background:{Y};color:{BG}">POSLE</span>')
    return page(f"""<div style="width:1080px;height:1350px;position:relative;overflow:hidden;background:{BG};color:#fff;font-family:Montserrat,sans-serif">
<img src="{img(c['image'])}" style="position:absolute;top:0;left:0;width:1080px;height:760px;object-fit:cover;object-position:{c.get('position', 'center')}">
<div style="position:absolute;left:0;right:0;top:440px;height:330px;background:linear-gradient(to bottom,rgba({rgb(BG)},0) 0%,rgba({rgb(BG)},0.85) 65%,{BG} 100%)"></div>{pills}
<div style="position:absolute;left:60px;right:60px;bottom:56px;display:flex;flex-direction:column;align-items:center;gap:22px;text-align:center">
<div style="width:100%;height:4px;background:#fff"></div>
<h1 style="margin:0;font-size:86px;line-height:1.02;font-weight:900;color:{Y};text-transform:uppercase">{tx(c['headline'])}</h1>
<p style="{cap};font-size:50px;line-height:1.14">{tx(c['quotes'])}</p>
<p style="{cap};font-size:34px;line-height:1.25">{tx(c['subline'])}</p>
<p style="{cap};font-size:31px;line-height:1.2;color:{Y}">{tx(c['promise'])}</p>
<span style="margin-top:6px;border:3px solid #fff;border-radius:999px;padding:12px 40px;font-size:32px;font-weight:700">@{HANDLE}</span>
</div></div>""")


def intro():
    s = S["intro"]
    steps = "".join(
        f'<div style="display:flex;gap:32px;align-items:flex-start"><span style="flex:none;width:88px;height:88px;border-radius:50%;'
        f'background:{Y};color:{BG};{GROT};font-size:44px;font-weight:700;display:flex;align-items:center;justify-content:center">{i}</span>'
        f'<p style="margin:0;padding-top:14px;font-size:42px;line-height:1.35;font-weight:500">{tx(t)}</p></div>'
        for i, t in enumerate(s["steps"], 1))
    return page(f"""<div style="{ROOT};gap:40px">{topbar(2)}
<h2 style="margin:0;{GROT};font-size:76px;line-height:1.05">{tx(s['title'])}</h2>
<div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:56px">{steps}</div>
<p style="margin:0;font-size:28px;color:{MUTED}">{tx(s['footnote'])}</p></div>""")


def label(text, color):
    return f'<span style="font-size:22px;font-weight:700;letter-spacing:3px;color:{color}">{text}</span>'


def item(i, it):
    n, pic = i + 2, it.get("image")
    head_when = f'<p style="margin:0;font-size:{30 if pic else 32}px;line-height:1.35;color:{MUTED}">Kad ti treba: {tx(it["when"])}</p>'
    prompt = (f'<div style="flex:none;background:{CARD};border-radius:28px;padding:{36 if pic else 40}px 40px;display:flex;flex-direction:column;gap:14px">'
              f'{label("PROMPT", Y)}<p style="margin:0;font-size:{32 if pic else 36}px;line-height:1.4;font-weight:500">{tx(it["prompt"])}</p></div>')
    num = f"{GROT};font-weight:700;color:{Y}"
    if pic:
        # Varijanta sa primerom pre/posle: slika uzima sav preostali prostor.
        credit = (f'<span style="position:absolute;bottom:12px;right:16px;font-size:16px;background:rgba(0,0,0,.6);padding:4px 10px;border-radius:8px">{tx(pic["credit"])}</span>'
                  if pic.get("credit") else "")
        body = f"""<div style="display:flex;flex-direction:column;gap:12px"><div style="display:flex;align-items:baseline;gap:24px">
<span style="{num};font-size:72px;line-height:1">{i:02d}</span><h2 style="margin:0;{GROT};font-size:60px;line-height:1.05">{tx(it['title'])}</h2></div>{head_when}</div>
<div style="flex:1;min-height:0;border-radius:28px;overflow:hidden;background:{CARD};position:relative">
<img src="{img(pic['file'])}" style="width:100%;height:100%;object-fit:contain;display:block">
<span style="position:absolute;top:20px;left:20px;background:{Y};color:{BG};font-size:22px;font-weight:700;padding:8px 16px;border-radius:999px">{tx(pic.get('label', 'Levo pre, desno posle'))}</span>{credit}</div>{prompt}"""
    else:
        # Varijanta sa tekstom: blok je centriran, bez praznih kutija.
        ex = (f'<div style="border:2px solid {LINE};border-radius:28px;padding:32px 40px;display:flex;flex-direction:column;gap:14px">'
              f'{label("ŠTA DOBIJEŠ, NA PRIMER", MUTED)}<p style="margin:0;font-size:36px;line-height:1.4;font-weight:500">{tx(it["example"])}</p></div>')
        body = f"""<div style="flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:36px">
<div style="display:flex;flex-direction:column;gap:16px"><span style="{num};font-size:130px;line-height:.9">{i:02d}</span>
<h2 style="margin:0;{GROT};font-size:76px;line-height:1.05">{tx(it['title'])}</h2>{head_when}</div>{prompt}{ex}</div>"""
    return page(f'<div style="{ROOT}">{topbar(n)}{body}</div>')


def cta():
    s = S["cta"]
    return page(f"""<div style="{ROOT}">{topbar(TOTAL)}
<div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:48px">
<h2 style="margin:0;{GROT};font-size:96px;line-height:1.02">{tx(s['headline'])}</h2>
<p style="margin:0;font-size:42px;line-height:1.4;font-weight:500">{tx(s['text'])}</p>
<div style="background:{CARD};border-radius:28px;padding:48px;display:flex;flex-direction:column;gap:20px">
<p style="margin:0;font-size:40px;line-height:1.35;font-weight:600">{tx(s['question'])}</p>
<p style="margin:0;font-size:34px;line-height:1.4;color:{MUTED}">{tx(s['invite']).replace('">', ';font-weight:700">')}</p></div></div>
<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:32px;font-weight:700">@{HANDLE}</span>
<span style="background:{Y};color:{BG};font-size:30px;font-weight:700;padding:18px 32px;border-radius:999px">Zaprati za još</span></div></div>""")


slides = [cover(), intro()] + [item(i, it) for i, it in enumerate(S["items"], 1)] + [cta()]
edge = next((e for e in EDGE if os.path.exists(e)), None) or shutil.which("msedge")
if not edge:
    sys.exit("Microsoft Edge nije pronađen.")

failed = []
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    for n, h in enumerate(slides, 1):
        src = OUT / "html" / f"slajd_{n:02d}.html"
        png = OUT / f"slajd_{n:02d}.png"
        src.write_text(h, encoding="utf-8")
        png.unlink(missing_ok=True)
        # Poseban profil po slajdu: sa zajedničkim profilom Edge ume da zaglavi.
        try:
            subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                            "--window-size=1080,1350", "--virtual-time-budget=10000",
                            f"--user-data-dir={tmp}/p{n}", f"--screenshot={png}", src.as_uri()],
                           timeout=60, capture_output=True)
        except subprocess.TimeoutExpired:
            pass
        if not png.exists():
            failed.append(n)
if failed:
    sys.exit(f"Nisu izrenderovani slajdovi: {failed}")
print(f"OK: {len(slides)} slajdova u {OUT}")
