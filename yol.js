(function () {
  var yol = document.getElementById("yol");
  if (!yol) return;
  var kartlar = Array.prototype.slice.call(yol.querySelectorAll(".asama"));
  var sira = 0, zamanlayici = null, durdu = false;
  var fareVar = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;
  function ac(i) {
    sira = i; yol.setAttribute("data-i", i);
    kartlar.forEach(function (k, j) { k.classList.toggle("acik", j === i); k.setAttribute("aria-expanded", j === i ? "true" : "false"); });
  }
  function ilerle() { if (!durdu) ac((sira + 1) % kartlar.length); }
  kartlar.forEach(function (k, j) {
    k.addEventListener("mouseenter", function () { if (fareVar) ac(j); });
    k.addEventListener("click", function () { durdu = true; ac(j); });
  });
  yol.addEventListener("mouseenter", function () { clearInterval(zamanlayici); });
  yol.addEventListener("mouseleave", function () { if (!durdu) { clearInterval(zamanlayici); zamanlayici = setInterval(ilerle, 5000); } });
  ac(0);
  var azHareket = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!azHareket && "IntersectionObserver" in window) {
    new IntersectionObserver(function (g) {
      clearInterval(zamanlayici);
      if (g[0].isIntersecting && !durdu) zamanlayici = setInterval(ilerle, 5000);
    }, { threshold: .4 }).observe(yol);
  }
})();
