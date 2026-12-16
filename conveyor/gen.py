#!/usr/bin/env python3
"""Build a concept site from a lead file.

usage: python3 conveyor/gen.py conveyor/leads/<slug>.json [more.json ...]
writes demo/<slug>/index.html
"""
import hashlib
import json
import os
import re
import sys
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, select_autoescape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ED_EMAIL = "edshmanov@gmail.com"
PRICE_SETUP = "$800"
PRICE_MONTH = "$29"

SOUTH = {"FL", "TX", "AZ", "LA", "GA", "AL", "MS", "SC", "CA", "NV", "HI"}

PALETTES = [
    dict(bg="#F3F2EC", ink="#1D2419", muted="#5D6459", line="#D8DACF", leaf="#2E6B34", leaf_dark="#23552A", accent="#C8932E"),
    dict(bg="#F4F1E8", ink="#22261B", muted="#62624F", line="#DCD7C6", leaf="#4A6B1F", leaf_dark="#3A5518", accent="#B5562F"),
    dict(bg="#EEF3EF", ink="#16231E", muted="#56655E", line="#D1DCD5", leaf="#1F6B52", leaf_dark="#175541", accent="#D08A2C"),
]

ICONS = {
    "mow": '<path d="M3 17h13l2-6H6z"/><circle cx="7" cy="18" r="2"/><circle cx="15" cy="18" r="2"/><path d="M18 11l3-7"/>',
    "cleanup": '<path d="M12 3v12M6 15h12M6 15v4M9 15v4M12 15v4M15 15v4M18 15v4"/>',
    "sod": '<rect x="3" y="6" width="18" height="12" rx="1"/><path d="M3 12h18M9 6v6M15 12v6"/>',
    "trim": '<circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M7.5 16 16 4M16.5 16 8 4"/>',
    "palm": '<path d="M12 21c0-5 .5-9 1-12"/><path d="M13 9C11 5 7 4 4 6c3 0 6 1 9 3zM13 9c2-4 6-5 8-3-3 0-6 1-8 3zM13 9c-3-1-6 1-7 5 2-3 5-4 7-5zM13 9c3-1 6 1 6 5-2-3-4-4-6-5z"/>',
    "tree": '<path d="M12 21v-6"/><path d="M12 3a6 6 0 0 0-5 9.5A4 4 0 0 0 9 18h6a4 4 0 0 0 2-5.5A6 6 0 0 0 12 3z"/>',
    "mulch": '<path d="M3 8h13l-2 6H6z"/><circle cx="9" cy="18" r="2.5"/><path d="M16 8l4-3M6 14l1 2"/>',
    "design": '<circle cx="12" cy="8" r="3"/><path d="M12 11v10M12 16c-3 0-5-2-5-4 3 0 5 1 5 4zM12 18c3 0 5-2 5-4-3 0-5 1-5 4z"/>',
    "fert": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/><path d="M9 14a3 3 0 0 0 3 3"/>',
    "irrigation": '<path d="M12 21v-7M8 21h8M12 14c-4 0-7-3-8-7M12 14c4 0 7-3 8-7M12 14V5"/>',
    "snow": '<path d="M12 2v20M4.9 6l14.2 12M19.1 6 4.9 18M9 4l3 2 3-2M9 20l3-2 3 2"/>',
    "pressure": '<path d="M3 10h8l2 2h4M5 10V7h4v3M19 9l2-1M19 12h2.5M19 15l2 1"/>',
    "leaf": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14zM5 19l7-7"/>',
}

DEFAULT_SERVICES = {
    "mow": ("Mowing", "Lawn mowing", "Mowing, edging and trimming on a regular schedule, so the lawn always looks cared for."),
    "cleanup": ("Yard cleanup", "Yard cleanups", "Leaves, weeds and brush cleared out and hauled away."),
    "sod": ("New sod", "Sod installation", "Fresh sod laid right, for a full lawn without waiting a season."),
    "trim": ("Hedge trimming", "Hedge and bush trimming", "Shrubs and hedges cut back and shaped."),
    "trees": ("Tree trimming", "Tree trimming", "Branches cut back and cleaned up, and everything carried away."),
    "mulch": ("Mulch", "Mulch and beds", "Fresh mulch, clean edges and weeded beds."),
    "design": ("New beds", "Landscaping", "New beds, plants and a plan for the whole yard."),
    "fert": ("Fertilizing", "Fertilizing and weed control", "Feeding and weed control that keep the lawn thick and green."),
    "irrigation": ("Sprinklers", "Irrigation", "Sprinkler repairs and setup, so every part of the lawn gets water."),
    "snow": ("Snow removal", "Snow removal", "Driveways and walks cleared after a storm."),
    "pressure": ("Pressure washing", "Pressure washing", "Driveways, walks and patios washed clean."),
}

# Free-license Unsplash photos (unsplash.com/license), hotlinked. Concepts say "sample photos".
PH = {
    "mow": "1780419748459-075ce111534a", "cleanup": "1760954100850-63e8a6d72453", "sod": "1734079692079-aae7e24a7035",
    "trim": "1784641337536-329644723325", "trees": "1764421175587-f1fe472c411d", "mulch": "1740822399239-6f0eb5cabc76",
    "design": "1740823434562-e81d21a4f5c2", "fert": "1642541744624-7a2a89545a32", "irrigation": "1770664945615-52203ab54c88",
    "pressure": "1581883579507-019c44b711cb", "edge": "1689728318937-17d24bc0a65c", "leaf": "1764969370921-7c8df49171cd",
}
HERO = {"b": ["1764969370921-7c8df49171cd", "1734303023491-db8037a21f09", "1642541744624-7a2a89545a32"],
        "c": ["1773427663260-8418a314f0ee", "1773427617774-d9ce7493b3d8", "1792716543476-0758eee6f6b8"],
        "d": ["1458245201577-fc8a130b8829", "1689728318937-17d24bc0a65c", "1740823434562-e81d21a4f5c2"],
        "e": ["1780419748459-075ce111534a", "1779636489740-6077a4198be6", "1760954100850-63e8a6d72453"]}
CREW = ["1779636489740-6077a4198be6", "1734303023491-db8037a21f09", "1780419748459-075ce111534a"]
PAL_B = [dict(deep="#1D4D2B", turf="#2F7A3D", sun="#F4C430", mist="#EEF4EA"),
         dict(deep="#1B3B4F", turf="#2C6A86", sun="#F59E2A", mist="#EAF2F6"),
         dict(deep="#33291C", turf="#5E7A2E", sun="#E9C46A", mist="#F3F1EA")]
PAL_C = [dict(ink="#13294B", sign="#C8362E", sky="#E6EFF6"),
         dict(ink="#1F3A24", sign="#2E7D32", sky="#EAF3E6"),
         dict(ink="#2B2B30", sign="#D9692A", sky="#F2EEE8"),
         dict(ink="#3A1F4A", sign="#7B3FA0", sky="#F1EAF5"),
         dict(ink="#0E3B3A", sign="#0F8A7E", sky="#E3F3F1")]
PAL_D = [dict(paper="#F6F1E6", ink="#2A2418", acc="#B4532A", soft="#ECE3D0"),
         dict(paper="#F3F2EA", ink="#1E2A22", acc="#3E6B3A", soft="#E3E6D6"),
         dict(paper="#F5F0EA", ink="#22263A", acc="#2F4C8C", soft="#E7E2DA"),
         dict(paper="#F7EFE8", ink="#3A2320", acc="#9E2B3A", soft="#EEDFD6")]
PAL_E = [dict(bg="#0F1712", card="#1B2620", acc="#C6F04D", on="#0F1712"),
         dict(bg="#121216", card="#1F1F26", acc="#FF8A3D", on="#121216"),
         dict(bg="#0D1622", card="#18243A", acc="#5EE0C6", on="#0D1622"),
         dict(bg="#18120E", card="#271E18", acc="#F7C948", on="#18120E")]


def uimg(pid, w=900):
    return f"https://images.unsplash.com/photo-{pid}?w={w}&q=75&auto=format&fit=crop"


DAY_SHORT = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri", "Saturday": "Sat", "Sunday": "Sun"}


def clean_time(s):
    s = s.replace(" ", " ").replace(" ", " ").replace("–", "–")
    s = re.sub(r":00", "", s)
    s = re.sub(r"\s*–\s*", "–", s)
    return s.strip()


def hours_text(weekday_hours):
    """['Monday: 7 AM – 8 PM', ...] -> 'Mon–Sat 7 AM–8 PM' (None when open 24 hours or unknown)"""
    if not weekday_hours:
        return None
    rows = []
    for line in weekday_hours:
        day, _, val = line.partition(":")
        rows.append((DAY_SHORT.get(day.strip(), day.strip()[:3]), clean_time(val)))
    if all("24 hours" in v for _, v in rows if v != "Closed"):
        return None
    groups = []
    for d, v in rows:
        if v == "Closed":
            continue
        if groups and groups[-1][2] == v and groups[-1][1] == prev_day(d):
            groups[-1][1] = d
        else:
            groups.append([d, d, v])
    parts = []
    for a, b, v in groups:
        days = a if a == b else f"{a}–{b}"
        parts.append(f"{days} {v}")
    return ", ".join(parts)


ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def prev_day(d):
    i = ORDER.index(d) if d in ORDER else 0
    return ORDER[i - 1] if i > 0 else None


def monogram(brand):
    words = [w for w in re.split(r"[\s&/-]+", brand) if w and w.upper() not in {"LLC", "INC", "INC.", "CO", "THE", "AND", "OF"}]
    letters = "".join(w[0] for w in words[:2]).upper()
    return letters or brand[:1].upper()


def build(lead_path):
    lead = json.load(open(lead_path))
    slug = lead["slug"]
    h = int(hashlib.sha1(slug.encode()).hexdigest(), 16)
    pal = PALETTES[h % len(PALETTES)]
    south = lead.get("state", "").upper() in SOUTH

    services = []
    for s in lead.get("services") or [{"key": k} for k in ("mow", "cleanup", "trim", "mulch")]:
        k = s["key"]
        chip, title, text = DEFAULT_SERVICES.get(k, DEFAULT_SERVICES.get(s.get("layer", ""), (k.title(), k.title(), "")))
        lay = s.get("layer", k)
        icon_key = s.get("icon") or (("palm" if south else "tree") if lay == "trees" else lay)
        services.append(dict(
            key=k,
            layer=s.get("layer", k),
            chip=s.get("chip", chip),
            title=s.get("title", title),
            text=s.get("text", text),
            icon=ICONS.get(icon_key, ICONS["leaf"]),
            photo_id=s.get("photo") or PH.get(lay) or PH["leaf"],
        ))
    tpl = lead.get("template") or "abc"[h % 3]
    pool = ["1642541744624-7a2a89545a32", "1458245201577-fc8a130b8829", "1764969370921-7c8df49171cd", "1689728318937-17d24bc0a65c"]
    used = set()
    for x in services:
        if x["photo_id"] in used:
            x["photo_id"] = next((c for c in pool if c not in used), x["photo_id"])
        used.add(x["photo_id"])
        x["photo"] = uimg(x["photo_id"], 800)
    hero_id = lead.get("hero") if lead.get("hero") and lead["hero"] not in used else next((c for c in HERO.get(tpl, HERO["b"])[h % 3:] + HERO.get(tpl, HERO["b"]) if c not in used), HERO["b"][0])
    used.add(hero_id)
    crew_id = next((c for c in CREW if c not in used), CREW[0])

    digits = re.sub(r"\D", "", lead["phone"])
    if len(digits) == 10:
        digits = "1" + digits
    phone = lead["phone"]

    ht = lead.get("hours_text") or hours_text(lead.get("weekday_hours"))
    rating = lead.get("rating")
    reviews = lead.get("reviews")
    band = lead.get("band")
    if not band:
        band = []
        if rating:
            band.append([f"{rating:.1f} stars", f"{reviews} reviews on Google"])
        first = (ht or "").split(", ")[0]
        days, _, times = first.partition(" ")
        if times:
            band.append([days, times.replace("–", " to ")])
        else:
            band.append([lead["city"], f"Serving {lead.get('area', lead['city'])}"])
        band.append(["Free quotes", "Send a few photos, get a price"])

    brand = lead.get("brand") or lead["name"]
    pi = lead.get("pal", h % 3)
    qs = [q["text"] for q in lead.get("quotes", [])]
    short = [q for q in qs if len(q) <= 150]
    hero_quote = lead.get("hero_quote") or (min(short, key=lambda q: abs(len(q) - 110)) if short else (qs[0] if qs else ""))
    words = brand.split()
    name_main, name_tail = (" ".join(words[:-1]), words[-1]) if len(words) > 1 else (brand, "")
    subject = f"Website for {brand}"
    body = f"Hi Ed, I saw the website you made for {brand}. "
    og = f"https://shmanov.com/demo/{slug}/og.png" if os.path.exists(os.path.join(ROOT, "demo", slug, "og.png")) else None

    ctx = dict(
        lead,
        brand=brand,
        tagline=lead.get("tagline", "Lawn Care"),
        kicker=lead.get("kicker", f"Lawn care in {lead['city']}"),
        pal=pal,
        south=south,
        roof="#A46E52" if south else "#6F6B66",
        seed=h % 100000,
        monogram=monogram(brand),
        tel="+" + digits,
        phone=phone,
        rating=rating,
        rating_text=f"{rating:.1f}" if rating else "",
        reviews=reviews,
        hours_text=ht,
        band=band,
        services=services,
        offered_json=json.dumps(sorted({s["layer"] for s in services})),
        services_lede=lead.get("services_lede", f"One local crew for the whole yard, all around {lead['city']}."),
        quotes=lead.get("quotes", []),
        about_title=lead.get("about_title", f"Local to {lead['city']}"),
        about=lead.get("about", []),
        big_number=lead.get("big_number"),
        big_number_label=lead.get("big_number_label", ""),
        area=lead.get("area", lead["city"]),
        address=lead.get("address"),
        notes_placeholder=lead.get("notes_placeholder", "Front yard is overgrown and the hedges need a cut. About 1/4 acre."),
        reply_who=lead.get("owner") or brand,
        meta_desc=lead.get("meta_desc", f"{brand}: {lead.get('tagline', 'lawn care').lower()} in {lead['city']}, {lead['state']}. Free quotes. Call {phone}."),
        price_setup=lead.get("price_setup", PRICE_SETUP),
        price_month=lead.get("price_month", PRICE_MONTH),
        ed_email=ED_EMAIL,
        mail_subject=quote(subject),
        mail_body=quote(body),
        og_image=og,
        fonts=open(os.path.join(HERE, "assets", "fonts.html")).read(),
        pb=PAL_B[pi % len(PAL_B)],
        pc=PAL_C[pi % len(PAL_C)],
        pd=PAL_D[pi % len(PAL_D)],
        pe=PAL_E[pi % len(PAL_E)],
        hero_quote=hero_quote,
        name_main=name_main,
        name_tail=name_tail,
        owner_or_we=lead.get("owner") or "We",
        hero_photo=uimg(hero_id, 1800),
        about_photo=uimg(crew_id, 1000),
    )

    env = Environment(loader=FileSystemLoader(os.path.join(HERE, "templates")), autoescape=select_autoescape(["html"]))
    name = lead.get("niche", "lawn") + ("" if tpl == "a" else "_" + tpl)
    html = env.get_template(f"{name}.html").render(**ctx)
    out_dir = os.path.join(ROOT, "demo", slug)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")
    open(out, "w").write(html)
    return out, len(html)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        out, n = build(p)
        print(f"{out}  {n//1024} KB")
