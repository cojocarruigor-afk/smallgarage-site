"""Small Garage: site static RO/RU din site.json -> public/.
Rulare: python build.py   (doar biblioteca standard). Linkurile sunt relative, deci merge
oriunde: pe domeniu, într-un subfolder sau cu python -m http.server.
Pozele stau în assets/img/<nume>.webp (hero, atelier, câte una pe serviciu, cu numele slug-ului)."""
import json, shutil, html, hashlib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
OUT = ROOT / "public"
D = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
BASE = D["base_url"].rstrip("/")
LANGS = ("ro", "ru")
SVC = {s["slug"]: s for s in D["services"]}
e = html.escape
VER = {n: hashlib.md5((ROOT / "assets" / n).read_bytes()).hexdigest()[:8] for n in ("style.css", "app.js")}


VIBER = f"viber://chat?number=%2B{D['whatsapp']}" if D["whatsapp"] else ""
WA_ICO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.4-.2z"/></svg>'
VB_ICO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M11.4 2C9.6 2 5.7 2.2 3.6 4.1 2.1 5.6 1.6 7.8 1.5 10.5c-.1 2.7-.1 7.8 4.8 9.2v2.1s0 .8.5 1c.6.2 1-.4 1.6-1l1.2-1.4c3.3.3 5.9-.4 6.2-.5.7-.2 4.4-.7 5-5.6.6-5.1-.3-8.3-2-9.7C17.4 3.4 15.2 2 11.4 2zm.2 1.6c3.3 0 5.3 1 5.9 1.5 1.4 1.2 2.1 4 1.6 8.2-.5 4-3.4 4.3-3.9 4.5-.2.1-2.4.6-5.2.4l-2.4 2.6v-2.6c-4.2-1.2-4-5.5-3.9-7.8.1-2.3.5-4.1 1.7-5.3 1.7-1.6 5-1.5 6.2-1.5zm.5 2.6a.3.3 0 0 0 0 .6 4.4 4.4 0 0 1 4.4 4.5.3.3 0 0 0 .6 0 5 5 0 0 0-5-5.1zm-3.3.6c-.3 0-.6.1-.8.3-.6.5-1.2 1.2-1 1.9.3.7 1.5 3.4 3.6 5.1 2 1.6 3.9 2 4.4 2.1.6 0 1.2-.6 1.6-1.1.3-.4.2-.9-.2-1.1l-1.5-1c-.4-.3-.9-.1-1.1.2l-.4.5c-.2.3-.6.2-.6.2-2.8-.7-3.5-3.5-3.5-3.5s0-.4.2-.6l.5-.4c.3-.2.4-.7.2-1.1l-1-1.5a.8.8 0 0 0-.4-.2zm3.6.6a.3.3 0 0 0 0 .6 2.6 2.6 0 0 1 2.6 2.7.3.3 0 0 0 .6 0 3.2 3.2 0 0 0-3.2-3.3zm.2 1.3a.3.3 0 0 0 0 .6 1.2 1.2 0 0 1 1.2 1.2.3.3 0 0 0 .6 0 1.8 1.8 0 0 0-1.8-1.8z"/></svg>'


def wa(text=""):
    return f"https://wa.me/{D['whatsapp'] or ''}?text={quote(text)}"


def tel(r, lang):
    return f"tel:{D['phone']}" if D["phone"] else f"{r}{lang}/contact/"


def img(r, name, alt, cls="", eager=False):
    if not (ROOT / "assets/img" / f"{name}.webp").exists():
        return f'<div class="ph {cls}" role="img" aria-label="{e(alt)}"></div>'
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    ss = f' srcset="{r}assets/img/{name}-800.webp 800w, {r}assets/img/{name}.webp 1600w" sizes="100vw"' if (ROOT / "assets/img" / f"{name}-800.webp").exists() else ""
    return f'<img class="{cls}" src="{r}assets/img/{name}.webp"{ss} alt="{e(alt)}" {load}>'


LOGO = ('<svg class="logo-mark" viewBox="0 0 32 32" aria-hidden="true"><path d="M3 29V11L16 3l13 8v18" fill="none" stroke="currentColor" stroke-width="3"/>'
        '<path d="M9 29V17h14v12M9 21h14M9 25h14" fill="none" stroke="#D7141A" stroke-width="2.4"/></svg>')


def page(lang, path, title, desc, body, schema=(), noindex=False):
    u = D["ui"][lang]
    depth = 1 + path.count("/")
    r = "../" * depth
    other = u["other"]
    url = f"{BASE}/{lang}/{path}"
    robots = '<meta name="robots" content="noindex, nofollow">' if (D["prototype"] or noindex) else ""
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}/{path}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}/ro/{path}">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    data = {"lang": lang, "wa": D["whatsapp"] or "", "ui": u,
            "svc": {k: {"name": v[lang]["name"], "time": v["duration"][lang]} for k, v in SVC.items()},
            "sym": {s["id"]: {"t": s[lang], "s": s["service"]} for s in D["symptoms"]}, "maint": [[m[lang], m["km"]] for m in D["maint"]]}
    proto = f'<div class="proto">{e(u["proto"])}</div>' if D["prototype"] else ""
    links = [("servicii/", u["nav_services"]), ("companii/", u["b2b_nav"]), ("despre/", u["nav_about"]),
             ("sfaturi/", u["nav_tips"]), ("contact/", u["nav_contact"])]
    nav = "".join(f'<a href="{r}{lang}/{h}">{t}</a>' for h, t in links)
    foot_nav = nav + f'<a href="{r}{lang}/garantie/">{u["nav_warranty"]}</a><a href="{r}{lang}/intrebari/">{u["nav_faq"]}</a>'
    phone = f'<a class="top-phone" href="{tel(r, lang)}" data-ev="call">{D["phone_display"]}</a>' if D["phone_display"] else ""
    doc = f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{url}">{alts}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="website">
<meta name="theme-color" content="#111111"><link rel="icon" href="{r}assets/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{r}assets/style.css?v={VER["style.css"]}">{ld}<script>document.documentElement.classList.add("js")</script></head>
<body>{proto}
<header class="top"><div class="wrap top-in">
<a class="logo logo-img" href="{r}{lang}/"><img src="{r}assets/img/logo-alb.png" alt="Small Garage" width="150" height="56"></a>
<nav class="nav">{nav}</nav>
<details class="mnav"><summary aria-label="{u["menu"]}"><span></span><span></span><span></span></summary><nav>{nav}<a href="{r}{lang}/garantie/">{u["nav_warranty"]}</a><a href="{r}{lang}/intrebari/">{u["nav_faq"]}</a></nav></details>
{phone}
<a class="msg-ico wa-ico" href="{wa()}" data-ev="wa" aria-label="WhatsApp">{WA_ICO}</a><a class="msg-ico vb-ico" href="{VIBER}" data-ev="viber" aria-label="Viber">{VB_ICO}</a>
<a class="lang" href="{r}{other}/{path}" hreflang="{other}" lang="{other}">{u["other_label"]}</a>
<a class="btn btn-red top-book" href="{r}{lang}/#fisa">{u["book"]}</a>
</div></header>
<main>{body}</main>
<footer class="foot"><div class="wrap foot-in">
<div><a class="logo logo-img" href="{r}{lang}/"><img src="{r}assets/img/logo-alb.png" alt="Small Garage" width="150" height="56"></a><p>{u["footer"]} · {e(D["address"][lang])}</p></div>
<nav class="nav">{foot_nav}</nav>
<p class="small">© 2026 Small Garage</p></div></footer>
<div class="bar"><a href="{tel(r, lang)}" data-ev="call">{u["call"]}</a><a href="{wa()}" data-ev="wa" aria-label="WhatsApp">{WA_ICO}</a><a href="{VIBER}" data-ev="viber" aria-label="Viber">{VB_ICO}</a><a href="{r}{lang}/#fisa" class="bar-book">{u["book"]}</a></div>
<script>window.SG={json.dumps(data, ensure_ascii=False)}</script><script src="{r}assets/app.js?v={VER["app.js"]}" defer></script>
</body></html>"""
    f = OUT / lang / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def ticket(lang, only=None):
    """Programarea: simptom -> serviciu -> mesaj WhatsApp. `only` = slug (pagina serviciului)."""
    u = D["ui"][lang]
    syms = [s for s in D["symptoms"] if not only or s["service"] == only or s["id"] == "altceva"]
    chips = "".join(f'<button type="button" class="tile" data-sym="{s["id"]}" aria-pressed="false">{e(s[lang])}</button>' for s in syms)
    when = "".join(f'<button type="button" class="chip" data-when aria-pressed="false">{e(w)}</button>' for w in u["when"])
    return f"""<form class="book" id="fisa" data-only="{only or ''}" onsubmit="return false">
<div class="book-l"><h2 class="book-h">{u["ticket_q"]}</h2><div class="tiles" role="group" aria-label="{e(u["ticket_q"])}">{chips}</div></div>
<div class="book-r"><p class="book-kick">{u["ticket_h"]}</p>
<label class="field" for="car-{only or 'home'}">{u["ticket_car"]}<input id="car-{only or 'home'}" name="car" autocomplete="off" placeholder="{e(u["ticket_car_ph"])}"></label>
<fieldset><legend>{u["ticket_when"]}</legend><div class="chips">{when}</div></fieldset>
<div class="book-out" hidden><span data-o="svc"></span><span data-o="time"></span></div>
<a class="btn btn-red btn-big t-send" href="{wa(u["msg_hello"] + chr(10) + u["msg_default"])}" data-ev="wa">{u["ticket_send"]}</a>
<label class="field" for="cb-{only or 'home'}">{u["cb_phone"]}<input id="cb-{only or 'home'}" name="cb" type="tel" inputmode="tel" autocomplete="tel" placeholder="{e(u["cb_ph"])}"></label>
<a class="btn btn-line-dark btn-big t-cb" href="{wa()}" data-ev="callback">{u["cb_btn"]}</a>
<p class="book-note">{u["ticket_note"]}</p></div>
</form>"""


ICONS = {
    "scan": '<rect x="4" y="6" width="24" height="16" rx="2"/><path d="M10 26h12M16 22v4M9 15l3-4 3 6 3-8 3 6h3"/>',
    "check": '<rect x="6" y="4" width="20" height="24" rx="2"/><path d="M11 4v3h10V4M11 17l3 3 7-7"/>',
    "shield": '<path d="M16 3l10 4v8c0 7-4.5 11.5-10 14C10.5 26.5 6 22 6 15V7z"/><path d="M11.5 16l3 3 6-6"/>',
    "chat": '<path d="M5 7h22v14H14l-6 5v-5H5z"/><path d="M10 13h12M10 17h8"/>',
    "doc": '<path d="M8 3h11l6 6v20H8z"/><path d="M19 3v6h6M12 15h9M12 19h9M12 23h6"/>',
    "bays": '<path d="M3 27V11l13-7 13 7v16"/><path d="M8 27v-9h16v9M8 22h16M16 18v9"/>',
    "car": '<path d="M4 20l2.5-7A3 3 0 0 1 9.3 11h13.4a3 3 0 0 1 2.8 2l2.5 7v5H4z"/><path d="M4 20h24"/><circle cx="9.5" cy="25" r="2.5"/><circle cx="22.5" cy="25" r="2.5"/>',
    "star": '<circle cx="16" cy="13" r="8"/><path d="M16 9l1.2 2.6 2.8.3-2.1 1.9.6 2.8L16 15.2l-2.5 1.4.6-2.8-2.1-1.9 2.8-.3z"/><path d="M11 20l-2 9 7-3 7 3-2-9"/>',
    "clock": '<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 3"/>',
}


def adv_tabs(lang):
    tabs = D["ui"][lang]["adv"]
    bt = "".join(f'<button type="button" role="tab" id="tab-{i}" aria-controls="panel-{i}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{e(t["t"])}</button>' for i, t in enumerate(tabs))
    panels = ""
    for i, t in enumerate(tabs):
        items = "".join(f'<div class="adv-i"><svg viewBox="0 0 32 32" aria-hidden="true">{ICONS[ic]}</svg><h3>{e(h)}</h3><p>{e(x)}</p></div>' for ic, h, x in t["items"])
        panels += f'<div class="adv-p" role="tabpanel" id="panel-{i}" aria-labelledby="tab-{i}"{"" if i == 0 else " hidden"}>{items}</div>'
    return f'<div class="adv"><div class="adv-tabs" role="tablist">{bt}</div>{panels}</div>'


def counters(lang):
    u = D["ui"][lang]
    items = "".join(f'<div class="cnt"><b data-to="{n}">{n}</b><i>{e(suf)}</i><span>{e(t)}</span></div>' for n, suf, t in u["counters"])
    return f'<section class="counters"><div class="wrap"><h2 class="sr">{e(u["counters_h"])}</h2><div class="cnt-grid">{items}</div></div></section>'


def maint(lang, r):
    u = D["ui"][lang]
    rows = "".join(f'<li data-km="{m["km"]}"><a href="servicii/{m["svc"]}/">{e(m[lang])}</a><span class="m-bar"><i></i></span><span class="m-st"></span><span class="m-int">{u["maint_every"]} {m["km"]:,} km</span></li>'.replace(",", " ") for m in D["maint"])
    return f"""<section class="sec maint"><div class="wrap"><h2 class="h2">{e(u["maint_h"])}</h2><p class="lead lead-dark">{e(u["maint_lead"])}</p>
<div class="m-box"><label class="m-km" for="km-{lang}">{u["maint_km"]}: <output id="km-out">60 000</output> km</label>
<input id="km-{lang}" type="range" min="0" max="200000" step="5000" value="60000">
<ul class="m-list">{rows}</ul>
<a class="btn btn-red m-send" href="{wa()}" data-ev="wa">{u["maint_send"]}</a></div></div></section>"""


def faq_html(lang):
    return "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in D["faq"][lang])


def business(lang):
    b = {"@context": "https://schema.org", "@type": "AutoRepair", "@id": f"{BASE}/#business", "name": D["brand"],
         "url": f"{BASE}/{lang}/", "areaServed": "Chișinău",
         "address": {"@type": "PostalAddress", "streetAddress": "Str. Bucuriei 1", "addressLocality": "Chișinău", "addressCountry": "MD"},
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": D["ui"][lang]["services_h"],
                             "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[lang]["name"]}} for s in D["services"]]}}
    if D["phone"]:
        b["telephone"] = D["phone"]
    b["openingHours"] = ["Mo-Fr 09:00-18:00", "Sa 09:00-15:00"]
    if D["instagram"]:
        b["sameAs"] = [D["instagram"]]
    if D["geo"]:
        b["geo"] = {"@type": "GeoCoordinates", "latitude": D["geo"][0], "longitude": D["geo"][1]}
    return b


def faq_schema(lang):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in D["faq"][lang] if "(de confirmat)" not in a and "(уточняется)" not in a]}


def contact_block(lang, r):
    u = D["ui"][lang]
    hours = "".join(f"<tr><td>{e(d)}</td><td>{e(h)}</td></tr>" for d, h in D["hours"][lang])
    return f"""<section class="contact" id="contact"><div class="wrap contact-in">
<div><h2 class="h2">{u["contact_h"]}</h2>
<a class="contact-phone" href="{tel(r, lang)}" data-ev="call">{D["phone_display"] or u["tbd"]}</a>
<div class="contact-btns"><a class="btn btn-red" href="{wa()}" data-ev="wa">{WA_ICO}WhatsApp</a><a class="btn btn-line" href="{VIBER}" data-ev="viber">{VB_ICO}Viber</a><a class="btn btn-line" href="{tel(r, lang)}" data-ev="call">{u["call"]}</a></div></div>
<div><h3 class="lbl">{u["address_h"]}</h3><p>{e(D["address"][lang])}</p>
<h3 class="lbl">{u["hours_h"]}</h3><table class="hours">{hours}</table></div></div>
<div class="wrap map"><a class="map-link" href="https://www.google.com/maps/search/?api=1&query={quote("Strada Bucuriei 1, Chișinău")}" target="_blank" rel="noopener" aria-label="{u["map_open"]}">{img(r, "harta", e(D["address"][lang]), "map-img")}<span class="map-tag">Small Garage · {e(D["address"][lang])}</span></a><p class="map-attr">© OpenStreetMap</p>
<a class="btn btn-line map-btn" href="https://www.google.com/maps/search/?api=1&query={quote("Strada Bucuriei 1, Chișinău")}" target="_blank" rel="noopener">{u["map_open"]} ↗</a></div></section>"""


# ---- componente vizuale comune ----
EXTRA_ICONS = {
    "wrench": '<path d="M20 4a6 6 0 0 0-5.7 7.9L4 22.2V28h5.8l10.3-10.3A6 6 0 0 0 28 12l-4 4-4-1-1-4 4-4a6 6 0 0 0-3-3z"/>',
    "van": '<path d="M3 22V9h17l6 6h3v7"/><path d="M20 9v6h9M3 22h26"/><circle cx="9" cy="23.5" r="2.5"/><circle cx="23" cy="23.5" r="2.5"/>',
    "bus": '<rect x="5" y="4" width="22" height="20" rx="3"/><path d="M5 14h22M9 9h14"/><circle cx="10" cy="26" r="2"/><circle cx="22" cy="26" r="2"/>',
    "suv": '<path d="M3 21v-5l3-6h16l5 6v5z"/><path d="M3 16h24M12 10v6"/><circle cx="9" cy="22.5" r="2.5"/><circle cx="22" cy="22.5" r="2.5"/>',
    "drop": '<path d="M16 3c5 7 9 11 9 16a9 9 0 0 1-18 0c0-5 4-9 9-16z"/><path d="M12 20a4 4 0 0 0 4 4"/>',
    "snow": '<path d="M16 3v26M5 9.5l22 13M27 9.5l-22 13M12 5l4 3 4-3M12 27l4-3 4 3"/>',
    "battery": '<rect x="4" y="9" width="24" height="16" rx="2"/><path d="M9 9V6h4v3M19 9V6h4v3M9 17h5M20 14v6M17 17h6"/>',
    "report": '<path d="M7 3h18v26H7z"/><path d="M11 9h10M11 13h10M11 17h6M11 23l3-3 3 2 4-5"/>',
}


def ico(name):
    return f'<svg viewBox="0 0 32 32" aria-hidden="true">{ICONS.get(name) or EXTRA_ICONS.get(name, "")}</svg>'


def iconrow(items, cls=""):
    return f'<div class="iconrow {cls} rv">' + "".join(f'<div class="ir-i">{ico(i)}<h3>{e(h)}</h3><p>{e(p)}</p></div>' for i, h, p in items) + "</div>"


def facts(items):
    cells = []
    for v, k in items:
        num = str(v).rstrip("+")
        big = f'<b data-to="{num}">{num}</b><i>+</i>' if str(v).endswith("+") and num.isdigit() else (f'<b data-to="{num}">{num}</b>' if num.isdigit() else f"<b>{e(str(v))}</b>")
        cells.append(f'<div class="cnt">{big}<span>{e(k)}</span></div>')
    return f'<section class="counters facts"><div class="wrap"><div class="cnt-grid">{"".join(cells)}</div></div></section>'


def split(rr, image, title, inner, rev=False):
    return f'<section class="sec"><div class="wrap split2 {"rev" if rev else ""} rv"><div class="s2-img">{img(rr, image, title, "")}</div><div class="s2-txt"><h2 class="h2">{e(title)}</h2>{inner}</div></div></section>'


def cta_band(rr, lang, image="atelier"):
    u = D["ui"][lang]
    msg = u["msg_hello"] + chr(10) + u["msg_default"]
    return f"""<section class="b2b-band cta-band">{img(rr, image, u["cta_h"], "b2b-img")}<div class="wrap b2b-in"><div><h2>{e(u["cta_h"])}</h2><p>{e(u["cta_p"])}</p></div>
<div class="cta-btns"><a class="btn btn-red" href="{wa(msg)}" data-ev="wa">{WA_ICO}WhatsApp</a><a class="btn btn-line" href="{VIBER}" data-ev="viber">{VB_ICO}Viber</a><a class="btn btn-line" href="{tel(rr, lang)}" data-ev="call">{u["call"]} {D["phone_display"] or ""}</a></div></div></section>"""


def card(rr, href, image, title, text, more):
    return f'<a class="art-card" href="{href}">{img(rr, image, title, "art-img")}<div><h2>{e(title)}</h2><p>{e(text)}</p><span class="more">{e(more)} →</span></div></a>'



def build_lang(lang):
    u = D["ui"][lang]
    r = "../"
    rows = "".join(f"""<li><a class="row" href="servicii/{s['slug']}/">{img(r, s['slug'], s[lang]['name'], 'row-img')}
<span class="row-n">{e(s[lang]['name'])}</span><span class="row-d">{e(s[lang]['short'])}</span><span class="row-t">{e(s['duration'][lang])}</span><span class="row-go" aria-hidden="true">→</span></a></li>"""
                   for s in D["services"])
    steps = "".join(f'<li><h3>{e(h)}</h3><p>{e(t)}</p></li>' for h, t in u["steps"])
    tick = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
    home = f"""<section class="hero">{img(r, "hero", u["h1"], "hero-img", eager=True)}
<div class="wrap hero-in"><p class="eyebrow">{e(u["eyebrow"])}</p>
<h1 class="h1">{e(u["h1"])}<span>{e(u["h1_2"])}</span></h1>
<div class="hero-grid">
<div><p class="lbl-l">{e(u["benefits_h"])}</p><ul class="ben">{"".join(f"<li>{tick}{e(t)}</li>" for t in u["benefits"])}</ul></div>
<div><p class="lbl-l">{e(u["how_h"])}</p><ol class="how">{"".join(f"<li><b>{i}</b>{e(t)}</li>" for i, t in enumerate(u["how"], 1))}</ol></div>
</div>
<div class="hero-cta"><a class="btn btn-red" href="#fisa">{e(u["hero_book"])}</a><a class="btn btn-ghost" href="{tel(r, lang)}" data-ev="call">{u["hero_call"]} {D["phone_display"] or ""}</a></div></div></section>
{counters(lang)}
<section class="sec book-sec"><div class="wrap">{ticket(lang)}</div></section>
<section class="board" id="servicii"><div class="wrap"><h2 class="h2">{u["services_h"]}</h2><ul class="rows">{rows}</ul></div></section>
{maint(lang, r)}
<section class="sec why"><div class="wrap"><h2 class="h2">{e(u["why_h"])}</h2>{adv_tabs(lang)}</div></section>
<section class="b2b-band">{img(r, "flota", u["b2b_band_h"], "b2b-img")}<div class="wrap b2b-in"><div><h2>{e(u["b2b_band_h"])}</h2><p>{e(u["b2b_band_p"])}</p></div><a class="btn btn-red" href="companii/">{e(u["b2b_form_h"])} →</a></div></section>
<section class="sec"><div class="wrap narrow"><h2 class="h2">{u["faq_h"]}</h2>{faq_html(lang)}</div></section>
{contact_block(lang, r)}"""
    page(lang, "", u["home_title"], u["home_desc"], home, [business(lang), faq_schema(lang)])

    def head(rr, image, h1, crumbs=True, extra=""):
        cr = f'<p class="crumbs"><a href="{rr}{lang}/">{u["back_home"]}</a></p>' if crumbs else ""
        return f'<section class="svc-hero">{img(rr, image, h1, "hero-img", eager=True)}<div class="wrap">{cr}<h1 class="h1 h1-page">{e(h1)}</h1>{extra}</div></section>'
    cta = f'<a class="btn btn-red" href="{wa(u["msg_hello"] + chr(10) + u["msg_default"])}" data-ev="wa">{u["whatsapp"]}</a>'

    # ---- companii ----
    hf = "".join(f'<div><dt>{e(v)}</dt><dd>{e(k)}</dd></div>' for v, k in u["b2b_hero_facts"])
    cmp_rows = "".join(f"<tr><th>{e(a)}</th><td class='y'>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in u["b2b_cmp"])
    cmp_head = "".join(f"<th>{e(c)}</th>" for c in u["b2b_cmp_cols"])
    b2b_faq = "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in u["b2b_faq"])
    fl = [a for a in D["articles"] if a["slug"] == "service-pentru-flote"]
    b2b = head("../../", "flota", u["b2b_h1"], extra=f'<p class="lead">{e(u["b2b_lead"])}</p><dl class="stats">{hf}</dl>') + f"""
<section class="sec"><div class="wrap"><h2 class="h2">{e(u["b2b_types_h"])}</h2>{iconrow(u["b2b_types"], "c4")}</div></section>
<section class="sec proc-sec"><div class="wrap"><h2 class="h2">{e(u["b2b_proc_h"])}</h2><ol class="proc">{"".join(f"<li><b>{i}</b><h3>{e(h)}</h3><p>{e(x)}</p></li>" for i, (h, x) in enumerate(u["b2b_proc"], 1))}</ol></div></section>
<section class="sec"><div class="wrap"><h2 class="h2">{e(u["b2b_get_h"])}</h2>{iconrow(u["b2b_get"], "c3")}</div></section>
<section class="sec sec-soft"><div class="wrap"><h2 class="h2">{e(u["b2b_cmp_h"])}</h2><div class="tbl rv"><table class="cmp"><thead><tr>{cmp_head}</tr></thead><tbody>{cmp_rows}</tbody></table></div></div></section>
<section class="sec" id="oferta"><div class="wrap svc-in"><div><h2 class="h2">{e(u["b2b_faq_h"])}</h2>{b2b_faq}
{"".join(f'<h2 class="lbl mt">{u["rel_art"]}</h2><div class="arts one">{card("../../", "../sfaturi/" + a["slug"] + "/", a["img"], a[lang]["t"], a[lang]["d"], u["read_more"])}</div>' for a in fl)}</div>
<form class="book b2b" onsubmit="return false"><h2 class="book-h">{u["b2b_form_h"]}</h2>
<label class="field" for="b2b-co">{u["b2b_company"]}<input id="b2b-co" name="co" autocomplete="organization" placeholder="{e(u["b2b_company_ph"])}"></label>
<label class="field" for="b2b-n">{u["b2b_cars"]}<input id="b2b-n" name="n" inputmode="numeric" placeholder="{e(u["b2b_cars_ph"])}"></label>
<a class="btn btn-red btn-big b2b-send" href="{wa(u["msg_b2b"])}" data-ev="wa">{WA_ICO}{u["b2b_send"]}</a>
<a class="btn btn-line-dark btn-big t-cb" href="{VIBER}" data-ev="viber">{VB_ICO}Viber</a>
<p class="book-note"><a href="{tel("../../", lang)}" data-ev="call">{u["call"]} {D["phone_display"] or ""}</a></p></form></div></section>""" + cta_band("../../", lang, "flota")
    bfaq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in u["b2b_faq"]]}
    page(lang, "companii/", u["b2b_title"], u["b2b_desc"], b2b, [business(lang), bfaq])

    # ---- toate serviciile ----
    rows2 = rows.replace('href="servicii/', 'href="').replace('../assets/', '../../assets/')
    page(lang, "servicii/", u["svc_page_title"], u["svc_page_desc"],
         head("../../", "atelier", u["services_h"]) + f'<section class="board"><div class="wrap"><p class="lead board-lead">{e(u["svc_page_lead"])}</p><ul class="rows">{rows2}</ul></div></section>' + maint(lang, "../").replace('href="servicii/', 'href="') + cta_band("../../", lang), [business(lang)])

    # ---- despre ----
    vals = [["scan", h, t] if i == 0 else (["bays", h, t] if i == 1 else (["car", h, t] if i == 2 else ["shield", h, t])) for i, (h, t) in enumerate(u["about_blocks"])]
    page(lang, "despre/", u["about_title"], u["about_desc"],
         head("../../", "hero", u["about_h1"], extra=f'<p class="lead">{e(u["about_lead"])}</p>')
         + facts([("10+", u["f_exp"]), ("7", u["f_bays"]), ("6", u["counters"][2][2]), ("7", u["counters"][3][2])])
         + split("../../", "atelier", u["about_split_h"], f'<p class="lead lead-dark">{e(u["about_split_p"])}</p><p class="mt">{cta}</p>')
         + f'<section class="sec sec-soft"><div class="wrap"><h2 class="h2">{e(u["about_values_h"])}</h2>{iconrow(vals, "c4")}</div></section>'
         + cta_band("../../", lang) + contact_block(lang, "../../"), [business(lang)])

    # ---- garanție ----
    wsteps = [["shield", *u["war_blocks"][0]], ["doc", *u["war_blocks"][1]], ["chat", *u["war_blocks"][2]]]
    page(lang, "garantie/", u["war_title"], u["war_desc"],
         head("../../", "frane", u["war_h1"], extra=f'<p class="lead">{e(u["war_lead"])}</p>')
         + f'<section class="sec"><div class="wrap"><p class="war-term rv">{e(u["war_term"])}</p><h2 class="h2 mt">{e(u["war_steps_h"])}</h2>{iconrow(wsteps, "c3")}</div></section>'
         + cta_band("../../", lang), [business(lang)])

    # ---- întrebări ----
    page(lang, "intrebari/", u["faq_title"], u["faq_desc"],
         head("../../", "diagnosticare", u["faq_h"]) + f'<section class="sec"><div class="wrap narrow">{faq_html(lang)}</div></section>' + cta_band("../../", lang), [business(lang), faq_schema(lang)])

    # ---- sfaturi + articole ----
    arts = D["articles"]
    first, rest = arts[0], arts[1:]
    feat = f'<a class="feat rv" href="{first["slug"]}/">{img("../../", first["img"], first[lang]["t"], "")}<div><span class="tag">{e(u["featured"])}</span><h2>{e(first[lang]["t"])}</h2><p>{e(first[lang]["d"])}</p><span class="more">{u["read_more"]} →</span></div></a>'
    cards = "".join(card("../../", f'{a["slug"]}/', a["img"], a[lang]["t"], a[lang]["d"], u["read_more"]) for a in rest)
    page(lang, "sfaturi/", u["tips_title"], u["tips_desc"],
         head("../../", "motor", u["tips_h1"], extra=f'<p class="lead">{e(u["tips_lead"])}</p>') + f'<section class="sec"><div class="wrap">{feat}<div class="arts mt rv">{cards}</div></div></section>' + cta_band("../../", lang))
    for k, a in enumerate(arts):
        t = a[lang]
        paras = "".join(f"<p>{e(x)}</p>" for x in t["p"])
        sv = SVC[a["service"]][lang]["name"]
        others = [arts[(k + j) % len(arts)] for j in (1, 2, 3)]
        body = head("../../../", a["img"], t["t"]) + f"""<section class="sec"><div class="wrap narrow art"><div class="short rv"><b>{e(u["short_h"])}</b><p>{e(t["d"])}</p></div>{paras}
<div class="art-cta"><p><b>{e(u["art_cta"])}</b></p>{cta}<a class="btn btn-line-dark" href="../../servicii/{a["service"]}/">{e(sv)} →</a></div></div></section>
<section class="sec sec-soft"><div class="wrap"><h2 class="h2">{e(u["rel_arts"])}</h2><div class="arts">{"".join(card("../../../", "../" + o["slug"] + "/", o["img"], o[lang]["t"], o[lang]["d"], u["read_more"]) for o in others)}</div></div></section>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": t["t"], "description": t["d"], "inLanguage": lang,
              "author": {"@id": f"{BASE}/#business"}, "publisher": {"@id": f"{BASE}/#business"}}
        page(lang, f"sfaturi/{a['slug']}/", f'{t["t"]} | Small Garage', t["d"], body, [ld])

    page(lang, "contact/", u["contact_title"], u["contact_desc"], f'<div class="page-head"></div>{contact_block(lang, "../../")}', [business(lang)])

    # ---- paginile de servicii ----
    for s in D["services"]:
        t = s[lang]
        li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
        do_items = [[s["icons"][i % len(s["icons"])], x, ""] for i, x in enumerate(t["includes"])]
        related = "".join(card("../../../", f"../{x}/", x, SVC[x][lang]["name"], SVC[x][lang]["short"], u["more_svc"]) for x in s["rel"])
        related += "".join(card("../../../", f'../../sfaturi/{a["slug"]}/', a["img"], a[lang]["t"], a[lang]["d"], u["read_more"]) for a in D["articles"] if a["service"] == s["slug"])
        body = f"""<section class="svc-hero">{img("../../../", s["slug"], t["name"], "hero-img", eager=True)}<div class="wrap">
<p class="crumbs"><a href="../../">{u["back_home"]}</a> / <a href="../">{u["nav_services"]}</a></p>
<h1 class="h1 h1-page">{e(t["name"])}</h1><p class="lead">{e(t["short"])}</p></div></section>
{facts([(s["duration"][lang], u["f_dur"]), ("10+", u["f_exp"]), ("7", u["f_bays"]), (u["f_yes"], u["f_war"])])}
<section class="sec"><div class="wrap svc-in"><div class="rv"><p class="lead lead-dark">{e(t["intro"])}</p>
<h2 class="lbl">{u["svc_signs"]}</h2><ul class="ticks">{li(t["signs"])}</ul></div>
{ticket(lang, s["slug"])}</div></section>
<section class="sec sec-soft"><div class="wrap"><h2 class="h2">{u["do_h"]}</h2>{iconrow(do_items, "c3")}</div></section>
<section class="sec proc-sec"><div class="wrap"><h2 class="h2">{u["proc_h"]}</h2><ol class="proc">{"".join(f"<li><b>{i}</b><h3>{e(h)}</h3><p>{e(x)}</p></li>" for i, (h, x) in enumerate(u["proc"], 1))}</ol></div></section>
<section class="sec"><div class="wrap narrow"><h2 class="h2">{u["svc_faq_h"]} {e(t["name"].lower() if lang == "ro" else t["name"])}</h2>{"".join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in s["faq"][lang])}</div></section>
<section class="sec sec-soft"><div class="wrap"><h2 class="h2">{u["rel_h"]}</h2><div class="arts rv">{related}</div></div></section>
{cta_band("../../../", lang, s["slug"])}"""
        svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": t["name"], "description": t["desc"],
                  "provider": {"@id": f"{BASE}/#business"}, "areaServed": "Chișinău"}
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["back_home"], "item": f"{BASE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": t["name"], "item": f"{BASE}/{lang}/servicii/{s['slug']}/"}]}
        sfaq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"][lang]]}
        page(lang, f"servicii/{s['slug']}/", t["title"], t["desc"], body, [business(lang), svc_ld, crumbs, sfaq])


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for lang in LANGS:
        build_lang(lang)
    (OUT / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>Small Garage</title>'
                                    '<meta http-equiv="refresh" content="0; url=ro/"><link rel="canonical" href="' + BASE + '/ro/">'
                                    '<a href="ro/">Small Garage</a>', encoding="utf-8")
    u = D["ui"]["ro"]
    page("ro", "404/", u["nf_title"], u["nf_text"], f'<section class="sec page-head"><div class="wrap narrow"><h1 class="h1 h1-page">404</h1>'
         f'<p class="lead lead-dark">{u["nf_text"]}</p><a class="btn btn-red" href="../">{u["back_home"]}</a></div></section>', noindex=True)
    (OUT / "404.html").write_text((OUT / "ro/404/index.html").read_text(encoding="utf-8").replace('href="../../', 'href="/').replace('src="../../', 'src="/'), encoding="utf-8")
    shutil.rmtree(OUT / "ro/404")
    urls = [f"{l}/{p}" for l in LANGS for p in ["", "servicii/", "companii/", "despre/", "garantie/", "intrebari/", "sfaturi/", "contact/"] + [f"sfaturi/{a['slug']}/" for a in D["articles"]] + [f"servicii/{s}/" for s in SVC]]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     + "".join(f"<url><loc>{BASE}/{x}</loc></url>" for x in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if D["prototype"] else f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (OUT / "llms.txt").write_text(f"# {D['brand']}\n\n> Service auto în Chișinău (RO/RU). Telefon {D['phone_display'] or '-'}. Programare pe WhatsApp.\n\n## Servicii\n"
                                  + "".join(f"- [{s['ro']['name']}]({BASE}/ro/servicii/{s['slug']}/): {s['ro']['short']}\n" for s in D["services"])
                                  + f"\n## Pagini\n- [Contact]({BASE}/ro/contact/)\n- [Русский]({BASE}/ru/)\n", encoding="utf-8")
    (OUT / "CNAME").write_text(BASE.split("//")[1], encoding="utf-8")  # domeniul pentru GitHub Pages
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print("ok:", len(list(OUT.rglob("*.html"))), "pagini ->", OUT)


if __name__ == "__main__":
    main()
