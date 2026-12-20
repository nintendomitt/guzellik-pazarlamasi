#!/usr/bin/env python3
"""Güzellik Pazarlaması blogu: _blog/yazilar/*.md dosyalarından yayın tarihi gelmiş yazıları
blog/<slug>/index.html sayfalarına çevirir; blog/index.html, sitemap.xml ve robots.txt'yi yeniden yazar.

Yalnız standart kütüphane. GitHub Action her sabah çalıştırır (.github/workflows/blog.yml);
yerelde de çalışır:  python3 _blog/yayinla.py   (--hepsi: tarihi gelmemişleri de basar, önizleme için)

Yazı dosyası biçimi (_blog/yazilar/<slug>.md):
    ---
    baslik: Müşteri azaldığında indirim yapmalı mıyım?
    aciklama: Arama sonucunda görünen 140–160 harflik açıklama.
    tarih: 2026-12-13
    anahtar: güzellik salonu indirim
    ---
    Giriş paragrafı...
    ## Ara başlık
    ...
    ## Sık sorulan sorular
    ### Soru?
    Cevap.
Markdown: ## ve ### başlık, - madde, 1. numaralı madde, > örnek mesaj kutusu, | tablo |,
**kalın**, *italik*, [bağlantı](adres). Satır başında [[plan]] yazılan yere plan kutusu girer;
yazmazsan kutu "Sık sorulan sorular"dan hemen önce kendiliğinden girer.
"""
import datetime as dt
import html
import json
import os
import re
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAZILAR = os.path.join(KOK, "_blog", "yazilar")
SITE = "https://guzellikpazarlamasi.com"
MARKA = "Güzellik Pazarlaması"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
SSS_BASLIK = "sık sorulan sorular"


def bugun():
    # Türkiye yıl boyu UTC+3
    return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).date()


def tr_tarih(d):
    return f"{d.day} {AYLAR[d.month - 1]} {d.year}"


def kisa_ad(s):
    t = s.lower().translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:70].rstrip("-")


def satir_ici(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}"'
               + (' rel="noopener"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def duz(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"\*+", "", s).strip()


PLAN_KUTUSU = """<aside class="plan-kutu">
  <div class="etiket">Ücretsiz 30 günlük plan</div>
  <p class="plan-baslik">Bu işi tek başınıza çözmek zorunda değilsiniz.</p>
  <p>Salon, estetik merkezi ve klinik sahipleri için gün gün yazılmış planı e-postanıza gönderelim: paket ve fiyat, Instagram vitrini, randevu getiren mesajlar, eski müşteriyi geri çağırma.</p>
  <a class="buton" href="/#kayit"><span class="nokta"></span>Planı ÜCRETSİZ Al</a>
</aside>"""


def markdown(metin):
    """Gövde HTML'i, içindekiler (h2 listesi) ve SSS çiftleri döner."""
    bloklar = re.split(r"\n\s*\n", metin.strip())
    cikti, basliklar, sss = [], [], []
    sss_icinde, son_soru, plan_kondu = False, None, False
    for b in bloklar:
        b = b.strip("\n")
        satirlar = b.split("\n")
        ilk = satirlar[0]
        if ilk.strip() == "[[plan]]":
            cikti.append(PLAN_KUTUSU)
            plan_kondu = True
            continue
        if ilk.startswith("## "):
            ad = ilk[3:].strip()
            if ad.lower() == SSS_BASLIK and not plan_kondu:
                cikti.append(PLAN_KUTUSU)
                plan_kondu = True
            sss_icinde = ad.lower() == SSS_BASLIK
            kimlik = kisa_ad(duz(ad))
            basliklar.append((kimlik, duz(ad)))
            cikti.append(f'<h2 id="{kimlik}">{satir_ici(ad)}</h2>')
            satirlar = satirlar[1:]
            if not satirlar:
                continue
            b = "\n".join(satirlar)
            ilk = satirlar[0]
        if ilk.startswith("### "):
            ad = ilk[4:].strip()
            cikti.append(f"<h3>{satir_ici(ad)}</h3>")
            if sss_icinde:
                son_soru = [duz(ad), []]
                sss.append(son_soru)
            satirlar = satirlar[1:]
            if not satirlar:
                continue
            ilk = satirlar[0]
        if all(re.match(r"^\s*[-•] ", s) for s in satirlar):
            li = "".join(f"<li>{satir_ici(re.sub(r'^\s*[-•] ', '', s))}</li>" for s in satirlar)
            cikti.append(f"<ul>{li}</ul>")
            parca = "; ".join(duz(re.sub(r'^\s*[-•] ', '', s)) for s in satirlar)
        elif all(re.match(r"^\s*\d+[.)] ", s) for s in satirlar):
            li = "".join(f"<li>{satir_ici(re.sub(r'^\s*\d+[.)] ', '', s))}</li>" for s in satirlar)
            cikti.append(f"<ol>{li}</ol>")
            parca = "; ".join(duz(re.sub(r'^\s*\d+[.)] ', '', s)) for s in satirlar)
        elif all(s.startswith(">") for s in satirlar):
            ic = [s[1:].strip() for s in satirlar]
            etiket = ""
            if ic and re.match(r"^\*\*[^*]+\*\*$", ic[0]):
                etiket = f'<div class="etiket">{html.escape(ic[0].strip("*"))}</div>'
                ic = ic[1:]
            govde = "".join(f"<p>{satir_ici(s)}</p>" for s in ic if s)
            cikti.append(f'<div class="ornek">{etiket}{govde}</div>')
            parca = " ".join(duz(s) for s in ic)
        elif ilk.startswith("|"):
            satir = [[h.strip() for h in s.strip().strip("|").split("|")] for s in satirlar
                     if not re.match(r"^\|?\s*:?-{2,}", s.strip())]
            bas = "".join(f"<th>{satir_ici(h)}</th>" for h in satir[0])
            gov = "".join("<tr>" + "".join(f"<td>{satir_ici(h)}</td>" for h in r) + "</tr>" for r in satir[1:])
            cikti.append(f'<div class="tablo-kap"><table><thead><tr>{bas}</tr></thead><tbody>{gov}</tbody></table></div>')
            parca = ""
        else:
            p = " ".join(s.strip() for s in satirlar)
            cikti.append(f"<p>{satir_ici(p)}</p>")
            parca = duz(p)
        if sss_icinde and son_soru is not None and parca:
            son_soru[1].append(parca)
    if not plan_kondu:
        cikti.append(PLAN_KUTUSU)
    return "\n".join(cikti), basliklar, [(s, " ".join(c)) for s, c in sss if c]


def oku(yol):
    ham = open(yol, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", ham, re.S)
    if not m:
        raise SystemExit(f"{yol}: baştaki --- bilgi bloğu yok")
    bilgi = {}
    for s in m.group(1).splitlines():
        if ":" in s:
            k, v = s.split(":", 1)
            bilgi[k.strip()] = v.strip()
    for k in ("baslik", "aciklama", "tarih"):
        if not bilgi.get(k):
            raise SystemExit(f"{yol}: '{k}' eksik")
    bilgi["slug"] = os.path.splitext(os.path.basename(yol))[0]
    bilgi["tarih_d"] = dt.date.fromisoformat(bilgi["tarih"])
    bilgi["govde_md"] = m.group(2)
    bilgi["kelime"] = len(re.findall(r"\w+", m.group(2)))
    bilgi["guncelleme_d"] = dt.date.fromisoformat(bilgi["guncelleme"]) if bilgi.get("guncelleme") else bilgi["tarih_d"]
    return bilgi


def bas(baslik, aciklama, yol, ek_bas="", tur="website"):
    url = SITE + yol
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(baslik)}</title>
<meta name="description" content="{html.escape(aciklama)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{tur}">
<meta property="og:site_name" content="{MARKA}">
<meta property="og:title" content="{html.escape(baslik)}">
<meta property="og:description" content="{html.escape(aciklama)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/img/ikon.svg">
<link rel="icon" type="image/png" href="/img/favicon-64.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" href="/fonts/jost-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="alternate" type="application/rss+xml" title="{MARKA} blog" href="/blog/rss.xml">
<link rel="stylesheet" href="/stil.css">
<script src="/piksel.js" defer></script>
{ek_bas}</head>
<body>
<header>
  <div class="kap">
    <a class="logo" href="/" aria-label="{MARKA} ana sayfa"><img src="/img/ikon.svg" alt=""><span>Güzellik <em>Pazarlaması</em></span></a>
    <nav class="ust-nav"><a class="ust-bag" href="/blog/">Blog</a><a class="ust-buton" href="/#kayit">Planı <span class="uzun">ÜCRETSİZ </span>Al</a></nav>
  </div>
</header>
"""


SON = f"""
<footer>
  <div class="kap">
    <a class="logo" href="/"><img src="/img/ikon.svg" alt="" style="width:34px"><span style="font-size:17px">Güzellik <em style="font-size:19px">Pazarlaması</em></span></a>
    <nav><a href="/blog/">Blog</a><a href="/kvkk/">Aydınlatma Metni</a></nav>
    <div>© {bugun().year} {MARKA}</div>
  </div>
</footer>
<div class="imza"><div class="kap">{MARKA} bir <a href="https://saturdayonline.co/" rel="noopener">Saturday Online</a> projesidir.</div></div>
</body>
</html>
"""


def ld(veri):
    return '<script type="application/ld+json">' + json.dumps(veri, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def yazi_sayfasi(y, hepsi):
    govde, basliklar, sss = markdown(y["govde_md"])
    yol = f"/blog/{y['slug']}/"
    dakika = max(2, round(y["kelime"] / 200))
    yayinci = {"@type": "Organization", "name": MARKA, "url": SITE + "/",
               "logo": {"@type": "ImageObject", "url": SITE + "/img/apple-touch-icon.png"}}
    ek = ld({"@context": "https://schema.org", "@type": "BlogPosting", "headline": y["baslik"],
             "description": y["aciklama"], "datePublished": y["tarih_d"].isoformat(),
             "dateModified": y["guncelleme_d"].isoformat(), "inLanguage": "tr-TR",
             "mainEntityOfPage": SITE + yol, "image": SITE + "/img/og.png",
             "author": yayinci, "publisher": yayinci,
             **({"keywords": y["anahtar"]} if y.get("anahtar") else {})})
    ek += ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": MARKA, "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": y["baslik"], "item": SITE + yol}]})
    if sss:
        ek += ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in sss]})
    icindekiler = ""
    if len(basliklar) >= 3:
        icindekiler = ('<nav class="icindekiler" aria-label="İçindekiler"><div class="etiket">Bu yazıda</div><ul>'
                       + "".join(f'<li><a href="#{k}">{html.escape(a)}</a></li>' for k, a in basliklar) + "</ul></nav>")
    digerleri = [d for d in hepsi if d["slug"] != y["slug"]][:3]
    ilgili = ""
    if digerleri:
        ilgili = ('<section class="ilgili"><div class="kap"><div class="etiket">Diğer sorular</div><div class="kartlar">'
                  + "".join(f'<a class="yazi-kart" href="/blog/{d["slug"]}/"><span class="tarih">{tr_tarih(d["tarih_d"])}</span>'
                            f'<span class="kart-baslik">{html.escape(d["baslik"])}</span></a>' for d in digerleri)
                  + "</div></div></section>")
    return (bas(f'{y["baslik"]} · {MARKA}', y["aciklama"], yol, ek, "article")
            + f"""<main>
<article class="yazi">
  <a class="geri" href="/blog/">← Blog</a>
  <h1>{satir_ici(y["baslik"])}</h1>
  <div class="yazi-bilgi"><time datetime="{y["tarih_d"].isoformat()}">{tr_tarih(y["tarih_d"])}</time> · {dakika} dakikalık okuma</div>
  <div class="cizgi"></div>
  {icindekiler}
  <div class="govde">
{govde}
  </div>
</article>
{ilgili}
</main>""" + SON)


def liste_sayfasi(yazilar):
    if yazilar:
        satirlar = "".join(
            f'<a class="yazi-satir" href="/blog/{y["slug"]}/"><time datetime="{y["tarih_d"].isoformat()}">{tr_tarih(y["tarih_d"])}</time>'
            f'<span class="satir-baslik">{html.escape(y["baslik"])}</span><span class="satir-aciklama">{html.escape(y["aciklama"])}</span></a>'
            for y in yazilar)
    else:
        satirlar = '<p class="bos">İlk yazı çok yakında.</p>'
    aciklama = "Salon, estetik merkezi ve klinik sahiplerinin müşteri, fiyat, Instagram ve randevu üzerine en çok sorduğu sorular ve sade cevapları."
    ek = ld({"@context": "https://schema.org", "@type": "Blog", "name": f"{MARKA} blog", "url": SITE + "/blog/",
             "description": aciklama, "inLanguage": "tr-TR"})
    return (bas(f"Blog: salon ve klinik sahiplerinin soruları · {MARKA}", aciklama, "/blog/", ek)
            + f"""<main class="blog-liste">
  <div class="kap">
    <div class="etiket">Blog</div>
    <h1>Salon ve klinik sahiplerinin <em>en çok sorduğu</em> sorular.</h1>
    <p class="giris">Müşteri, fiyat, Instagram ve randevu üzerine her hafta yeni bir soru ve sade bir cevap.</p>
    <div class="satirlar">{satirlar}</div>
  </div>
</main>""" + SON)


def rss(yazilar):
    ogeler = "".join(
        f"<item><title>{html.escape(y['baslik'])}</title><link>{SITE}/blog/{y['slug']}/</link>"
        f"<guid>{SITE}/blog/{y['slug']}/</guid><description>{html.escape(y['aciklama'])}</description>"
        f"<pubDate>{dt.datetime.combine(y['tarih_d'], dt.time(9)).strftime('%a, %d %b %Y %H:%M:%S')} +0300</pubDate></item>"
        for y in yazilar[:20])
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{MARKA} blog</title>'
            f"<link>{SITE}/blog/</link><description>Salon ve klinik sahiplerinin soruları</description>"
            f"<language>tr</language>{ogeler}</channel></rss>\n")


def site_haritasi(yazilar):
    son = max([y["guncelleme_d"] for y in yazilar], default=bugun())
    adresler = [("/", None), ("/blog/", son)] + [(f"/blog/{y['slug']}/", y["guncelleme_d"]) for y in yazilar]
    govde = "".join(f"<url><loc>{SITE}{a}</loc>" + (f"<lastmod>{d.isoformat()}</lastmod>" if d else "") + "</url>\n"
                    for a, d in adresler)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{govde}</urlset>\n'


def yaz(yol, icerik):
    tam = os.path.join(KOK, yol)
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    eski = open(tam, encoding="utf-8").read() if os.path.exists(tam) else None
    if eski != icerik:
        with open(tam, "w", encoding="utf-8") as f:
            f.write(icerik)
        return True
    return False


def main():
    hepsi = "--hepsi" in sys.argv
    gun = bugun()
    tum = [oku(os.path.join(YAZILAR, f)) for f in sorted(os.listdir(YAZILAR)) if f.endswith(".md")]
    yayinda = sorted([y for y in tum if hepsi or y["tarih_d"] <= gun], key=lambda y: (y["tarih_d"], y["slug"]), reverse=True)
    degisen = []
    for y in yayinda:
        if yaz(f"blog/{y['slug']}/index.html", yazi_sayfasi(y, yayinda)):
            degisen.append(y["slug"])
    # tarihi geri alınan yazı varsa sayfasını kaldır
    blog_kok = os.path.join(KOK, "blog")
    acik = {y["slug"] for y in yayinda}
    if os.path.isdir(blog_kok):
        for ad in os.listdir(blog_kok):
            if os.path.isdir(os.path.join(blog_kok, ad)) and ad not in acik:
                os.remove(os.path.join(blog_kok, ad, "index.html"))
                os.rmdir(os.path.join(blog_kok, ad))
                degisen.append(f"-{ad}")
    yaz("blog/index.html", liste_sayfasi(yayinda))
    yaz("blog/rss.xml", rss(yayinda))
    yaz("sitemap.xml", site_haritasi(yayinda))
    yaz("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    bekleyen = sorted(y["tarih"] + " " + y["slug"] for y in tum if y["tarih_d"] > gun)
    print(json.dumps({"bugun": gun.isoformat(), "yayinda": len(yayinda), "degisen": degisen,
                      "siradaki": bekleyen[:3]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
