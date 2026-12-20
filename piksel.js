// Meta pikseli, yalnız ziyaretçi izin verirse yüklenir (KVKK çerez rehberi: reklam ölçümü açık rızaya bağlı).
// Tercih tarayıcıda "gp_cerez" anahtarında saklanır: "evet" ya da "hayir". Aydınlatma metnindeki düğme tercihi siler.
(function () {
  var PIKSEL = "1700071381578051";
  var ANAHTAR = "gp_cerez";

  function tercih() { try { return localStorage.getItem(ANAHTAR); } catch (e) { return null; } }
  function kaydet(d) { try { localStorage.setItem(ANAHTAR, d); } catch (e) {} }

  function yukle() {
    if (window.fbq) return;
    !function(f,b,e,v,n,t,s)
    {if(f.fbq)return;n=f.fbq=function(){n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
    n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t,s)}(window, document,'script',
    'https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', PIKSEL);
    fbq('track', 'PageView');
  }

  // Sayfalardan olay göndermek için: izin yoksa hiçbir şey yapmaz.
  window.gpOlay = function (ad, veri) { if (window.fbq) fbq('track', ad, veri || {}); };

  window.gpCerezSifirla = function () {
    try { localStorage.removeItem(ANAHTAR); } catch (e) {}
    location.reload();
  };

  function serit() {
    var stil = document.createElement("style");
    stil.textContent =
      ".gp-cerez{position:fixed;left:16px;right:16px;bottom:16px;z-index:50;max-width:560px;margin:0 auto;background:#fff;" +
      "border:1px solid #ECE8E9;border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.10);padding:16px 18px;" +
      "font:300 15px/1.5 Jost,system-ui,sans-serif;color:#000;display:flex;gap:14px;align-items:center;flex-wrap:wrap}" +
      ".gp-cerez p{margin:0;flex:1 1 260px}.gp-cerez a{color:#5E5A5B}" +
      ".gp-cerez div{display:flex;gap:8px}" +
      ".gp-cerez button{font:500 14px Jost,system-ui,sans-serif;border-radius:999px;padding:9px 16px;cursor:pointer;" +
      "border:1px solid #000;background:#000;color:#fff}" +
      ".gp-cerez button.ikincil{background:#fff;color:#000;border-color:#ECE8E9}" +
      "@media(min-width:900px){.gp-cerez{right:auto;margin:0;max-width:520px}}";
    document.head.appendChild(stil);

    var kutu = document.createElement("div");
    kutu.className = "gp-cerez";
    kutu.setAttribute("role", "dialog");
    kutu.setAttribute("aria-label", "Çerez tercihi");
    kutu.innerHTML =
      '<p>Reklamlarımızın işe yarayıp yaramadığını ölçmek için Meta çerezi kullanmak istiyoruz. ' +
      '<a href="/kvkk/#cerez">Ayrıntı</a></p>' +
      '<div><button type="button" class="ikincil" data-d="hayir">Hayır</button>' +
      '<button type="button" data-d="evet">İzin ver</button></div>';
    kutu.addEventListener("click", function (e) {
      var d = e.target.getAttribute && e.target.getAttribute("data-d");
      if (!d) return;
      kaydet(d);
      kutu.remove();
      if (d === "evet") yukle();
    });
    document.body.appendChild(kutu);
  }

  var t = tercih();
  if (t === "evet") yukle();
  else if (t !== "hayir") {
    if (document.body) serit();
    else document.addEventListener("DOMContentLoaded", serit);
  }
})();
