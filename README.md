# Güzellik Pazarlaması — kayıt sitesi

Tek sayfalık kayıt sitesi: "30 Günde Aylık 100.000 TL+ Kazanç Yaratacak ÜCRETSİZ Plan".
Statik HTML, GitHub Pages'te yayında. Alan adı bağlanınca `CNAME` dosyası eklenir ve `index.html`'deki `og:image` adresi güncellenir.

- `index.html`, `stil.css`, `kayit.js`: sayfa ve form
- `ayar.js`: kayıtların gideceği yerler (Apps Script adresi; Apps Script tabloya ve Brevo listesine yazar)
- `kvkk/`: aydınlatma metni
- `piksel.js`: Meta pikseli (1700071381578051), yalnız çerez şeridinde "İzin ver" denirse yüklenir; form başarısında `CompleteRegistration`. Her sayfanın `<head>`'inde, blog ve plan şablonlarında da var
- `_apps-script/Kod.gs`: formu "Güzellik Pazarlaması — Üyeler" tablosuna yazan betik (Pages'te yayınlanmaz)

## Blog
- Yazılar `_blog/yazilar/<slug>.md`; sıra, yazım yönü ve takvim `_blog/KUYRUK.md`'de (ikisi de yayınlanmaz).
- `.github/workflows/blog.yml` her sabah 09:00'da (İstanbul) `_blog/yayinla.py`'yi çalıştırır: tarihi gelen yazıyı `blog/<slug>/` sayfasına çevirir, `blog/index.html`, `blog/rss.xml`, `sitemap.xml` ve `robots.txt`'yi yeniler, commit'ler, Pages'i yeniden kurar. `_blog/` altına push edilince ve Actions sekmesinden elle de çalışır.
- Yerel önizleme: `python3 _blog/yayinla.py --hepsi` (tarihi gelmeyenler dahil). Commit'ten önce bayraksız çalıştırın.
- Ana sayfada bloga bağlantı yok (bilerek). Blog sayfalarında ve aydınlatma metninde var.
- Her sayfanın en altında "Saturday Online projesidir" satırı ve saturdayonline.co bağlantısı var.
