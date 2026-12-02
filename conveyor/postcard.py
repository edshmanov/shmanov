#!/usr/bin/env python3
"""Make the postcard for a lead: phone screenshot of the concept, front and back HTML (Lob 4x6 size), preview PNGs.

usage: python3 conveyor/postcard.py conveyor/leads/<slug>.json
writes demo/<slug>/card.png (screenshot, also used as og.png) and conveyor/out/<slug>/{front,back}.html + preview PNGs
"""
import html
import json
import os
import subprocess
import sys

import segno

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://shmanov.com"
ED_EMAIL = "edshmanov@gmail.com"

SHOT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [file, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  await p.goto('file://' + file);
  await p.addStyleTag({ content: '.concept,.bar{display:none!important}' });
  await p.waitForTimeout(400);
  await p.screenshot({ path: out });
  await b.close();
})();
"""

RENDER_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const [file, out] of JSON.parse(process.argv[2])) {
    const p = await b.newPage({ viewport: { width: 600, height: 408 }, deviceScaleFactor: 2 });
    await p.goto('file://' + file);
    await p.waitForTimeout(300);
    await p.screenshot({ path: out });
    await p.close();
  }
  await b.close();
})();
"""

FONTS = None


def fonts():
    global FONTS
    if FONTS is None:
        FONTS = open(os.path.join(HERE, "assets", "fonts.html")).read()
    return FONTS


def qr_svg(url, dark="#1D2419"):
    q = segno.make(url, error="m")
    return q.svg_inline(dark=dark, light=None, border=0, omitsize=True)


BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:6.25in;height:4.25in}
body{font-family:"Figtree",Helvetica,Arial,sans-serif;color:#1D2419;-webkit-font-smoothing:antialiased;overflow:hidden}
.card{position:relative;width:6.25in;height:4.25in;overflow:hidden}
h1,.disp{font-family:"Zilla Slab",Georgia,serif;font-weight:700;letter-spacing:-.01em;line-height:1}
"""


def front_html(lead, shot_src, url):
    brand = html.escape(lead.get("brand") or lead["name"])
    n = lead.get("reviews")
    proof = f"Your {n} Google reviews, your services and a quote form, on one page." if n and n >= 20 else "Your reviews, your services and a quote form, on one page."
    return f"""<!doctype html><html><head><meta charset="utf-8">{fonts()}<style>{BASE_CSS}
.card{{background:#F3F2EC;display:grid;grid-template-columns:3.35in 2.9in}}
.left{{padding:.42in .1in .35in .42in;display:flex;flex-direction:column}}
.eyebrow{{font-size:10pt;font-weight:700;color:#2E6B34;letter-spacing:.04em;text-transform:uppercase}}
h1{{font-size:30pt;margin-top:.1in}}
.sub{{font-size:10.5pt;line-height:1.35;color:#4A5246;margin-top:.12in;max-width:2.75in}}
.scan{{margin-top:auto;display:flex;align-items:center;gap:.16in}}
.qr{{width:1.05in;height:1.05in;background:#fff;padding:.07in;border-radius:.08in;box-shadow:0 0 0 1px #D8DACF}}
.qr svg{{width:100%;height:100%;display:block}}
.scan b{{display:block;font-size:12pt}}
.scan span{{font-size:9pt;color:#5D6459;line-height:1.3;display:block;margin-top:2px}}
.right{{position:relative;background:#2E6B34}}
.right::before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.06) 0 .25in,rgba(0,0,0,.05) .25in .5in)}}
.phone{{position:absolute;left:.42in;top:.3in;width:2.1in;height:4.3in;border-radius:.3in;background:#111;padding:.07in;box-shadow:0 .1in .3in rgba(0,0,0,.35)}}
.phone img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:.24in;display:block}}
</style></head><body><div class="card">
<div class="left">
  <div class="eyebrow">For {brand}</div>
  <h1>I built you<br>a website.</h1>
  <p class="sub">{html.escape(proof)} It's already done.</p>
  <div class="scan"><div class="qr">{qr_svg(url)}</div><div><b>Scan to see it</b><span>Opens on your phone.<br>Nothing to sign up for.</span></div></div>
</div>
<div class="right"><div class="phone"><img src="{shot_src}" alt=""></div></div>
</div></body></html>"""


def back_html(lead, url, short_url):
    brand = html.escape(lead.get("brand") or lead["name"])
    who = html.escape(lead.get("owner") or "there")
    rating, n = lead.get("rating"), lead.get("reviews")
    if rating and n and n >= 20:
        proof = f"{brand} has a {rating:.1f} rating from {n} Google reviews, but no website of its own."
    elif rating and rating >= 4.5:
        proof = f"{brand} has great Google reviews, but no website of its own."
    else:
        proof = f"{brand} doesn't have a website of its own yet."
    return f"""<!doctype html><html><head><meta charset="utf-8">{fonts()}<style>{BASE_CSS}
.card{{background:#fff}}
.msg{{position:absolute;left:.35in;top:.34in;width:2.12in;font-size:9.1pt;line-height:1.36;color:#2A3027}}
.msg p+p{{margin-top:.07in}}
.msg .hi{{font-family:"Zilla Slab",Georgia,serif;font-weight:700;font-size:14pt;color:#1D2419}}
.msg .price{{font-weight:700;color:#1D2419}}
.sig{{margin-top:.1in}}
.sig b{{font-family:"Zilla Slab",Georgia,serif;font-size:12.5pt;display:block}}
.sig span{{font-size:8.4pt;color:#5D6459}}
.mini{{position:absolute;right:.4in;top:.36in;display:flex;align-items:center;gap:.12in;font-size:8pt;color:#5D6459;text-align:right}}
.mini .qr{{width:.95in;height:.95in}}
.mini svg{{width:100%;height:100%;display:block}}
.mini b{{display:block;color:#1D2419;font-size:9pt}}
.rule{{position:absolute;left:2.6in;top:.36in;bottom:.36in;border-left:1px solid #D8DACF}}
/* Lob ink-free zone for 4x6: 3.2835 x 2.375 in, 0.275 in from the right and 0.25 in from the bottom (with bleed) */
.zone{{position:absolute;right:.275in;bottom:.25in;width:3.2835in;height:2.375in;border:1px dashed #E2B4A8;border-radius:4px;display:grid;place-items:center;color:#C98E80;font-size:8pt;text-align:center}}
.zone.live{{display:none}}
</style></head><body><div class="card">
<div class="msg">
  <p class="hi">Hi {who},</p>
  <p>{proof} So I made one for you. Scan the code on the front to see it.</p>
  <p>If you like it, it goes live on your own .com: <span class="price">$800 once, then $29 a month.</span> If it's not for you, no problem at all.</p>
  <div class="sig"><b>Ed Shmanov</b><span>{ED_EMAIL}</span></div>
</div>
<div class="mini"><div><b>See your site</b>{html.escape(short_url)}</div><div class="qr">{qr_svg(url)}</div></div>
<div class="rule"></div>
<div class="zone">Address and postage<br>(printed by Lob)</div>
</div></body></html>"""


def build(lead_path):
    lead = json.load(open(lead_path))
    slug = lead["slug"]
    demo = os.path.join(ROOT, "demo", slug)
    site_file = os.path.join(demo, "index.html")
    shot = os.path.join(demo, "card.png")
    tmp_js = os.path.join(HERE, "out", "_shot.js")
    os.makedirs(os.path.join(HERE, "out", slug), exist_ok=True)
    open(tmp_js, "w").write(SHOT_JS)
    subprocess.run(["node", tmp_js, site_file, shot], check=True)
    # same picture for link previews
    from PIL import Image
    im = Image.open(shot).convert("RGB")
    w, h = im.size
    og = im.crop((0, 0, w, int(w / 1.91))).resize((1200, 628))
    og.save(os.path.join(demo, "og.png"), optimize=True)
    im.save(shot, optimize=True)

    url = f"{SITE}/demo/{slug}/?pc=1"
    short_url = f"shmanov.com/demo/{slug}"
    out = os.path.join(HERE, "out", slug)
    front_local = front_html(lead, "file://" + shot, url)
    open(os.path.join(out, "front-preview.html"), "w").write(front_local)
    open(os.path.join(out, "front.html"), "w").write(front_html(lead, f"{SITE}/demo/{slug}/card.png", url))
    open(os.path.join(out, "back.html"), "w").write(back_html(lead, url, short_url).replace('class="zone"', 'class="zone live"'))
    open(os.path.join(out, "back-preview.html"), "w").write(back_html(lead, url, short_url))
    rjs = os.path.join(HERE, "out", "_render.js")
    open(rjs, "w").write(RENDER_JS)
    pairs = [[os.path.join(out, "front-preview.html"), os.path.join(out, "front.png")],
             [os.path.join(out, "back-preview.html"), os.path.join(out, "back.png")]]
    subprocess.run(["node", rjs, json.dumps(pairs)], check=True)
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(build(p))
