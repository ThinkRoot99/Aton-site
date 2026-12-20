#!/usr/bin/env python3
"""Site-ul Aton, în engleză (rădăcina) și română (lang/ro/): antetul și subsolul comune, plus textul fiecărei
pagini, din tools/continut/. Folosire: python3 tools/pagini.py"""
import glob
import hashlib
import html
import json
import os
import re
import sys
from datetime import date

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(SITE, "tools", "continut")
sys.path.insert(0, os.path.join(SITE, "tools"))
from note import NOTE  # noqa: E402

SITE_URL = "https://aton.thinkopen.ro"
EMAIL = "contact@thinkopen.ro"
# Versiunea publicată (de schimbat la fiecare versiune nouă) și adresele pachetelor.
VERSION = "2.0.0"
REPO = "https://github.com/ThinkRoot99/Aton"
RELEASES = f"{REPO}/releases/latest"
APPIMAGE = f"{REPO}/releases/download/v{VERSION}/Aton-{VERSION}-x86_64.AppImage"
FLATPAKREF = "https://flatpak.thinkopen.ro/io.github.ThinkRoot99.Aton.flatpakref"

PAGES = {
    "home": ("index.html", "lang/ro/index.html"),
    "docs": ("docs.html", "lang/ro/documentatie.html"),
    "news": ("news.html", "lang/ro/stiri.html"),
    "privacy": ("privacy.html", "lang/ro/confidentialitate.html"),
}
FEEDS = {"en": "news.xml", "ro": "lang/ro/stiri.xml"}
NAV = {"en": [("docs", "Docs"), ("news", "News")], "ro": [("docs", "Documentație"), ("news", "Știri")]}
TEXTE = {
    "home": {"en": ("Aton: quick notes, easy to write and easy to find", "Notes for Linux that save themselves, letter by letter, and that you find again in a moment, even if you leave out the accents. Plain Markdown files, free, no account needed."),
             "ro": ("Aton: notițe rapide, scrise și găsite ușor", "Notițe pentru Linux care se salvează singure, literă cu literă, și pe care le regăsești într-o clipă, chiar dacă scrii fără diacritice. Fișiere Markdown simple, gratuit și fără cont.")},
    "docs": {"en": ("Documentation · Aton", "How to install Aton, how to write and find your notes, and everything you can do with the keyboard or the mouse."),
             "ro": ("Documentație · Aton", "Cum instalezi Aton, cum îți scrii și îți regăsești notițele, plus tot ce poți face de la tastatură sau cu mouse-ul.")},
    "news": {"en": ("News · Aton", "New versions of Aton, quick notes for Linux, and what each one brings."),
             "ro": ("Știri · Aton", "Versiunile noi ale aplicației Aton, pentru notițe rapide pe Linux, și ce aduce fiecare.")},
    "privacy": {"en": ("Privacy · Aton", "Aton does not collect anything about you, and this website does not track you."),
                "ro": ("Confidențialitate · Aton", "Aton nu adună nimic despre tine, iar site-ul acesta nu te urmărește.")},
}
LUNI = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"]


def stiri():
    """Știrile, cele mai noi primele: (data, slug, {limba: (titlu, rezumat, corp)})."""
    out = {}
    for f in sorted(glob.glob(os.path.join(C, "stiri", "*.html"))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.(en|ro)\.html$", os.path.basename(f))
        text = open(f, encoding="utf-8").read()
        titlu = re.search(r"<!-- titlu: (.*?) -->", text).group(1)
        rezumat = re.search(r"<!-- rezumat: (.*?) -->", text).group(1)
        corp = re.sub(r"<!-- (titlu|rezumat): .*? -->\n?", "", text)
        out.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = (titlu, rezumat, corp)
    return [(d, s, v) for (d, s), v in sorted(out.items(), reverse=True)]


STIRI = stiri()
for d, s, _ in STIRI:
    PAGES["stire:" + s] = (f"news/{s}.html", f"lang/ro/stiri/{s}.html")


def rel(frm, to):
    r = os.path.relpath(os.path.join(SITE, to), os.path.dirname(os.path.join(SITE, frm)))
    return r[: -len("index.html")] or "./" if r.endswith("index.html") else r


def root(frm):
    """Calea relativă de la pagină la rădăcina site-ului („”, „../”, „../../”)."""
    n = frm.count("/")
    return "../" * n


def url_of(path):
    return f"{SITE_URL}/{path[: -len('index.html')] if path.endswith('index.html') else path}"


def amprenta(path):
    with open(os.path.join(SITE, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def data_frumoasa(d, lang):
    y, m, z = map(int, d.split("-"))
    return f"{z} {LUNI[m - 1]} {y}" if lang == "ro" else date(y, m, z).strftime("%-d %B %Y")


def completeaza(text, lang, me):
    A = root(me)
    n = 0 if lang == "en" else 1
    text = re.sub(r"\{L:([a-z:0-9-]+)\}", lambda m: rel(me, PAGES[m.group(1)][n]), text)
    for k, v in {"{A}": A, "{VER}": VERSION, "{APPIMAGE}": APPIMAGE, "{FLATPAKREF}": FLATPAKREF,
                 "{RELEASES}": RELEASES, "{REPO}": REPO, "{EMAIL}": EMAIL}.items():
        text = text.replace(k, v)
    return text


def head(lang, key, title, description, articol=None):
    n, m = (0, 1) if lang == "en" else (1, 0)
    me, other = PAGES[key][n], PAGES[key][m]
    A = root(me)
    ld = ""
    if articol:
        # o știre: articol de blog, cu data, prima imagine din text și cine îl publică
        d, titlu, corp = articol
        poza = re.search(r'<img src="\{A\}([^"]+)"', corp)
        ld = '\n<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "BlogPosting", "headline": titlu, "description": description,
            "datePublished": d, "url": url_of(me), "mainEntityOfPage": url_of(me),
            "image": f"{SITE_URL}/{poza.group(1)}" if poza else f"{SITE_URL}/assets/img/og-{lang}.jpg", "inLanguage": lang,
            "author": {"@type": "Organization", "name": "ThinkOpen", "url": "https://thinkopen.ro/"},
            "publisher": {"@type": "Organization", "name": "ThinkOpen", "url": "https://thinkopen.ro/"},
            "about": {"@type": "SoftwareApplication", "name": "Aton", "url": SITE_URL + "/"},
        }, ensure_ascii=False) + "</script>"
    if key == "home":
        ld = '\n<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Aton",
            "operatingSystem": "Linux", "applicationCategory": "ProductivityApplication", "description": description,
            "url": url_of(me), "image": f"{SITE_URL}/assets/img/og-{lang}.jpg", "softwareVersion": VERSION,
            "license": "https://www.gnu.org/licenses/gpl-3.0.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        }, ensure_ascii=False) + "</script>"
    en, ro = (me, other) if lang == "en" else (other, me)
    acasa = ' data-acasa-en' if key == "home" and lang == "en" else ""
    return f'''<!DOCTYPE html>
<html lang="{lang}"{acasa}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url_of(me)}">
<link rel="alternate" hreflang="en" href="{url_of(en)}">
<link rel="alternate" hreflang="ro" href="{url_of(ro)}">
<link rel="alternate" hreflang="x-default" href="{url_of(en)}">
<link rel="alternate" type="application/rss+xml" title="{"Aton news" if lang == "en" else "Știri Aton"}" href="{rel(me, FEEDS[lang])}">
<link rel="icon" href="{A}assets/img/aton.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{A}assets/img/apple-touch-icon.png">
<meta name="theme-color" content="#f7f3ea" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141b25" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Aton">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url_of(me)}">
<meta property="og:image" content="{SITE_URL}/assets/img/og-{lang}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{"en_GB" if lang == "en" else "ro_RO"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{A}assets/fonts/rs-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}assets/css/style.css?v={amprenta("assets/css/style.css")}">
<script src="{A}assets/js/inceput.js?v={amprenta("assets/js/inceput.js")}"></script>
<script src="{A}assets/js/main.js?v={amprenta("assets/js/main.js")}" defer></script>{ld}
</head>'''


def text_simplu(h):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(p|li|td|tr|pre|h[1-6])>", " ", h))).split())


def note_pagina(corp):
    """Notițele din lista din stânga: secțiunile cu data-titlu (prima pagină) sau titlurile h2 cu id (restul)."""
    out = []
    for m in re.finditer(r'<section id="([^"]+)" data-titlu="([^"]+)" data-rezumat="([^"]*)"( data-fixata)?', corp):
        out.append((m.group(1), m.group(2), m.group(3), bool(m.group(4))))
    if out:
        return out
    for m in re.finditer(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>(.*?)(?=<h2 |\Z)', corp, re.S):
        out.append((m.group(1), text_simplu(m.group(2)), text_simplu(m.group(3))[:110], False))
    return out


def lista(lang, key, corp):
    """Coloana din stânga, ca lista de notițe din Aton: logo, limba, căutarea pe pagină și notițele paginii."""
    n, m = (0, 1) if lang == "en" else (1, 0)
    me = PAGES[key][n]
    alta = rel(me, PAGES[key][m]) + ("?lang=en" if lang == "ro" else "")
    limba = ("ro", "Română") if lang == "en" else ("en", "English")
    note = note_pagina(corp)
    if not note:
        # o pagină fără capitole (lista de știri): paginile site-ului
        note = [("@" + k, t, d, False) for k, (t, d) in {
            "home": (("Home", "Acasă")[n], TEXTE["home"][lang][1]),
            "docs": (("Documentation", "Documentație")[n], TEXTE["docs"][lang][1]),
            "privacy": (("Privacy", "Confidențialitate")[n], TEXTE["privacy"][lang][1]),
        }.items()]
    li = []
    for i, (id_, titlu, rez, fix) in enumerate(note):
        href = rel(me, PAGES[id_[1:]][n]) if id_.startswith("@") else "#" + id_
        pin = '<svg class="pin" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 1h6l-1 5 3 3v1H9v5l-1 1-1-1v-5H3V9l3-3z" fill="currentColor"/></svg>' if fix else ""
        li.append(f'<a href="{href}" data-tinta="{"" if id_.startswith("@") else id_}"><b>{pin}{html.escape(titlu)}</b><small>{html.escape(rez)}</small></a>')
    cauta = ("Search this page", "Caută pe pagină")[n]
    pagini = ("On this page", "Pe această pagină")[n]
    gol = ("Nothing found on this page.", "Nu s-a găsit nimic pe pagina aceasta.")[n]
    return f'''<aside class="lista">
  <div class="cap-l">
    <a class="logo" href="{rel(me, PAGES["home"][n])}"><img src="{root(me)}assets/img/aton.svg" alt="" width="30" height="30">Aton</a>
    <a class="limba" href="{alta}" hreflang="{limba[0]}" lang="{limba[0]}">{limba[1]}</a>
  </div>
  <label class="cauta-l"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.6-4.6"/></svg><input id="cauta-site" type="search" placeholder="{cauta}" aria-label="{cauta}" autocomplete="off" spellcheck="false"><kbd aria-hidden="true">/</kbd></label>
  <nav class="note-l" aria-label="{pagini}">
    {"".join(li)}
    <p class="gol-l" hidden>{gol}</p>
  </nav>
</aside>'''


def bara(lang, key):
    """Bara de sus a paginii din dreapta: legăturile site-ului și Instalează."""
    n = 0 if lang == "en" else 1
    me = PAGES[key][n]
    sectiune = "news" if key.startswith("stire:") else key
    links = "".join(f'<a href="{rel(me, PAGES[k][n])}"{" aria-current=\"page\"" if k == sectiune else ""}>{name}</a>' for k, name in [("home", ("Home", "Acasă")[n])] + NAV[lang])
    instal = ("#install", "Install") if lang == "en" else ("#instalare", "Instalează")
    return f'''<header class="bara-d">
    <nav aria-label="{"Main" if lang == "en" else "Principal"}">{links}</nav>
    <a class="pastila" href="{"" if key == "home" else rel(me, PAGES["home"][n])}{instal[0]}">{instal[1]}</a>
    <span class="progres" aria-hidden="true"></span>
  </header>'''


def footer(lang, key):
    n = 0 if lang == "en" else 1
    me = PAGES[key][n]
    if lang == "en":
        links = [(rel(me, PAGES["docs"][0]), "Docs"), (rel(me, PAGES["news"][0]), "News"), (f"mailto:{EMAIL}", "Contact"),
                 (rel(me, PAGES["privacy"][0]), "Privacy"), (REPO, "Source code"), (rel(me, FEEDS["en"]), "RSS")]
        proiect, legal = "A <a href=\"https://thinkopen.ro/\">ThinkOpen</a> project.", "Aton is free software, released under the GPL-3.0-or-later licence."
    else:
        links = [(rel(me, PAGES["docs"][1]), "Documentație"), (rel(me, PAGES["news"][1]), "Știri"), (f"mailto:{EMAIL}", "Contact"),
                 (rel(me, PAGES["privacy"][1]), "Confidențialitate"), (REPO, "Codul sursă"), (rel(me, FEEDS["ro"]), "RSS")]
        proiect, legal = "Un proiect <a href=\"https://thinkopen.ro/\">ThinkOpen</a>.", "Aton este un program liber, sub licența GPL-3.0-or-later."
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return f'''<footer>
    <nav aria-label="{"Footer" if lang == "en" else "Subsol"}">{nav}</nav>
    <p>Copyleft <span class="copyleft" aria-hidden="true">©</span> 2026 · Aton · {proiect}</p>
    <p>{legal}</p>
  </footer>'''


def ultima_schimbare(path):
    """Ziua în care s-a schimbat ultima dată pagina: din git; azi, dacă are schimbări încă nesalvate."""
    import subprocess
    git = lambda *a: subprocess.run(["git", "-C", SITE, *a], capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "--", path):
        return date.today().isoformat()
    return git("log", "-1", "--format=%cs", "--", path) or date.today().isoformat()


def scrie(path, text):
    full = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def pagina(lang, key, corp, title, description, lata=False, articol=None):
    me = PAGES[key][0 if lang == "en" else 1]
    corp = completeaza(corp, lang, me)
    sari = "Skip to content" if lang == "en" else "Sari la conținut"
    clasa = "hartie acasa" if lata else "hartie"
    scrie(me, "\n".join([head(lang, key, title, description, articol), "<body>", f'<a class="sari" href="#continut">{sari}</a>',
                         '<div class="aplicatie">', completeaza(lista(lang, key, corp), lang, me), '<div class="dreapta">', bara(lang, key),
                         f'  <main id="continut" class="{clasa}">\n{corp}\n  </main>', footer(lang, key), "</div>", "</div>", "</body>", "</html>", ""]))


def citeste(nume):
    return open(os.path.join(C, nume), encoding="utf-8").read()


def ultimele(lang):
    """Ultimele trei știri, pe prima pagină: versiunea, titlul, data și rezumatul."""
    n = 0 if lang == "en" else 1
    out = []
    for i, (d, s, v) in enumerate([x for x in STIRI if lang in x[2]][:3]):
        titlu, rezumat, _ = v[lang]
        m = re.match(r"Aton ([\d.]+): (.*)", titlu)
        ver, tit = (m.group(1), m.group(2)[:1].upper() + m.group(2)[1:]) if m else ("", titlu)
        cand = data_frumoasa(d, lang) + (" · " + ("latest", "cea mai nouă")[n] if i == 0 else "")
        out.append(f'''      <a class="stire" href="{{L:stire:{s}}}"><span class="ver">{ver}</span><span class="tit">{tit}</span><span class="cand">{cand}</span><span class="rez">{rezumat}</span></a>''')
    return "\n".join(out)


def demo(lang):
    """Fereastra de încercat de pe prima pagină: notițele inventate, cu textul lor Markdown în <template>."""
    ro = lang == "ro"
    note = sorted(NOTE[lang], key=lambda n: not n[2])
    li = []
    for i, (titlu, text, fixata) in enumerate(note):
        corp = " ".join(text.split("\n")[1:])
        corp = re.sub(r"[#*`>~]|\[[ x]\]|(^|\s)-\s", " ", corp)
        corp = " ".join(corp.split())
        pin = '<span class="pin" aria-hidden="true">●</span>' if fixata else ""
        li.append(f'      <li data-id="{i}"{" data-fixata" if fixata else ""}><button type="button" aria-current="{"true" if i == 0 else "false"}"><b>{pin}{html.escape(titlu)}</b><small>{html.escape(corp[:90])}</small></button><template>{html.escape(text, quote=False)}</template></li>')
    gol = "Nicio notiță cu toate cuvintele acestea." if ro else "No note has all these words."
    cauta = ("Caută", "Search")[not ro]
    eticheta = ("Caută în notițele de încercat", "Search the sample notes")[not ro]
    return f'''<div class="demo" id="demo" data-cauta="{"scortisoara" if ro else "cinnamon"}">
    <div class="bara-l">
      <label class="camp"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.6-4.6"/></svg><input type="search" placeholder="{cauta}" aria-label="{eticheta}" autocomplete="off" spellcheck="false"></label>
      <ul class="note" aria-label="{("Notițele", "Notes")[not ro]}">
{chr(10).join(li)}
      <li class="gol" hidden>{gol}</li>
      </ul>
    </div>
    <div class="text" tabindex="0" aria-label="{("Notița deschisă", "The open note")[not ro]}">{html.escape(note[0][1], quote=False)}</div>
  </div>'''


def main():
    for lang in ("en", "ro"):
        pagina(lang, "home", citeste(f"home.{lang}.html").replace("{STIRI}", ultimele(lang)).replace("{DEMO}", demo(lang)), *TEXTE["home"][lang], lata=True)
        pagina(lang, "docs", citeste(f"docs.{lang}.html"), *TEXTE["docs"][lang])
        pagina(lang, "privacy", citeste(f"privacy.{lang}.html"), *TEXTE["privacy"][lang])
        # știrile: lista și câte o pagină
        n = 0 if lang == "en" else 1
        items = []
        for d, s, v in STIRI:
            if lang not in v:
                continue
            titlu, rezumat, corp = v[lang]
            key = "stire:" + s
            inapoi = ("← All news", "← Toate știrile")[n]
            sus = f'<p><a class="inapoi" href="{{L:news}}">{inapoi}</a></p>\n<p class="data"><time datetime="{d}">{data_frumoasa(d, lang)}</time></p>\n<h1>{titlu}</h1>\n'
            pagina(lang, key, sus + corp, f"{titlu} · Aton", rezumat, articol=(d, titlu, corp))
            items.append((d, s, titlu, rezumat))
        lista = "\n".join(f'<li><time datetime="{d}">{data_frumoasa(d, lang)}</time><a href="{{L:stire:{s}}}">{t}</a><p>{r}</p></li>' for d, s, t, r in items)
        h = ("News", "Știri")[n]
        lead = ("New versions of Aton and what each one brings.", "Versiunile noi ale aplicației Aton și ce aduce fiecare.")[n]
        pagina(lang, "news", f'<h1>{h}</h1>\n<p class="lead">{lead}</p>\n<ul class="stiri">\n{lista}\n</ul>', *TEXTE["news"][lang])
        # RSS
        rss = "".join(f"""
  <item><title>{html.escape(t)}</title><link>{url_of(PAGES["stire:" + s][n])}</link><guid>{url_of(PAGES["stire:" + s][n])}</guid>
    <pubDate>{date.fromisoformat(d).strftime("%a, %d %b %Y")} 08:00:00 +0200</pubDate><description>{html.escape(r)}</description></item>""" for d, s, t, r in items)
        scrie(FEEDS[lang], f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>{("Aton news", "Știri Aton")[n]}</title><link>{url_of(PAGES["news"][n])}</link>
  <description>{lead}</description><language>{("en", "ro")[n]}</language>{rss}
</channel></rss>
''')
    # 404, robots, sitemap, .htaccess
    scrie("404.html", head("en", "home", "Page not found · Aton", "This page does not exist.").replace(" data-acasa-en", "").replace('href="assets', 'href="/assets').replace('src="assets', 'src="/assets')
          + '\n<body class="b404">\n<main id="continut" class="hartie nota-404">'
          + '<a class="logo" href="/"><img src="/assets/img/aton.svg" alt="" width="30" height="30">Aton</a>'
          + '<p class="cod-404" aria-hidden="true">404</p>'
          + '<h1>This note does not exist.</h1><p class="lead">It may have moved, or the address has a typo. All the other notes are where they should be.</p>'
          + '<div class="actiuni"><a class="buton" href="/">Home page</a><a class="buton al2" href="/docs.html">Documentation</a></div>'
          + '<hr class="nota-sep">'
          + '<h2 lang="ro">Notița aceasta nu există.</h2><p lang="ro">Poate s-a mutat sau adresa are o greșeală. Toate celelalte notițe sunt la locul lor.</p>'
          + '<div class="actiuni" lang="ro"><a class="buton mic" href="/lang/ro/">Prima pagină</a><a class="buton mic al2" href="/lang/ro/documentatie.html">Documentația</a></div>'
          + '</main>\n</body>\n</html>\n')
    scrie("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    # harta site-ului: fiecare pagină cu ziua ultimei schimbări și perechea ei în cealaltă limbă
    urls = "".join(f"\n  <url><loc>{url_of(p)}</loc><lastmod>{ultima_schimbare(p)}</lastmod>"
                   + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url_of(q)}"/>' for l, q in zip(("en", "ro"), PAGES[k]))
                   + "</url>" for k in PAGES for p in PAGES[k])
    scrie("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')
    scrie(".htaccess", """# Site-ul Aton: fișiere statice.
ErrorDocument 404 /404.html
Options -Indexes
AddType image/webp .webp
AddType font/woff2 .woff2
AddType application/rss+xml .xml
# HTTPS și fără „www.”
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{HTTPS} off [OR]
  RewriteCond %{HTTP_HOST} ^www\\. [NC]
  RewriteRule ^ https://aton.thinkopen.ro%{REQUEST_URI} [L,R=301]
</IfModule>
<IfModule mod_headers.c>
  Header set X-Content-Type-Options "nosniff"
  Header set Referrer-Policy "strict-origin-when-cross-origin"
  Header set Content-Security-Policy "default-src 'self'; img-src 'self' data:; script-src 'self'; style-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'"
  # foaia de stil și scriptul au amprenta în adresă (?v=…), deci pot sta mult în browser; imaginile, o săptămână
  <FilesMatch "\\.(css|js|woff2)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
  <FilesMatch "\\.(webp|png|jpg|svg)$">
    Header set Cache-Control "public, max-age=604800"
  </FilesMatch>
</IfModule>
""")
    print("Gata:", sum(len(v) for v in PAGES.values()), "pagini, versiunea", VERSION)


main()
