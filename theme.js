try { if (localStorage.getItem('xs_theme') === 'light') document.documentElement.setAttribute('data-theme', 'light'); } catch (e) {}

/* شاشة البداية: الشعار المتحرك بتأثير الزجاج السائل (مرة لكل جلسة) */
(function () {
  var seen = false;
  try { seen = sessionStorage.getItem('xs_splash') === '1'; } catch (e) {}
  if (seen || /bot|crawl|spider|lighthouse/i.test(navigator.userAgent)) return;
  var d = document, root = d.documentElement, sp = d.createElement('div');
  sp.id = 'splash'; sp.setAttribute('aria-hidden', 'true');
  sp.style.position = 'fixed'; sp.style.inset = '0'; sp.style.zIndex = '99999'; sp.style.background = '#0b0b0f';
  sp.innerHTML = '<div class="sp-glow"></div><div class="sp-stage"><i class="sp-ring r1"></i><i class="sp-ring r2"></i>' +
    '<div class="sp-glass"><img src="/static/logo.png" alt="" decoding="async"><span class="sp-shine"></span></div>' +
    '<i class="sp-dot d1"></i><i class="sp-dot d2"></i><i class="sp-dot d3"></i><i class="sp-dot d4"></i></div>' +
    '<div class="sp-bar"><b></b></div>';
  root.appendChild(sp);
  try { sessionStorage.setItem('xs_splash', '1'); } catch (e) {}
  var t0 = Date.now(), MIN = (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) ? 500 : 2300, gone = false;
  function bye() {
    if (gone) return; gone = true; sp.classList.add('out');
    setTimeout(function () { if (sp.parentNode) sp.parentNode.removeChild(sp); }, 800);
  }
  function ready() { var w = MIN - (Date.now() - t0); setTimeout(bye, w > 0 ? w : 0); }
  if (d.readyState === 'complete') ready(); else window.addEventListener('load', ready);
  setTimeout(bye, 4500);
})();
