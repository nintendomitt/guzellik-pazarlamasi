# Blog kuyruğu — guzellikpazarlamasi.com/blog

Bu klasör sitede yayınlanmaz (alt çizgiyle başlayan klasörleri GitHub Pages atlar).

## Nasıl çalışır
- Yazı `_blog/yazilar/<slug>.md` dosyasıdır. Baştaki bilgi bloğunda `tarih:` yayın günüdür.
- GitHub Action (`.github/workflows/blog.yml`) her sabah 09:00'da (İstanbul) `_blog/yayinla.py`'yi çalıştırır: tarihi gelmiş yazıları `blog/<slug>/` sayfasına çevirir, blog listesini, `sitemap.xml`, `robots.txt` ve `blog/rss.xml`'i yeniler, commit'leyip yayınlar.
- `_blog/` altına push edilince Action hemen de çalışır; tarihi bugün ya da geçmişse yazı o an çıkar.
- Elle çalıştırmak: GitHub'da Actions → "Blog yayını" → Run workflow. Yerelde önizleme: `python3 _blog/yayinla.py --hepsi` (sonra normal çalıştır, gelecek yazıları commit'leme).
- Tarihi ileri alınan yazının sayfası bir sonraki çalışmada kaldırılır.
- Yazım: Claude uygulamasındaki zamanlanmış görev "guzellik-pazarlamasi-blog-yazimi" pazartesi ve perşembe 10:00'da önümüzdeki 8 günün yazılmamış satırlarını yazar (en çok 3), Durum'u "yazıldı" yapar ve push eder. Bir yazıyı elle yazmak isterseniz dosyayı ekleyin, görev o satırı atlar.

## Yazım yönü
- Okur: güzellik salonu, estetik merkezi, cilt bakım, kirpik-kaş, tırnak ve klinik sahibi. Zamanı yok, telefondan okur.
- Her yazı işletme sahibinin kendi ağzından sorduğu bir soru ya da hissettiği bir dert. Başlık o soru.
- İlk paragraf soruyu doğrudan cevaplar (Google ve yapay zekâ aramaları bu paragrafı alıntılar). Sonra neden, sonra ne yapılır.
- Her yazıda en az bir örnek mesaj (`>` kutusu) ya da örnek hesap, bir kontrol listesi, sonda 3 soruluk "Sık sorulan sorular".
- Rakam yalnız kaynağıyla ya da "örnek hesap" diye. "Garanti", "kesin sonuç", uydurma istatistik, müşteri adı yok.
- Sağlık iddiası yok (salon "tedavi" etmez). Klinik konularında Sağlık Hizmetlerinde Tanıtım Yönetmeliği'ne dikkat.
- Sade Türkçe, "siz" hitabı, kısa paragraflar. 900–1.300 kelime.
- İç bağlantı yalnız yayında olan yazılara. Plan kutusu kendiliğinden "Sık sorulan sorular"dan önce girer.

## Takvim (Salı ve Cuma, 09:00)
| Tarih | Slug | Başlık | Dert | Anahtar kelime | Durum |
|---|---|---|---|---|---|
| 13 Ara 2026 | musteri-azalinca-indirim-yapmali-miyim | Müşteri azaldığında indirim yapmalı mıyım? | Takvim boşalınca ilk refleks indirim | güzellik salonu indirim kampanyası | yazıldı |
| 15 Ara 2026 | fiyat-ne-kadar-diye-soran-musteriye-ne-cevap-verilir | "Fiyat ne kadar?" diye yazan müşteriye ne cevap verilir? | Fiyatı söyleyince müşteri kayboluyor | instagram fiyat sorusu cevabı | yazıldı |
| 18 Ara 2026 | instagramda-paylasim-yapiyorum-ama-randevu-gelmiyor | Instagram'da paylaşım yapıyorum ama randevu gelmiyor: neden? | Emek var, sonuç yok | instagramdan randevu almak | yazıldı |
| 22 Ara 2026 | bir-kez-gelip-bir-daha-gelmeyen-musteri | Bir kez gelip bir daha gelmeyen müşteri nasıl geri gelir? | Müşteri tek seferlik kalıyor | eski müşteriyi geri kazanmak | yazıldı |
| 25 Ara 2026 | yilbasinda-hediye-ceki-satmak-mantikli-mi | Yılbaşında hediye çeki satmak mantıklı mı? | Sezonu kaçırma korkusu | güzellik salonu hediye çeki | yazıldı |
| 29 Ara 2026 | guzellik-salonu-paket-fiyati-nasil-belirlenir | Paket fiyatı nasıl belirlenir, zarar etmeden? | Paketin kârı belirsiz | güzellik salonu paket fiyatı | yazıldı |
| 1 Oca 2027 | ocak-ayinda-salonlar-neden-bosalir | Ocak ayında salonlar neden boşalır, bu yıl ne farklı yapılır? | Sezon sonrası durgunluk | ocak ayı salon kampanyası | yazıldı |
| 5 Oca 2027 | randevuya-gelmeyen-musteri-kapora | Randevuya gelmeyen müşteri: kapora almalı mıyım? | Boş kalan saatler | randevuya gelmeyen müşteri kapora | yazıldı |
| 8 Oca 2027 | dusunecegim-diyen-musteriye-ne-yazilir | "Düşüneceğim" diyen müşteriye ne yazılır? | Kararsız müşteri kayboluyor | müşteri takip mesajı örneği | yazıldı |
| 12 Oca 2027 | salon-instagram-biyografisine-ne-yazilir | Salonun Instagram biyografisine ne yazılmalı? | Profil ne yaptığımızı anlatmıyor | instagram biyografi güzellik salonu | sırada |
| 15 Oca 2027 | reklam-verdim-musteri-gelmedi | Reklam verdim, para gitti, müşteri gelmedi: neden? | Reklama güvensizlik | instagram reklamı işe yaramıyor | sırada |
| 19 Oca 2027 | google-haritalarda-salonum-neden-cikmiyor | Google Haritalar'da salonum neden çıkmıyor? | Yakındaki müşteri bulamıyor | google işletme profili salon | sırada |
| 22 Oca 2027 | rakip-salon-daha-ucuz | Rakip salon daha ucuz: fiyat düşürmeli miyim? | Fiyat savaşı | rakip fiyat güzellik salonu | sırada |
| 26 Oca 2027 | musteri-pahali-dedi-ne-demeli | Müşteri "pahalı" dedi: ne demeli? | İtiraz karşısında suskunluk | pahalı itirazı cevabı | sırada |
| 29 Oca 2027 | sevgililer-gunu-kampanyasi-salon | Sevgililer Günü için salon kampanyası nasıl kurulur? | Özel günü kaçırmak | sevgililer günü güzellik kampanyası | sırada |
| 2 Şub 2027 | memnun-musteriden-google-yorumu-istemek | Memnun müşteriden Google yorumu nasıl istenir? | Yorum az, güven az | google yorumu nasıl istenir | sırada |
| 5 Şub 2027 | instagramda-ne-paylasacagimi-bilmiyorum | Instagram'da ne paylaşacağımı bilmiyorum: haftada ne paylaşılır? | Her akşam "ne atsam" | güzellik salonu instagram paylaşım fikirleri | sırada |
| 9 Şub 2027 | once-sonra-fotografi-paylasmak-yasak-mi | Önce-sonra fotoğrafı paylaşmak yasak mı? | Yasal belirsizlik | önce sonra fotoğraf yasak mı | sırada (yönetmelik metninden kaynaklı yazılacak) |
| 12 Şub 2027 | whatsapptan-kampanya-mesaji-izin | WhatsApp'tan kampanya mesajı atmak için izin gerekir mi? | Ceza korkusu | ticari ileti izni iys güzellik salonu | sırada (6563 ve İYS kaynaklı yazılacak) |
| 16 Şub 2027 | influencera-ucretsiz-islem-yapmak | Influencer'a ücretsiz işlem yapmak işe yarar mı? | Bedava işlem, sıfır dönüş | influencer işbirliği güzellik salonu | sırada |
| 19 Şub 2027 | telefonda-randevu-kacirmak | Telefonda ve DM'de randevu nasıl kaçıyor? | Personel satış yapmıyor | randevu karşılama metni | sırada |
| 23 Şub 2027 | ayda-kac-yeni-musteri-gerekir | Salonumun ayda kaç yeni müşteriye ihtiyacı var? | Hedef belirsiz | güzellik salonu müşteri hesabı | sırada |
| 26 Şub 2027 | sosyal-medya-ajansina-para-vermeli-miyim | Sosyal medya ajansına para vermeli miyim, ne beklemeliyim? | Ajansa güvensizlik | güzellik salonu sosyal medya ajansı | sırada |
| 2 Mar 2027 | salonda-uyelik-modeli | Salonda aylık üyelik modeli işe yarar mı? | Düzensiz gelir | güzellik salonu üyelik sistemi | sırada |
