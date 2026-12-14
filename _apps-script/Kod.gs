/**
 * Güzellik Pazarlaması — site kayıt formu → Google Sheets + Brevo listesi
 * Tablo: "Güzellik Pazarlaması — Üyeler", sekme "Kayıtlar".
 *
 * Kurulum (bir kez):
 * 1. Bağımsız proje (script.google.com, Saturday hesabı) "Güzellik Pazarlaması — Kayıt formu" → bu kodu yapıştır → Kaydet.
 *    Tabloya TABLO_ID ile yazar (tabloya bağlı proje çoklu hesap hatası verdiği için).
 * 2. Sol menü Proje Ayarları (dişli) → Komut dosyası özellikleri → iki özellik ekle:
 *      BREVO_API_KEY   Brevo → SMTP & API → API keys → yeni anahtar (xkeysib-… ile başlar)
 *      BREVO_LISTE_NO  Brevo → Contacts → Lists → listenin numarası (ör. 3)
 *    Bu ikisi boşsa kayıt yalnız tabloya yazılır, Brevo atlanır.
 * 3. Dağıt → Yeni dağıtım → Tür: Web uygulaması · Yürüten: Ben · Erişim: Herkes → /exec adresini site/ayar.js'e yaz.
 * 4. Brevo'da IP kısıtlaması açıksa Google'ın sunucuları reddedilir; tablodaki "brevo" sütunu "hata 401" gösterir.
 *
 * Kod değişince: Dağıt → Dağıtımları yönet → kalem → Sürüm: Yeni sürüm (adres aynı kalır).
 */
var TABLO_ID = '1eBHX3GX2Mm1nSdMDoI70B95eAvsw8PWIhUD0n5eXA40'; // Güzellik Pazarlaması — Üyeler
var SEKME = 'Kayıtlar';
var SUTUNLAR = ['tarih','ad','eposta','isletme_turu','isletme_adi','sehir','instagram',
  'aydinlatma_onay','ileti_onay','kaynak','utm_source','utm_medium','utm_campaign','sayfa','referans','brevo'];

function doPost(e) {
  var kilit = LockService.getScriptLock();
  kilit.waitLock(10000);
  try {
    var d = {};
    try { d = JSON.parse(e.postData.contents); } catch (_) { d = e.parameter || {}; }
    if (d.website) return yanit({ ok: true });                 // bot tuzağı
    var eposta = String(d.eposta || '').trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(eposta) || eposta.length > 120) return yanit({ ok: false, hata: 'eposta' });
    d.eposta = eposta;

    // Brevo: yalnız e-posta onayı verenler listeye girer. Hata olsa da kayıt tabloya yazılır.
    d.brevo = d.ileti_onay === 'evet' ? brevoyaEkle(d) : 'onay yok';

    var sekme = SpreadsheetApp.openById(TABLO_ID).getSheetByName(SEKME);
    var satir = SUTUNLAR.map(function (s) {
      if (s === 'tarih') return new Date();
      if (s === 'eposta' || s === 'brevo') return d[s];
      return temiz(d[s]);
    });
    sekme.appendRow(satir);
    return yanit({ ok: true });
  } catch (err) {
    return yanit({ ok: false, hata: 'sunucu' });
  } finally {
    kilit.releaseLock();
  }
}

function brevoyaEkle(d) {
  var p = PropertiesService.getScriptProperties();
  var anahtar = p.getProperty('BREVO_API_KEY');
  var liste = Number(p.getProperty('BREVO_LISTE_NO'));
  if (!anahtar || !liste) return 'ayar yok';

  var yalnizAd = { FIRSTNAME: kisa(d.ad) };  // Brevo'ya ' öneki gitmesin (o yalnız tablo için)
  // Bu özellikler Brevo'da açıldıysa dolar (Contacts → Settings → Contact attributes); açılmadıysa yalnız ad gider.
  var ek = { ISLETME_TURU: d.isletme_turu, ISLETME_ADI: d.isletme_adi, SEHIR: d.sehir, INSTAGRAM: d.instagram };
  var tam = { FIRSTNAME: yalnizAd.FIRSTNAME };
  Object.keys(ek).forEach(function (k) { if (ek[k]) tam[k] = kisa(ek[k]); });

  function gonder(oz) {
    return UrlFetchApp.fetch('https://api.brevo.com/v3/contacts', {
      method: 'post',
      contentType: 'application/json',
      headers: { 'api-key': anahtar, accept: 'application/json' },
      payload: JSON.stringify({ email: d.eposta, attributes: oz, listIds: [liste], updateEnabled: true }),
      muteHttpExceptions: true
    }).getResponseCode();
  }

  try {
    var kod = gonder(tam);
    if (kod === 400) kod = gonder(yalnizAd);  // bilinmeyen özellik: yalnız adla dene
    return kod < 300 ? 'eklendi' : 'hata ' + kod;
  } catch (err) {
    return 'hata bağlantı';
  }
}

function doGet() { return yanit({ ok: true, servis: 'guzellik-pazarlamasi-kayit' }); }

// Tabloya formül olarak yazılmasın, çok uzun olmasın.
function kisa(v) { return String(v == null ? '' : v).trim().slice(0, 300); }
function temiz(v) {
  v = kisa(v);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function yanit(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// Editörden bir kez çalıştırılır: tablo ve dış bağlantı izinlerini ister (dağıtım yetkisi çoklu hesapta açılmazsa).
function yetkiVer() {
  SpreadsheetApp.openById(TABLO_ID).getSheetByName(SEKME).getLastRow();
  UrlFetchApp.fetch('https://api.brevo.com/v3/account', { muteHttpExceptions: true });
}
