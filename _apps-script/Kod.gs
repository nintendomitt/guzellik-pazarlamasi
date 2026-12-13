/**
 * Güzellik Pazarlaması — site kayıt formu → Google Sheets
 * Tablo: "Güzellik Pazarlaması — Üyeler", sekme "Kayıtlar".
 * Kurulum: tabloda Uzantılar → Apps Script → bu kodu yapıştır → Dağıt → Yeni dağıtım →
 * Tür: Web uygulaması · Yürüten: Ben · Erişim: Herkes → /exec adresini site/ayar.js'e yaz.
 */
var SEKME = 'Kayıtlar';
var SUTUNLAR = ['tarih','ad','eposta','isletme_turu','dert','isletme_adi','sehir','instagram',
  'aydinlatma_onay','ileti_onay','kaynak','utm_source','utm_medium','utm_campaign','sayfa','referans'];

function doPost(e) {
  var kilit = LockService.getScriptLock();
  kilit.waitLock(10000);
  try {
    var d = {};
    try { d = JSON.parse(e.postData.contents); } catch (_) { d = e.parameter || {}; }
    if (d.website) return yanit({ ok: true });                 // bot tuzağı
    var eposta = String(d.eposta || '').trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(eposta) || eposta.length > 120) return yanit({ ok: false, hata: 'eposta' });

    var sekme = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SEKME);
    var satir = SUTUNLAR.map(function (s) {
      if (s === 'tarih') return new Date();
      if (s === 'eposta') return eposta;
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

function doGet() { return yanit({ ok: true, servis: 'guzellik-pazarlamasi-kayit' }); }

// Tabloya formül olarak yazılmasın, çok uzun olmasın.
function temiz(v) {
  v = String(v == null ? '' : v).trim().slice(0, 300);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function yanit(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
