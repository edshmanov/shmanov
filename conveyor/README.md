# Conveyor: concept sites for local businesses without a website

Daily run: find businesses with no website, build a concept site and a postcard for each, update Ed's report page.
Ed reads the report on his phone and marks which postcards to send. Write everything for Ed in Russian.

Report page (Claude artifact, database-backed): https://claude.ai/artifact/X6Ar4LehCsCuovTnh6ZPYe
- `leads/<slug>`: one card per business (fields below). `status`: ready | mailed | replied | skipped | won | lost. Ed sets `decision`: "send" | "skip" | null.
- `runs/<date>`: one row per search run: date, niche, towns[], checked, nosite, taken, note.
- `meta/status`: updated (ISO time), line ("газоны · Флорида"), note (a banner, empty string when nothing is blocked).
- Images on the page must be artifact assets (remote images are blocked): upload `/_blob/` thumbnails with the Artifact tool (`asset: true`, `file_paths`) and store their urls in the lead row (`thumb`, `card`).

## Steps

1. Pick 3–5 small towns (10k–60k people) in warm states where lawn care runs all year: FL first, then AZ, TX, GA, SC, LA, AL. Skip towns already in `runs`.
2. In Claude in Chrome, open `https://www.google.com/maps/search/lawn+care+in+<Town>,+<ST>?hl=en` and run the script in `maps_list.js` (returns no-site and Facebook-only businesses). Return short text only: long output or URLs with query strings get cut.
3. Keep a business only if all are true: lawn/landscape/sod/tree business (not a mower shop or a chain like TruGreen); rating 4.3+; 10+ reviews; a street address on Maps (a postcard needs it; service-area businesses with no address are skipped); a web search for the name + town finds no own website (directory pages and old business.google.com pages don't count).
4. Find an email: search Facebook pages for the name (https://www.facebook.com/search/pages/?q=<name>), match the page by phone or town, then read `<page>/directory_contact_info` (for profile.php pages: `profile.php?id=<id>&sk=directory_contact_info`). Most small lawn businesses list a Gmail there. If you land on Ed's own profile, stop reading it and skip. With an email, the offer goes as a Gmail draft for Ed to send; without one, as a letter (`letters.py`).
5. Get details with places_search (one query per business, max_results 1): full address with ZIP, hours, review texts, place_id. If it returns nothing, read the Maps place page text in Chrome.
6. Write `conveyor/leads/<slug>.json` (copy the shape of `royal-sowings.json`). Copy, in plain American English:
   - headline and sub from what reviews actually say; owner first name only if reviews name them
   - services only those the reviews or Maps category support; each service `key` is one of mow, cleanup, sod, trim, trees, mulch, design, fert, irrigation, snow, pressure; a service with no own drawing sets `layer` to the closest key
   - quotes: verbatim excerpts from real reviews (use … for cuts), never edited or invented; no reviewer names
   - never invent years in business, licenses, prices, guarantees or awards
7. `python3 conveyor/gen.py conveyor/leads/<slug>.json`, then `python3 conveyor/postcard.py conveyor/leads/<slug>.json`, then `gen.py` again (adds og:image). Check the QR decodes (cv2.QRCodeDetector on `conveyor/out/<slug>/front.png`).
8. Commit and push `demo/<slug>/` and the lead file (git attribution lines as the session asks). Vercel deploys shmanov.com in about a minute.
9. Report page: upload `t-<slug>.jpg` (240×320 crop of `demo/<slug>/card.png`) and `p-<slug>.jpg` (900×612 of `conveyor/out/<slug>/front.png`) as assets, then one ArtifactData batch: new `leads/<slug>` rows (status "ready", decision null, order after the last), a `runs/<date>` row, and `meta/status` with the new time.
10. Mailing: only for rows with decision "send" and status "ready", and only when a Lob key is configured (see below). After mailing set status "mailed", `mailed` (date), `arrives` (Lob expected delivery date), `lobId`. Never mail anything Ed did not mark.

## Lead row fields
name, fullName, city, state, niche, rating, reviews, phone, address, why ("Нет сайта · хозяин Woody" or "Только страница в Facebook"), fb, demo, thumb, card, status, decision, found, order; later mailed, arrives, lobId, visits, reply {text, ru, at}, answer.

## Mailing (not connected yet)
Lob prints and mails the 4×6 postcard: `conveyor/out/<slug>/front.html` and `back.html` (the back keeps Lob's address zone clear: 3.2835×2.375 in, 0.275 in from right, 0.25 in from bottom). Needs Ed's Lob account and API key. Until then, `meta/status.note` says postcards are not going out.

## Prices
On the concept page and postcard: $800 once, then $29/month. Contact: edshmanov@gmail.com.
