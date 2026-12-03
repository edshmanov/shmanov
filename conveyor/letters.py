#!/usr/bin/env python3
"""Print-ready letters for mailing by hand: one Letter page per lead (postcard picture with QR + short letter),
plus a last page with envelope addresses. usage: python3 conveyor/letters.py out.pdf slug1 slug2 ..."""
import base64, html, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ED_EMAIL = "edshmanov@gmail.com"
fonts = open(os.path.join(HERE, "assets", "fonts.html")).read()

def page(l):
    s = l["slug"]; brand = html.escape(l.get("brand") or l["name"])
    img = base64.b64encode(open(os.path.join(HERE, "out", s, "front.png"), "rb").read()).decode()
    who = html.escape(l.get("owner") or "there")
    r, n = l.get("rating"), l.get("reviews")
    proof = (f"{brand} has a {r:.1f} rating from {n} Google reviews, but no website of its own." if r and n and n >= 20
             else f"{brand} has great Google reviews, but no website of its own.")
    return f"""<section class="pg">
<img class="pc" src="data:image/png;base64,{img}">
<div class="letter">
<p class="hi">Hi {who},</p>
<p>I'm Ed. I build websites for local businesses. {proof} So I made one for you.</p>
<p>Point your phone camera at the code above, or open <b>shmanov.com/demo/{html.escape(s)}</b>. It already has your services, your reviews and a form where customers can ask for a quote and send photos.</p>
<p>If you like it, it goes live on your own .com: <b>$800 once, then $29 a month</b> for hosting and any changes you need. If it's not for you, no problem at all.</p>
<div class="sig"><b>Ed Shmanov</b>{ED_EMAIL}</div>
</div></section>"""

def envelopes(leads):
    rows = []
    for l in leads:
        lines = ([l["owner"]] if l.get("owner") else []) + [l["name"]] + [x.strip() for x in l["address"].split(",", 1)]
        rows.append("<div class='env'>" + "<br>".join(html.escape(x) for x in lines) + "</div>")
    return f"<section class='pg addr'><h2>Адреса для конвертов</h2><p class='tip'>Сложи каждое письмо втрое, как обычное. На конверт марка Forever ($0.82).</p><div class='envs'>{''.join(rows)}</div></section>"

def build(out, slugs):
    leads = [json.load(open(os.path.join(HERE, "leads", s + ".json"))) for s in slugs]
    doc = f"""<!doctype html><html><head><meta charset="utf-8">{fonts}<style>
@page{{size:Letter;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:"Figtree",Helvetica,Arial,sans-serif;color:#1D2419}}
.pg{{width:8.5in;height:11in;padding:.55in .6in;page-break-after:always;display:flex;flex-direction:column}}
.pc{{width:7.3in;border-radius:.08in;box-shadow:0 0 0 1px #D8DACF}}
.letter{{margin-top:.45in;font-size:13pt;line-height:1.5;max-width:6.6in}}
.letter p+p{{margin-top:.14in}}
.hi{{font-family:"Zilla Slab",Georgia,serif;font-weight:700;font-size:20pt}}
.sig{{margin-top:.3in;font-size:11.5pt;color:#5D6459}}
.sig b{{display:block;font-family:"Zilla Slab",Georgia,serif;font-size:17pt;color:#1D2419}}
.addr h2{{font-family:"Zilla Slab",Georgia,serif;font-size:22pt}}
.tip{{margin:.08in 0 .25in;color:#5D6459;font-size:11pt}}
.envs{{display:grid;grid-template-columns:1fr 1fr;gap:.22in}}
.env{{border:1px dashed #C9C2A8;border-radius:.08in;padding:.16in .2in;font-size:12.5pt;line-height:1.4}}
</style></head><body>{''.join(page(l) for l in leads)}{envelopes(leads)}</body></html>"""
    tmp = os.path.join(HERE, "out", "_letters.html"); open(tmp, "w").write(doc)
    js = os.path.join(HERE, "out", "_pdf.js")
    open(js, "w").write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);await p.waitForTimeout(500);await p.pdf({path:process.argv[3],format:'Letter',printBackground:true,preferCSSPageSize:true});await b.close();})();")
    subprocess.run(["node", js, tmp, out], check=True)

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2:])
