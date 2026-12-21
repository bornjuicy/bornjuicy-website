# Builds the Born Juicy guide pages (static HTML) into the bornjuicy.sg clone.
# Facts come only from the live homepage, llms.txt and its JSON-LD (21 Dec 2026), plus the Floral Charm homepage for the flower lines.
import json, os, sys, html, re
from urllib.parse import quote

# Run from the repo root:  python tools/seo-pages/build_bj.py   (then python tools/seo-pages/check_facts.py)
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://bornjuicy.sg"
WA = "https://wa.me/6596791309?text="
GEN_WA = "Hi Born Juicy! I'd like to order."
GRAB = "https://food.grab.com/sg/en/restaurant/born-juicy-geylang-bahru-ville-delivery/4-C7LGJYWCAEN1CE"
MAP = "https://www.google.com/maps/search/?api=1&amp;query=Born%20Juicy%2068%20Geylang%20Bahru%20Singapore%20330068"
FC = "https://floralcharm.shop/"

def wa(msg):
    return WA + quote(msg, safe="!'()*-._~")

def esc(s):
    return html.escape(s, quote=True)

def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

I = lambda name: f'<svg class="i" aria-hidden="true"><use href="#i-{name}"/></svg>'
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="i-wa" viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></symbol>
  <symbol id="i-bag" viewBox="0 0 24 24"><path d="M7 7V6a5 5 0 0 1 10 0v1h3l-1 15H5L4 7h3zm2 0h6V6a3 3 0 0 0-6 0v1z"/></symbol>
  <symbol id="i-pin" viewBox="0 0 24 24"><path d="M12 1.8a7.6 7.6 0 0 0-7.6 7.6c0 5.6 7.6 12.8 7.6 12.8s7.6-7.2 7.6-12.8A7.6 7.6 0 0 0 12 1.8zm0 10.6a3 3 0 1 1 0-6 3 3 0 0 1 0 6z"/></symbol>
</svg>'''

PAGES = [
    ("fruit-tea-singapore", "Fruit tea"),
    ("cold-pressed-juice-singapore", "Cold-pressed juice"),
    ("corporate-gifts-singapore", "Corporate gifts"),
]

def home_shop():
    """The #shop node from the homepage JSON-LD (single source of truth for hours, address, phone, geo)."""
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
        for n in json.loads(m.group(1)).get("@graph", []):
            if n.get("@id") == SITE + "/#shop":
                return n
    raise SystemExit("homepage #shop node not found")

_H = home_shop()
SHOP = {k: _H[k] for k in ["@type", "@id", "name", "alternateName", "url", "image", "telephone", "email", "address", "geo",
                           "openingHoursSpecification", "servesCuisine", "priceRange", "parentOrganization", "sameAs"] if k in _H}

D = {  # the menu as printed on the homepage (counter prices)
    "oolong": ("Lemon Zest Oolong", "Best seller · canned", "Dahongpao oolong tea · lemon · 500 ml can", "5.30", "oolong", "A finished cup of Lemon Zest Oolong with citrus and mint", "Dahongpao oolong tea with lemon, 500 ml can. Our best seller."),
    "watermelon": ("Watermelon Chill", "Fruit tea · canned", "Jasmine green tea · fresh watermelon · 500 ml can", "5.80", "watermelon", "Watermelon Chill in a clear Born Juicy can with a watermelon slice", "Jasmine green tea with fresh watermelon, 500 ml can."),
    "longan": ("Longan Bloom", "Fruit tea · canned", "Jasmine green tea · whole longans · 500 ml can", "5.80", "longan", "Longan Bloom in a clear Born Juicy can with fresh longans", "Jasmine green tea with whole longans, 500 ml can."),
    "green": ("Green Apple Celery Cooler", "Cold-pressed · poured fresh", "Green apple · cucumber · celery · mint · pressed and poured to order", "4.80", "green", "Green Apple Celery Cooler with green apple, cucumber and celery", "Cold-pressed green apple, cucumber, celery and mint, pressed to order."),
    "orange": ("Orange Carrot Mint Zest", "Cold-pressed · poured fresh", "Orange · carrot · mint · pressed and poured to order", "4.40", "orange", "Orange Carrot Mint Zest with a whole orange, carrot and mint", "Cold-pressed orange, carrot and mint, pressed to order."),
    "pine": ("Pineapple Carrot Celery Medley", "Cold-pressed · poured fresh", "Pineapple · carrot · celery · pressed and poured to order", "4.40", "pine", "Pineapple Carrot Celery Medley with a pineapple ring", "Cold-pressed pineapple, carrot and celery, pressed to order."),
}

def drink(key, i=0):
    name, cat, ing, pr, img, alt, _ = D[key]
    msg = f"Hi Born Juicy! I'd like to order: {name}."
    st = f' style="--i:{i}"' if i else ""
    return f'''<article class="drink rv"{st}>
  <div class="ph"><img src="/media/{img}-640.webp" srcset="/media/{img}-360.webp 360w, /media/{img}-640.webp 640w" sizes="(min-width:900px) 300px, (min-width:600px) 44vw, 88px" width="640" height="640" alt="{esc(alt)}" loading="lazy" decoding="async"></div>
  <div class="tx"><p class="cat">{cat}</p><h3>{name}</h3><p class="ing">{ing}</p></div>
  <p class="pr">S${pr}</p>
  <p class="go"><a href="{wa(msg)}" target="_blank" rel="noopener" aria-label="Order {name} on WhatsApp">WhatsApp</a><a href="{GRAB}" target="_blank" rel="noopener" aria-label="Order {name} on Grab">Grab</a></p>
</article>'''

def menu_ld(url, name, keys):
    return {"@type": "Menu", "@id": url + "#menu", "name": name, "inLanguage": "en-SG", "hasMenuItem": [
        {"@type": "MenuItem", "name": D[k][0], "description": D[k][6],
         "offers": {"@type": "Offer", "price": D[k][3], "priceCurrency": "SGD"}} for k in keys]}

def pic(src, srcset, w, h, alt, cap, n=""):
    return dict(src=src, srcset=srcset, w=w, h=h, alt=alt, cap=cap, n=n)

PIC = {
    "tea1": pic("/media/g-tea1-720.webp", "/media/g-tea1-420.webp 420w, /media/g-tea1-720.webp 720w", 720, 900, "Born Juicy fruit teas in clear cans with fresh green leaves, on white", "Fruit teas in our clear 500 ml cans"),
    "tea2": pic("/media/g-tea2-720.webp", "/media/g-tea2-420.webp 420w, /media/g-tea2-720.webp 720w", 720, 900, "Two Born Juicy cans of fruit tea lying on a bed of green apples", "Fruit you can see in every can"),
    "tea3": pic("/media/g-tea3-708.webp", "/media/g-tea3-420.webp 420w, /media/g-tea3-708.webp 708w", 708, 884, "Lemon Zest Oolong pouring over ice into a clear Born Juicy can", "Lemon Zest Oolong, poured over ice"),
    "coolong": pic("/media/c-oolong-704.webp", "/media/c-oolong-420.webp 420w, /media/c-oolong-704.webp 704w", 704, 1088, "Lemon Zest Oolong pouring into a cup over ice and citrus", "Lemon Zest Oolong · poured fresh"),
    "cgreen": pic("/media/c-green-720.webp", "/media/c-green-420.webp 420w, /media/c-green-720.webp 720w", 720, 900, "Fresh green juice pouring into a Born Juicy bottle", "Green apple, cucumber &amp; celery, pressed"),
    "corange": pic("/media/c-orange-720.webp", "/media/c-orange-420.webp 420w, /media/c-orange-720.webp 720w", 720, 900, "Fresh orange juice over ice in a clear Born Juicy can", "Orange, poured to order"),
    "cbottle": pic("/media/c-bottle-720.webp", "/media/c-bottle-420.webp 420w, /media/c-bottle-720.webp 720w", 720, 900, "A Born Juicy bottle of orange juice lying on whole and cut oranges", "Orange juice, in our bottle"),
    "chia2": pic("/media/g-chia2-720.webp", "/media/g-chia2-420.webp 420w, /media/g-chia2-720.webp 720w", 720, 900, "A chia pudding bowl topped with dragon fruit, green fruit and a drizzle of sauce, seen from above", "Chia pudding, fresh fruit and a drizzle"),
    "lineup": pic("/media/lineup-1260.webp", "/media/lineup-720.webp 720w, /media/lineup-1260.webp 1260w", 1260, 1008, "Three Born Juicy fruit teas in clear cans on a lit stage (3D artwork)", "Three fruit teas in cans · 3D artwork"),
}

def img_tag(p, sizes, eager=False):
    load = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    return f'<img src="{p["src"]}" srcset="{p["srcset"]}" sizes="{sizes}" width="{p["w"]}" height="{p["h"]}" alt="{esc(p["alt"])}"{load}>'

def strip(keys, paper=False):
    lis = "".join(f'<li><figure><div class="ph">{img_tag(PIC[k], "(min-width:900px) 360px, 64vw")}</div><figcaption><b>0{n}</b>{PIC[k]["cap"]}</figcaption></figure></li>' for n, k in enumerate(keys, 1))
    return f'<div class="strip rv" style="--n:{len(keys)}"><ul>{lis}</ul></div>'

def hero_pic(p):
    return (f'<figure class="spot-ph" style="--nat:{p["w"]}px">'
            f'<div class="frame">{img_tag(p, "(min-width:900px) 400px, 78vw", eager=True)}</div>'
            f'<figcaption>{p["cap"]}</figcaption></figure>')

def faq_html(faq):
    return '<div class="faq rv">' + "".join(f'<details><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in faq) + '</div>'

def nav(slug):
    links = ['<a href="/#range">The range</a>']
    for s, name in PAGES:
        cur = ' aria-current="page"' if s == slug else ""
        links.append(f'<a href="/{s}/"{cur}>{name}</a>')
    links.append('<a href="#visit">Visit</a>')
    lh = "\n      ".join(links)
    sh = "\n  ".join(links)
    return f'''<header class="nav" id="nav">
  <div class="nav-in">
    <a class="brand" href="/" aria-label="Born Juicy home"><img src="/assets/bj-logo.svg" width="536" height="150" alt="Born Juicy, always tasty"></a>
    <nav class="links" aria-label="Guides">
      {lh}
    </nav>
    <button class="icon-btn menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="sheet" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M5 8h14M5 12h14M5 16h14"/></svg></button>
    <a class="wa" aria-label="Order on WhatsApp" href="{wa(GEN_WA)}" target="_blank" rel="noopener">{I("wa")}<span>Order<span class="t-long"> on WhatsApp</span></span></a>
  </div>
</header>
<div class="sheet" id="sheet">
  {sh}
  <hr>
  <a class="tel2" href="{wa(GEN_WA)}" target="_blank" rel="noopener">WhatsApp +65 9679 1309</a>
  <a class="tel2" href="{GRAB}" target="_blank" rel="noopener">Order on GrabFood</a>
</div>'''

def related(items):
    cards = "".join(f'<a href="{h}"><b>{t}</b><span>{d}</span></a>' for h, t, d in items)
    return f'''<section class="sec deepband" aria-labelledby="rel-h"><div class="wrap">
  <p class="eyebrow rv">Keep exploring</p>
  <h2 class="h2 rv" id="rel-h" style="--i:1">More from <em>Born Juicy.</em></h2>
  <div class="rel rv" style="--i:2">{cards}</div>
</div></section>'''

def visit(msg):
    return f'''<section class="sec visit" id="visit" aria-labelledby="vis-h"><div class="wrap">
  <div class="panel glass rv">
    <div><p class="eyebrow">Visit &amp; order</p><h2 class="h2" id="vis-h">Drop <em>by.</em></h2></div>
    <div>
      <div class="facts">
        <div class="fact"><h3>Visit</h3><p>68 Geylang Bahru #01-3233, Singapore 330068 · <a href="{MAP}" target="_blank" rel="noopener">Get directions</a></p></div>
        <div class="fact"><h3>Hours</h3><p><span data-closed>Closed 9–27 Dec · back 28 Dec. Usual hours 12:30pm–10:30pm, every day</span><span data-reopen>12:30pm–10:30pm, every day</span></p></div>
        <div class="fact"><h3>WhatsApp or call</h3><p><a href="tel:+6596791309">+65 9679 1309</a></p></div>
        <div class="fact"><h3>Delivery</h3><p>On <a href="{GRAB}" target="_blank" rel="noopener">GrabFood</a> from 2pm</p></div>
      </div>
      <div class="acts" style="margin-top:22px">
        <a class="wa" href="{wa(msg)}" target="_blank" rel="noopener">{I("wa")}Order on WhatsApp</a>
        <a class="ghost" href="{GRAB}" target="_blank" rel="noopener">{I("bag")}Order on GrabFood</a>
      </div>
    </div>
  </div>
</div></section>'''

BRANDS = f'''<section class="brands" aria-labelledby="br-h">
  <div class="wrap">
    <h2 class="eyebrow" id="br-h">Also from Born Juicy</h2>
    <div class="sib glass">
      <div><h3>Flowers by our sister brand Floral Charm</h3><p>Floral Charm is a brand of Born Juicy Pte Ltd: preserved, soap, crochet and ceramic flowers, handmade to order.</p></div>
      <p class="go"><a href="{FC}" target="_blank" rel="noopener">floralcharm.shop</a><a href="https://www.instagram.com/floralcharmsg/" target="_blank" rel="noopener">Instagram @floralcharmsg</a></p>
    </div>
  </div>
</section>'''

def footer():
    fl = "".join(f'<a href="/{s}/">{n}</a>' for s, n in PAGES)
    return f'''<footer>
  <div class="wrap">
    <nav class="fl" aria-label="Guides"><a href="/">Born Juicy home</a>{fl}<a href="{FC}">Sister brand: Floral Charm flowers</a></nav>
    <p class="legal"><span class="co">© 2026 Born Juicy Pte Ltd. Born Juicy and Floral Charm are brands of Born Juicy Pte Ltd.</span><span>All rights reserved. Part of the Born Juicy family on Geylang Bahru: Floral Charm, Pompi Popzi Minimo, Chu Yii</span></p>
    <button class="switch" id="mot" type="button" aria-pressed="true">Motion: on</button>
  </div>
</footer>
<div class="bar" id="bar" aria-hidden="true">
  <div class="bar-in">
    <a class="w" tabindex="-1" href="{wa(GEN_WA)}" target="_blank" rel="noopener">{I("wa")}WhatsApp</a>
    <a tabindex="-1" href="{GRAB}" target="_blank" rel="noopener">{I("bag")}GrabFood</a>
    <a tabindex="-1" href="{MAP}" target="_blank" rel="noopener">{I("pin")}Directions</a>
  </div>
</div>'''

def page(p):
    url = f"{SITE}/{p['slug']}/"
    graph = [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": p["title"], "description": p["desc"], "inLanguage": "en-SG",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#shop"}, "breadcrumb": {"@id": url + "#breadcrumb"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + p["hero"]["src"]}, "dateModified": "2026-12-21"},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Born Juicy", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in p["faq"]]},
        SHOP,
    ] + p.get("extra_ld", [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    chips = "".join(f"<li>{c}</li>" for c in p["chips"])
    return f'''<!doctype html>
<html lang="en-SG">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(p["title"])}</title>
<meta name="description" content="{esc(p["desc"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#060A18">
<meta name="geo.region" content="SG"><meta name="geo.position" content="1.3224248;103.8700395"><meta name="ICBM" content="1.3224248, 103.8700395"><meta name="geo.placename" content="Geylang Bahru, Singapore"><link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Born Juicy">
<meta property="og:locale" content="en_SG">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(p["og_title"])}">
<meta property="og:description" content="{esc(p["desc"])}">
<meta property="og:image" content="{SITE}/media/og-reveal.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Born Juicy: our Lemon Zest Oolong can on a lit stage (3D artwork)">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/media/bj-icon-96.png"><link rel="apple-touch-icon" href="/media/bj-icon-180.png">
<script>(function(r,w){{var c=' js';r.style.setProperty('--d',String(w.devicePixelRatio||1));try{{if(localStorage.getItem('bj4-calm')==='1')c+=' calm'}}catch(e){{}}if(Date.now()>=Date.parse('2026-12-28T00:00:00+08:00'))c+=' reopened';r.className+=c}})(document.documentElement,window)</script>
<link rel="preload" href="/media/cg-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/media/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/bj-pages.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
{SPRITE}
<a class="skip" href="#main">Skip to content</a>
{nav(p["slug"])}
<main id="main">
<section class="phero" aria-labelledby="page-h">
  <div class="wrap">
    <div>
      <ol class="crumbs" aria-label="Breadcrumb"><li><a href="/">Born Juicy</a></li><li aria-current="page">{p["crumb"]}</li></ol>
      <p class="eyebrow" style="margin-top:22px">{p["eyebrow"]}</p>
      <h1 class="h1" id="page-h">{p["h1"]} <em>{p["h1_em"]}</em></h1>
      <p class="lede">{p["lede"]}</p>
      <div class="acts"><a class="wa" href="{wa(p["wa"])}" target="_blank" rel="noopener">{I("wa")}{p["cta"]}</a>{p["ghost"]}</div>
      <ul class="chips">{chips}</ul>
      <p class="note" data-closed role="status"><b>Our Geylang Bahru shop is closed from 9 to&nbsp;27&nbsp;Dec.</b> We reopen on 28&nbsp;Dec<span data-days></span>. See you&nbsp;soon!</p>
    </div>
    {hero_pic(p["hero"])}
  </div>
</section>
{p["body"]}
<section class="sec navy" aria-labelledby="faq-h"><div class="wrap">
  <p class="eyebrow rv">Questions</p>
  <h2 class="h2 rv" id="faq-h" style="--i:1">{p["faq_h"]}</h2>
  {faq_html(p["faq"])}
</div></section>
{related(p["related"])}
{visit(p["wa"])}
{BRANDS}
</main>
{footer()}
<script src="/js/bj-pages.js" defer></script>
</body>
</html>
'''

GHOST_GRAB = f'<a class="ghost" href="{GRAB}" target="_blank" rel="noopener">{I("bag")}Order on GrabFood</a>'
R_TEA = ("/fruit-tea-singapore/", "Fruit tea", "Three fruit teas in 500 ml cans, canned every day.")
R_JUICE = ("/cold-pressed-juice-singapore/", "Cold-pressed juice", "Three juices, pressed and poured to order.")
R_CORP = ("/corporate-gifts-singapore/", "Corporate gifts", "Pantry drops, event drink stations and flowers.")
R_HOME = ("/#range", "The full range", "Fruit teas, juices and chia pudding, with counter prices.")
R_FC = ("https://floralcharm.shop/corporate-flowers-singapore/", "Corporate flowers", "By Floral Charm, our sister brand.")

STEPS_CAN = '''<ol class="steps">
  <li class="rv"><span class="n" aria-hidden="true">01</span><h3>Real fruit</h3><p>Fresh watermelon, whole longans and lemon go into our teas.</p></li>
  <li class="rv" style="--i:1"><span class="n" aria-hidden="true">02</span><h3>Brewed tea</h3><p>Jasmine green tea and Dahongpao oolong, brewed for our fruit teas.</p></li>
  <li class="rv" style="--i:2"><span class="n" aria-hidden="true">03</span><h3>Canned every day</h3><p>Sealed in our own clear 500 ml cans, every day.</p></li>
  <li class="rv" style="--i:3"><span class="n" aria-hidden="true">04</span><h3>Into the fridge</h3><p>Cold in our fridge at the counter, ready to grab.</p></li>
</ol>'''

P = []

P.append(dict(
    slug="fruit-tea-singapore", crumb="Fruit tea",
    title="Fruit Tea Singapore: Cans in Geylang Bahru | Born Juicy",
    og_title="Fruit tea in 500 ml cans · Born Juicy, Geylang Bahru",
    desc="Fruit tea in 500 ml cans, brewed and canned every day in Geylang Bahru: Lemon Zest Oolong S$5.30, Watermelon Chill and Longan Bloom S$5.80.",
    eyebrow="Fruit teas, in cans",
    h1="Fruit tea in Singapore,", h1_em="canned fresh every day.",
    lede="Real fruit and brewed tea, sealed in our own clear 500 ml cans every day at our drink bar in Geylang Bahru. Cold in our fridge, ready to grab.",
    wa="Hi Born Juicy! I'd like to order fruit tea.", cta="Order fruit tea", ghost=GHOST_GRAB,
    chips=["Best seller · Lemon Zest Oolong <b>S$5.30</b>", "500 ml cans", "GrabFood from 2pm"],
    hero=PIC["coolong"],
    body=f'''<section class="sec navy" aria-labelledby="teas-h"><div class="wrap">
  <p class="eyebrow rv">The three fruit teas</p>
  <h2 class="h2 rv" id="teas-h" style="--i:1">Pick <em>your can.</em></h2>
  <p class="lede rv" style="--i:2">Counter prices. Grab prices may differ.</p>
  <div class="drinks">{drink("oolong")}{drink("watermelon",1)}{drink("longan",2)}</div>
</div></section>
<section class="sec paper" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">How a can is made</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">From fruit to fridge, <em>in four steps.</em></h2>
  <p class="lede rv" style="--i:2">Born Juicy is a fresh drink bar in Geylang Bahru. Our fruit teas go into cans every day.</p>
  {STEPS_CAN}
</div></section>
<section class="sec deepband" aria-labelledby="best-h"><div class="wrap split">
  <div><p class="eyebrow rv">Lemon Zest Oolong</p><h2 class="h2 rv" id="best-h" style="--i:1">Our best seller, <em>explained.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Lemon Zest Oolong is <strong>Dahongpao oolong tea and lemon</strong>, canned fresh every day in our clear 500 ml can and poured here over ice. It is the drink our regulars pick the most.</p>
    <p>For something lighter, Watermelon Chill and Longan Bloom are brewed on jasmine green tea, with fresh watermelon or whole longans you can see in the can.</p>
    <p>Pair it with a <a href="/cold-pressed-juice-singapore/">cold-pressed juice</a>, or stock the office fridge with <a href="/corporate-gifts-singapore/">pantry drops</a>.</p>
  </div>
</div>
<div class="wrap">{strip(["tea1", "tea2", "tea3"])}</div>
</section>''',
    faq_h="Fruit tea, <em>answered.</em>",
    faq=[
        ("What is in Lemon Zest Oolong?", "Dahongpao oolong tea and lemon, in a 500 ml can. It is our best seller, S$5.30 at the counter."),
        ("How big are the cans?", "Every fruit tea comes in our own clear 500 ml can, cold in the fridge at the counter."),
        ("Are the fruit teas made fresh?", "Yes. We brew the tea, add real fruit (fresh watermelon, whole longans and lemon) and seal it in cans every day."),
        ("Can I get Born Juicy fruit tea delivered?", "Yes, on GrabFood (Born Juicy Geylang Bahru) from 2pm. Grab prices may differ from counter prices."),
        ("Where is Born Juicy?", "68 Geylang Bahru #01-3233, Singapore 330068, in Kallang. Usual hours are 12:30pm to 10:30pm, every day."),
    ],
    related=[R_JUICE, R_CORP, R_HOME],
    extra_ld=[menu_ld(f"{SITE}/fruit-tea-singapore/", "Born Juicy fruit teas", ["oolong", "watermelon", "longan"])],
))

P.append(dict(
    slug="cold-pressed-juice-singapore", crumb="Cold-pressed juice",
    title="Cold-Pressed Juice Singapore, Geylang Bahru | Born Juicy",
    og_title="Cold-pressed juice, pressed to order · Born Juicy, Geylang Bahru",
    desc="Cold-pressed juice pressed to order at our Geylang Bahru drink bar: Green Apple Celery Cooler S$4.80, Orange Carrot Mint Zest S$4.40 and more.",
    eyebrow="Cold-pressed, poured fresh",
    h1="Cold-pressed juice in Singapore,", h1_em="pressed to order.",
    lede="Fruit and vegetables pressed when you order and poured fresh at our drink bar in Geylang Bahru, Kallang. Three juices, from S$4.40 at the counter.",
    wa="Hi Born Juicy! I'd like to order a cold-pressed juice.", cta="Order a juice", ghost=GHOST_GRAB,
    chips=["From <b>S$4.40</b> at the counter", "Pressed to order", "GrabFood from 2pm"],
    hero=PIC["cgreen"],
    body=f'''<section class="sec navy" aria-labelledby="juices-h"><div class="wrap">
  <p class="eyebrow rv">The three juices</p>
  <h2 class="h2 rv" id="juices-h" style="--i:1">Cold-pressed, <em>poured fresh.</em></h2>
  <p class="lede rv" style="--i:2">Counter prices. Grab prices may differ.</p>
  <div class="drinks">{drink("green")}{drink("orange",1)}{drink("pine",2)}</div>
</div></section>
<section class="sec paper" aria-labelledby="pressed-h"><div class="wrap split">
  <div><p class="eyebrow rv">Pressed when you order</p><h2 class="h2 rv" id="pressed-h" style="--i:1">Made for <em>the one who ordered it.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Our juices are cold-pressed and poured fresh, so each cup is pressed when you order it. <strong>Green Apple Celery Cooler</strong> is green apple, cucumber, celery and mint. <strong>Orange Carrot Mint Zest</strong> is orange, carrot and mint. <strong>Pineapple Carrot Celery Medley</strong> is pineapple, carrot and celery.</p>
    <p>Hungry too? Our chia pudding is creamy coconut chia with fresh fruit and maple, from S$8.80. Ask us what's in today.</p>
    <p>Prefer tea? See our <a href="/fruit-tea-singapore/">fruit teas in 500 ml cans</a>.</p>
  </div>
</div>
<div class="wrap">{strip(["corange", "cbottle", "chia2"])}</div>
</section>''',
    faq_h="Cold-pressed juice, <em>answered.</em>",
    faq=[
        ("What does pressed to order mean at Born Juicy?", "We press and pour each juice when you order it, at our drink bar in Geylang Bahru."),
        ("Which cold-pressed juices do you make?", "Three: Green Apple Celery Cooler (green apple, cucumber, celery and mint), Orange Carrot Mint Zest (orange, carrot and mint) and Pineapple Carrot Celery Medley (pineapple, carrot and celery)."),
        ("How much is a cold-pressed juice?", "S$4.80 for Green Apple Celery Cooler and S$4.40 for the other two, at the counter. Grab prices may differ."),
        ("Can I get cold-pressed juice delivered?", "Yes, on GrabFood (Born Juicy Geylang Bahru) from 2pm."),
        ("Can our office order juice?", "Yes. Our office pantry drops bring fresh-canned fruit teas and juices for the office fridge, mixed to your team, weekly or monthly."),
    ],
    related=[R_TEA, R_CORP, R_HOME],
    extra_ld=[menu_ld(f"{SITE}/cold-pressed-juice-singapore/", "Born Juicy cold-pressed juices", ["green", "orange", "pine"])],
))

P.append(dict(
    slug="corporate-gifts-singapore", crumb="Corporate gifts",
    title="Corporate Gifts Singapore: Drinks & Flowers | Born Juicy",
    og_title="Corporate gifts in Singapore: drinks and flowers · Born Juicy",
    desc="Corporate gifts from Geylang Bahru, Singapore: canned fruit tea and cold-pressed juice for offices and events, plus flowers by sister brand Floral Charm.",
    eyebrow="Events, offices and gifts",
    h1="Corporate gifts in Singapore,", h1_em="drinks and flowers.",
    lede="Fresh-canned fruit teas and juices for the office fridge and your events, and handmade flower gifts from Floral Charm, our sister brand.",
    wa="Hi Born Juicy! I'd like to ask about events, office drops or gifts.", cta="Ask about corporate gifts",
    ghost='<a class="ghost" href="/#gifts">Events on our homepage</a>',
    chips=["Office pantry drops", "Event drink stations", "Flowers by Floral Charm"],
    hero=PIC["tea1"],
    body=f'''<section class="sec navy" aria-labelledby="do-h"><div class="wrap">
  <p class="eyebrow rv">What we do for companies</p>
  <h2 class="h2 rv" id="do-h" style="--i:1">Drinks for the office, <em>made fresh.</em></h2>
  <div class="trio">
    <article class="tri glass rv"><span class="n" aria-hidden="true">01</span><h3>Office pantry drops</h3><p>Fresh-canned fruit teas and juices for the office fridge, mixed to your team, weekly or monthly.</p></article>
    <article class="tri glass rv" style="--i:1"><span class="n" aria-hidden="true">02</span><h3>Event drink stations</h3><p>Drink stations for town halls, D&amp;Ds, launches and family days. Self-serve or staffed, priced per headcount. We set up, pour and clear.</p></article>
    <article class="tri glass rv" style="--i:2"><span class="n" aria-hidden="true">03</span><h3>Gift boxes with flowers</h3><p>Handmade soap and preserved-flower gift boxes from Floral Charm, Born Juicy's own floral brand. Ask us what's on.</p></article>
  </div>
  <div class="fcband rv">
    <div>
      <p class="eyebrow">Flowers by our sister brand</p>
      <h2 class="h2">Floral Charm, <em>for the flowers.</em></h2>
      <div class="prose" style="margin-top:18px">
        <p>Floral Charm is a brand of Born Juicy Pte Ltd, at the same Geylang Bahru address. It makes preserved, soap, crochet and ceramic flowers by hand. For companies it makes reception flowers, event displays and client or team gifts, and quotes within 1 working day.</p>
        <p><a href="https://floralcharm.shop/corporate-flowers-singapore/">Floral Charm corporate flowers</a> · <a href="{FC}">floralcharm.shop</a></p>
      </div>
    </div>
    <div class="fcpics">
      <figure><img src="/media/fc-pink-roses-720.webp" width="720" height="900" alt="Floral Charm dusty-pink roses in a black wrap laced with pink satin ribbon" loading="lazy" decoding="async"></figure>
      <figure><img src="/media/fc-rose-dome-540.webp" width="540" height="675" alt="A Floral Charm round dome of red roses in white ruffled wrap with a cream satin bow" loading="lazy" decoding="async"></figure>
      <p class="fccap">Made in the Floral Charm studio</p>
    </div>
  </div>
</div></section>
<section class="sec paper" aria-labelledby="fridge-h"><div class="wrap split">
  <div><p class="eyebrow rv">What goes in the fridge</p><h2 class="h2 rv" id="fridge-h" style="--i:1">Three fruit teas, <em>three juices.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Our fruit teas are brewed with real fruit and sealed in our own clear 500 ml cans every day: <strong>Lemon Zest Oolong</strong>, our best seller, plus Watermelon Chill and Longan Bloom.</p>
    <p>Our cold-pressed juices are Green Apple Celery Cooler, Orange Carrot Mint Zest and Pineapple Carrot Celery Medley.</p>
    <p>See the <a href="/fruit-tea-singapore/">fruit teas</a> and the <a href="/cold-pressed-juice-singapore/">cold-pressed juices</a>.</p>
  </div>
</div>
<div class="wrap">{strip(["tea2", "corange", "lineup"])}</div>
</section>''',
    faq_h="Corporate gifts, <em>answered.</em>",
    faq=[
        ("Can you stock our office fridge every week?", "Yes. Office pantry drops bring fresh-canned fruit teas and juices for the office fridge, mixed to your team, weekly or monthly."),
        ("How are event drink stations priced?", "Per headcount. Stations are self-serve or staffed, and we set up, pour and clear."),
        ("Which events do you cater drinks for?", "Town halls, D&amp;Ds, launches and family days."),
        ("Can we add flowers to a corporate gift?", "Yes, through Floral Charm, our sister brand and a brand of Born Juicy Pte Ltd: handmade soap and preserved-flower gift boxes. Ask us what's on."),
        ("How do we get a quote?", "WhatsApp us with your headcount, date and what you need. For flowers only, Floral Charm quotes within 1 working day."),
    ],
    related=[R_TEA, R_JUICE, R_FC],
    extra_ld=[
        {"@type": "Service", "@id": f"{SITE}/corporate-gifts-singapore/#service", "name": "Corporate drinks and gifts",
         "serviceType": "Office pantry drops and event drink stations", "provider": {"@id": SITE + "/#shop"},
         "areaServed": {"@type": "Country", "name": "Singapore"},
         "description": "Fresh-canned fruit teas and juices for office fridges, weekly or monthly; drink stations for town halls, D&Ds, launches and family days, priced per headcount; flower gift boxes from Floral Charm."},
        {"@type": "Organization", "@id": f"{SITE}/#company", "name": "Born Juicy Pte Ltd", "url": SITE + "/",
         "brand": [{"@type": "Brand", "name": "Born Juicy", "url": SITE + "/"}, {"@type": "Brand", "name": "Floral Charm", "url": FC}]},
    ],
))

for p in P:
    os.makedirs(os.path.join(ROOT, p["slug"]), exist_ok=True)
    with open(os.path.join(ROOT, p["slug"], "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(p))
    print("wrote", p["slug"])
