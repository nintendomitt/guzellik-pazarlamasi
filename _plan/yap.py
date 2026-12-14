#!/usr/bin/env python3
"""30 günlük planı (_plan/plan.md) kayıt olanlara giden sayfaya çevirir.

Çıktı: <SAYFA>/index.html. Sayfa arama motorlarına kapalıdır (noindex), site haritasında yoktur;
adresi yalnız hoş geldin e-postasında (Brevo) verilir. Plan değişince:
    python3 _plan/yap.py   →  commit + push
Hesap tablosunun kopyalama bağlantısı TABLO_KOPYA'ya yazılınca sayfada buton çıkar.
"""
import html
import os
import re

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, "_plan", "plan.md")
SAYFA = "plan-7k3m"  # e-postadaki adres: https://guzellikpazarlamasi.com/plan-7k3m/
TABLO_KOPYA = ""  # örn. https://docs.google.com/spreadsheets/d/<kimlik>/copy (tablo bağlantıyla paylaşılınca)


def kisa_ad(s):
    t = s.lower().translate(str.maketrans("çğıöşüâîûİ", "cgiosuaiui"))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60].rstrip("-")


def satir_ici(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def duz(s):
    return re.sub(r"[*`]+", "", s).strip()


def tablo(satirlar):
    rows = [[h.strip() for h in s.strip().strip("|").split("|")] for s in satirlar
            if not re.match(r"^\|?\s*:?-{2,}", s.strip())]
    bas = "".join(f"<th>{satir_ici(h)}</th>" for h in rows[0])
    gov = "".join("<tr>" + "".join(f"<td>{satir_ici(h)}</td>" for h in r) + "</tr>" for r in rows[1:])
    return f'<div class="tablo-kap"><table><thead><tr>{bas}</tr></thead><tbody>{gov}</tbody></table></div>'


def ornek(satirlar):
    ic = " ".join(s.lstrip()[1:].strip() for s in satirlar)
    return f'<div class="ornek"><div class="etiket">Mesaj kalıbı</div><p>{satir_ici(ic)}</p></div>'


LISTE = re.compile(r"^(\s*)(\d+[.)]|-)\s+(.*)$")


def liste(satirlar):
    """Girintili (iç içe) madde listesi. Girintili düz satır son maddeye eklenir."""
    kok = {"tur": None, "ogeler": [], "girinti": -1}
    yigin = [kok]
    son = None
    for s in satirlar:
        m = LISTE.match(s)
        if m:
            g = len(m.group(1))
            tur = "ol" if m.group(2)[0].isdigit() else "ul"
            while len(yigin) > 1 and g < yigin[-1]["girinti"]:
                yigin.pop()
            if yigin[-1]["girinti"] != g:
                yeni = {"tur": tur, "ogeler": [], "girinti": g}
                if son is not None and g > (son["girinti"]):
                    son["alt"].append(yeni)
                else:
                    yigin[-1]["ogeler"].append(yeni) if yigin[-1] is not kok else kok["ogeler"].append(yeni)
                yigin.append(yeni)
            metin = m.group(3)
            kutu = metin.startswith("[ ] ")
            son = {"metin": metin[4:] if kutu else metin, "kutu": kutu, "ek": [], "alt": [], "girinti": g}
            yigin[-1]["ogeler"].append(son)
        elif son is not None:
            son["ek"].append(s.strip())

    def bas(liste_):
        cls = ' class="kutulu"' if any(o.get("kutu") for o in liste_["ogeler"] if "metin" in o) else ""
        ic = ""
        for o in liste_["ogeler"]:
            if "metin" not in o:
                ic += bas(o)
                continue
            ek = ""
            for e in o["ek"]:
                ek += ornek([e]) if e.startswith(">") else f'<span class="ek">{satir_ici(e)}</span>'
            alt = "".join(bas(a) for a in o["alt"])
            ic += f"<li>{satir_ici(o['metin'])}{ek}{alt}</li>"
        return f"<{liste_['tur']}{cls}>{ic}</{liste_['tur']}>"

    return "".join(bas(l) for l in kok["ogeler"])


def donustur(md):
    md = md.replace("**Paket fiyatı hesaplama tablosu** (planla birlikte gönderildi)",
                    "**Paket fiyatı hesaplama tablosu** ([[tablo]])")
    satirlar = md.split("\n")
    cikti, menu = [], []
    baslik = ""
    i, asama_acik, gun_acik = 0, False, False

    def kapat_gun():
        nonlocal gun_acik
        if gun_acik:
            cikti.append("</section>")
            gun_acik = False

    def kapat_asama():
        nonlocal asama_acik
        kapat_gun()
        if asama_acik:
            cikti.append("</div>")
            asama_acik = False

    while i < len(satirlar):
        s = satirlar[i]
        if not s.strip():
            i += 1
            continue
        if s.startswith("# "):
            ad = s[2:].strip()
            if not baslik:
                baslik = ad
                i += 1
                continue
            kapat_asama()
            kimlik = kisa_ad(ad.split("·")[0])
            m = re.match(r"(Aşama \d|Ek [A-Z])\s*·\s*(.*)$", ad)
            ust, alt = (m.group(1), m.group(2)) if m else ("", ad)
            kisa = {"Ek A": "Hesap tablosu", "Ek B": "Mesaj kalıpları", "Ek C": "Haftalık rutin"}.get(ust)
            menu.append((kimlik, ust, kisa or re.sub(r"\s*\(.*\)$", "", alt)))
            cikti.append(f'<div class="asama-blok" id="{kimlik}"><div class="asama-bas">'
                         f'<div class="etiket">{html.escape(ust)}</div><h2>{satir_ici(alt)}</h2><div class="cizgi"></div></div>')
            asama_acik = True
            i += 1
            continue
        if s.startswith("## "):
            kapat_gun()
            ad = s[3:].strip()
            m = re.match(r"(\d+)\. gün\s*·\s*(.*)$", ad)
            if m:
                cikti.append(f'<section class="gun" id="gun-{m.group(1)}"><div class="gun-no">{m.group(1)}<span>. gün</span></div>'
                             f'<h3>{satir_ici(m.group(2))}</h3>')
            else:
                cikti.append(f'<section class="gun ara" id="{kisa_ad(duz(ad))}"><h3>{satir_ici(ad)}</h3>')
            gun_acik = True
            i += 1
            continue
        if s.strip() == "---":
            i += 1
            continue
        blok = []
        if s.startswith("|"):
            while i < len(satirlar) and satirlar[i].startswith("|"):
                blok.append(satirlar[i]); i += 1
            cikti.append(tablo(blok))
        elif s.startswith(">"):
            while i < len(satirlar) and satirlar[i].startswith(">"):
                blok.append(satirlar[i]); i += 1
            cikti.append(ornek(blok))
        elif LISTE.match(s):
            while i < len(satirlar) and satirlar[i].strip() and (LISTE.match(satirlar[i]) or satirlar[i].startswith(" ")):
                blok.append(satirlar[i]); i += 1
            cikti.append(liste(blok))
        else:
            while (i < len(satirlar) and satirlar[i].strip() and not LISTE.match(satirlar[i])
                   and not satirlar[i].startswith(("#", "|", ">"))):
                blok.append(satirlar[i].strip()); i += 1
            p = " ".join(blok)
            sinif = ' class="kucuk"' if re.match(r"^\*[^*].*\*$", p) else ""
            cikti.append(f"<p{sinif}>{satir_ici(p)}</p>")
    kapat_asama()
    govde = "\n".join(cikti)
    tablo_html = (f'<a href="{html.escape(TABLO_KOPYA)}" rel="noopener">kendi kopyanızı alın</a>' if TABLO_KOPYA
                  else "bağlantısını ayrıca göndereceğiz")
    govde = govde.replace("[[tablo]]", tablo_html)
    return baslik, govde, menu


STIL = """
.plan{max-width:760px;margin:0 auto;padding:44px 24px 80px}
.plan h1{font-weight:300;font-size:clamp(34px,4.6vw,52px);line-height:1.08;letter-spacing:-.01em;margin:16px 0 14px}
.plan .ust-not{color:var(--gri);font-size:17px;margin:0 0 26px}
.plan-ara{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 34px;position:sticky;top:0;background:#fff;padding:12px 0;z-index:2;border-bottom:1px solid var(--cizgi)}
.plan-ara a{font-size:14.5px;text-decoration:none;border:1px solid var(--cizgi);border-radius:999px;padding:7px 14px;white-space:nowrap}
.plan-ara a:hover{border-color:#000}
.plan-ara b{font-weight:500;color:var(--kirmizi);margin-right:4px}
.yazdir{font:500 14.5px Jost,sans-serif;background:none;border:0;border-bottom:1px solid currentColor;padding:0 0 2px;cursor:pointer;color:var(--gri)}
.asama-blok{scroll-margin-top:70px}
.asama-bas{margin:64px 0 26px}
.asama-bas .etiket{color:var(--kirmizi)}
.asama-bas h2{font-weight:300;font-size:clamp(30px,3.6vw,40px);line-height:1.15;margin:10px 0 16px}
.gun{border:1px solid var(--cizgi);border-radius:22px;padding:28px 28px 10px;margin:0 0 18px;scroll-margin-top:70px}
.gun.ara{background:var(--zemin2)}
.gun-no{font-family:"Instrument Serif",Georgia,serif;font-style:italic;font-size:44px;line-height:1;color:var(--kirmizi)}
.gun-no span{font-family:Jost,sans-serif;font-style:normal;font-size:15px;color:var(--gri);margin-left:4px}
.gun h3{font-weight:400;font-size:24px;line-height:1.25;margin:10px 0 16px}
.plan p{margin:0 0 16px}
.plan p.kucuk{font-size:15px;color:var(--gri)}
.plan ul,.plan ol{margin:0 0 18px;padding-left:24px;display:grid;gap:7px}
.plan li ul,.plan li ol{margin:8px 0 4px}
.plan li::marker{color:var(--kirmizi)}
.plan ul.kutulu{list-style:none;padding-left:0}
.plan ul.kutulu li::before{content:"";display:inline-block;width:15px;height:15px;border:1.5px solid #000;border-radius:4px;margin-right:10px;vertical-align:-2px}
.plan .ek{display:block;margin-top:6px;color:var(--gri)}
.plan strong{font-weight:500}
.plan code{font-size:14px;background:var(--zemin2);padding:2px 6px;border-radius:6px;word-break:break-all}
.plan .ornek{margin:8px 0 18px}
.plan table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.45}
.plan th{text-align:left;font-weight:500;font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--gri);padding:0 14px 10px 0;border-bottom:1px solid #000}
.plan td{padding:11px 14px 11px 0;border-bottom:1px solid var(--cizgi);vertical-align:top}
@media (max-width:600px){.plan{padding:28px 18px 56px}.gun{padding:22px 18px 6px;border-radius:18px}.plan-ara{gap:6px}.plan-ara a{font-size:13.5px;padding:6px 11px}}
@media print{header,footer,.imza,.plan-ara,.yazdir{display:none!important}.gun{break-inside:avoid;border-color:#ccc}.asama-bas{break-before:page}body{font-size:12pt}}
"""


def main():
    baslik, govde, menu = donustur(open(KAYNAK, encoding="utf-8").read())
    ara = "".join(f'<a href="#{k}">' + (f"<b>{html.escape(u.replace('Aşama ', ''))}</b>" if u.startswith("Aşama") else f"<b>{html.escape(u)}</b>")
                  + f"{html.escape(a)}</a>" for k, u, a in menu)
    sayfa = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(baslik)} · Güzellik Pazarlaması</title>
<link rel="icon" type="image/svg+xml" href="/img/ikon.svg">
<link rel="icon" type="image/png" href="/img/favicon-64.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" href="/fonts/jost-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/stil.css">
<style>{STIL}</style>
</head>
<body>
<header>
  <div class="kap">
    <a class="logo" href="/" aria-label="Güzellik Pazarlaması ana sayfa"><img src="/img/ikon.svg" alt=""><span>Güzellik <em>Pazarlaması</em></span></a>
    <button class="yazdir" type="button" onclick="window.print()">Yazdır / PDF</button>
  </div>
</header>
<main class="plan">
  <div class="etiket" style="color:var(--kirmizi)">Salon, estetik merkezi ve klinik sahipleri için</div>
  <h1>{html.escape(baslik)}</h1>
  <p class="ust-not">Her gün tek bir iş. Bu sayfayı yer imlerinize ekleyin; her gün kaldığınız yerden devam edin.</p>
  <nav class="plan-ara" aria-label="Plan bölümleri">{ara}</nav>
{govde}
</main>
<footer>
  <div class="kap">
    <a class="logo" href="/"><img src="/img/ikon.svg" alt="" style="width:34px"><span style="font-size:17px">Güzellik <em style="font-size:19px">Pazarlaması</em></span></a>
    <nav><a href="/kvkk/">Aydınlatma Metni</a></nav>
    <div>© 2026 Güzellik Pazarlaması</div>
  </div>
</footer>
<div class="imza"><div class="kap">Güzellik Pazarlaması bir <a href="https://saturdayonline.co/" rel="noopener">Saturday Online</a> projesidir.</div></div>
</body>
</html>
"""
    hedef = os.path.join(KOK, SAYFA)
    os.makedirs(hedef, exist_ok=True)
    with open(os.path.join(hedef, "index.html"), "w", encoding="utf-8") as f:
        f.write(sayfa)
    print(os.path.join(hedef, "index.html"), len(sayfa), "bayt,", govde.count('class="gun"'), "gün bölümü")


if __name__ == "__main__":
    main()
