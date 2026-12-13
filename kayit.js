(function () {
  var form = document.getElementById("kayit-formu");
  if (!form) return;
  var hata = document.getElementById("hata");
  var buton = form.querySelector("button");
  var yazi = document.getElementById("buton-yazi");
  var ayar = window.GP_AYAR || {};
  var utm = new URLSearchParams(location.search);

  function deger(ad) { var a = form.elements[ad]; return a ? (a.type === "checkbox" ? (a.checked ? "evet" : "hayır") : a.value.trim()) : ""; }

  function dogrula() {
    if (!deger("ad")) return "Adınızı yazın.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(deger("eposta"))) return "Geçerli bir e-posta adresi yazın.";
    if (!deger("isletme_turu")) return "İşletme türünüzü seçin.";
    if (!deger("dert")) return "En büyük derdinizi seçin.";
    if (!form.elements.aydinlatma_onay.checked) return "Aydınlatma Metni'ni okuduğunuzu onaylayın.";
    if (!form.elements.ileti_onay.checked) return "Planı e-postayla gönderebilmemiz için e-posta onayı gerekiyor.";
    return "";
  }

  function sheetsGonder(veri) {
    if (!ayar.sheetsAdresi) return Promise.reject(new Error("adres yok"));
    // text/plain gövde: tarayıcı ön kontrol istemez, Apps Script JSON yanıtı okunabilir.
    return fetch(ayar.sheetsAdresi, { method: "POST", body: JSON.stringify(veri) })
      .then(function (r) { return r.json(); })
      .then(function (j) { if (!j.ok) throw new Error(j.hata || "kayıt"); return j; })
      .catch(function (e) {
        if (e.message === "eposta") throw e;
        // Yanıt okunamadıysa (ağ, CORS) bir kez yanıtsız dene: yazma çoğu zaman gerçekleşir.
        return fetch(ayar.sheetsAdresi, { method: "POST", mode: "no-cors", body: JSON.stringify(veri) });
      });
  }

  function kitGonder(veri) {
    if (!ayar.kitFormNo) return Promise.resolve();
    var g = new URLSearchParams();
    g.append("email_address", veri.eposta);
    g.append("first_name", veri.ad);
    g.append("fields[isletme_turu]", veri.isletme_turu);
    g.append("fields[dert]", veri.dert);
    return fetch("https://app.kit.com/forms/" + encodeURIComponent(ayar.kitFormNo) + "/subscriptions",
      { method: "POST", mode: "no-cors", body: g }).catch(function () {});
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    hata.textContent = "";
    if (deger("website")) return; // bot tuzağı
    var sorun = dogrula();
    if (sorun) { hata.textContent = sorun; return; }

    var veri = {
      ad: deger("ad"), eposta: deger("eposta").toLowerCase(), isletme_turu: deger("isletme_turu"), dert: deger("dert"),
      isletme_adi: deger("isletme_adi"), sehir: deger("sehir"), instagram: deger("instagram"),
      aydinlatma_onay: deger("aydinlatma_onay"), ileti_onay: deger("ileti_onay"),
      kaynak: "site-30-gunluk-plan", utm_source: utm.get("utm_source") || "", utm_medium: utm.get("utm_medium") || "",
      utm_campaign: utm.get("utm_campaign") || "", sayfa: location.href.split("#")[0], referans: document.referrer || ""
    };

    buton.disabled = true; yazi.textContent = "Gönderiliyor…";
    Promise.all([sheetsGonder(veri), kitGonder(veri)]).then(function () {
      document.getElementById("form-alani").hidden = true;
      document.getElementById("tamam-eposta").textContent = veri.eposta;
      var t = document.getElementById("tamam-alani"); t.hidden = false;
      t.scrollIntoView({ behavior: "smooth", block: "center" });
    }).catch(function (err) {
      hata.textContent = err && err.message === "eposta"
        ? "Bu e-posta adresi geçerli görünmüyor."
        : "Kayıt şu an alınamadı. Birazdan tekrar deneyin ya da hello@saturdayonline.co adresine yazın.";
      buton.disabled = false; yazi.textContent = "Planı ücretsiz gönder";
    });
  });
})();
