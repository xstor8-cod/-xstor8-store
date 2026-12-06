try { if (localStorage.getItem('xs_theme') === 'light') document.documentElement.setAttribute('data-theme', 'light'); } catch (e) {}

/* شاشة البداية: الشعار المتحرك بتأثير الزجاج السائل (مرة لكل جلسة) */
(function () {
  if (/bot|crawl|spider|lighthouse/i.test(navigator.userAgent)) return;
  var gone = false, d = document, root = d.documentElement, sp = d.createElement('div');
  sp.id = 'splash'; sp.setAttribute('aria-hidden', 'true');
  sp.style.position = 'fixed'; sp.style.inset = '0'; sp.style.zIndex = '99999'; sp.style.background = '#0b0b0f';
  sp.innerHTML = '<div class="sp-glow"></div><div class="sp-stage"><i class="sp-ring r1"></i><i class="sp-ring r2"></i>' +
    '<div class="sp-glass"><img src="/static/splash-logo.png" alt="" decoding="async"><span class="sp-shine"></span></div>' +
    '<i class="sp-dot d1"></i><i class="sp-dot d2"></i><i class="sp-dot d3"></i><i class="sp-dot d4"></i></div>' +
    '<div class="sp-bar"><b></b></div>';
  root.appendChild(sp);
  var im = sp.querySelector('img'), started = false, HOLD = (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) ? 600 : 2400;
  function bye() {
    if (gone) return; gone = true; sp.classList.add('out');
    setTimeout(function () { if (sp.parentNode) sp.parentNode.removeChild(sp); }, 800);
  }
  function go() { if (started || gone) return; started = true; sp.classList.add('go'); setTimeout(bye, HOLD); }
  function drop() { gone = true; if (sp.parentNode) sp.parentNode.removeChild(sp); }
  if (im) {
    im.addEventListener('load', function () { (im.decode ? im.decode().catch(function () {}) : Promise.resolve()).then(go); });
    im.addEventListener('error', drop);
    if (im.complete && im.naturalWidth) go();
  }
  setTimeout(function () { if (!started) drop(); }, 6000);
})();
