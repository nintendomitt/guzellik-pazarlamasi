# E-postalar (yayınlanmaz)

- `hosgeldin.html`: Brevo şablonu "GP — Hoş geldin + 30 günlük plan" (şablon no 1), otomasyon "GP — Hoş geldin (Bülten listesi #3)" kullanır: liste 3'e eklenen kişiye 1 dakika sonra gider, kişi başı bir kez.
- Gönderen info@guzellikpazarlamasi.com (alan adı DKIM/DMARC doğrulu), yanıt adresi guzellikpazarlamasi@gmail.com.
- Metni değiştirmek: bu dosyayı düzenle → Brevo → Templates → şablon 1 → Edit → kodu yapıştır → Save & activate. Otomasyon şablona bağlı (linked), ayrıca bir şey gerekmez.
- Plan sayfası: /plan-7k3m/ (`_plan/yap.py` üretir, noindex). Hesap tablosu paylaşılınca `_plan/yap.py` içindeki TABLO_KOPYA doldurulur, sayfa yeniden üretilir.
