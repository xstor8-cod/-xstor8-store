/* Xsto.r8 — طبقة الحركة: انتقالات ناعمة · نصوص وتفاعل إبداعي · ضغط وحركة قوية · عمق ثلاثي الأبعاد
   تحسين تدريجي: لا تغيّر أي وظيفة، وتتوقف تلقائياً عند «تقليل الحركة» وتخف على الأجهزة الضعيفة. */
(function () {
  'use strict';
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var doc = document, root = doc.documentElement, raf = requestAnimationFrame;
  var FINE = matchMedia('(hover:hover) and (pointer:fine)').matches;
  var LOW = (navigator.hardwareConcurrency || 4) <= 2 || (navigator.deviceMemory || 4) <= 2;
  root.classList.add('fx'); if (FINE) root.classList.add('fx-fine'); if (LOW) root.classList.add('fx-low');
  var $ = function (s, r) { return (r || doc).querySelector(s); };

  /* ───── 1) تقدّم التمرير + ترويسة + بارالاكس للهيرو ───── */
  var prog = doc.createElement('div'); prog.id = 'fx-prog'; prog.setAttribute('aria-hidden', 'true'); doc.body.appendChild(prog);
  var tick = false;
  function onScroll() {
    if (tick) return; tick = true;
    raf(function () {
      tick = false;
      var y = window.scrollY || 0, h = Math.max(1, root.scrollHeight - innerHeight);
      prog.style.transform = 'scaleX(' + Math.min(1, y / h) + ')';
      var top = $('.top'); if (top) top.classList.toggle('fx-scrolled', y > 24);
      var art = $('.hero-art');
      if (art && y < innerHeight * 1.2) { art.style.setProperty('--fy', (y * 0.18).toFixed(1)); art.style.setProperty('--fo', Math.min(0.85, y / (innerHeight * 0.9)).toFixed(2)); }
    });
  }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ───── 2) عناوين كلمة-كلمة + ترتيب البطاقات ───── */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.1 }) : null;
  function split(el) {
    if (el.getAttribute('data-fx') || el.children.length) return;
    var txt = el.textContent.trim(); if (!txt || txt.length > 90) return;
    el.setAttribute('data-fx', '1'); el.setAttribute('aria-label', txt);
    el.innerHTML = txt.split(/\s+/).map(function (w, i) { return '<span class="fxw" aria-hidden="true" style="--i:' + i + '">' + w.replace(/[<&>]/g, '') + '</span>'; }).join(' ');
    el.classList.add('fx-split'); if (io) io.observe(el); else el.classList.add('in');
  }
  function scan() {
    doc.querySelectorAll('main h1, main .sec-head h2, main h2.big').forEach(split);
    var i = 0; doc.querySelectorAll('main .sec-card:not([data-i]), main .pcard:not([data-i])').forEach(function (c) { c.setAttribute('data-i', '1'); c.style.setProperty('--i', (i++ % 8)); });
  }
  var sc = false, app = $('#app') || doc.body;
  new MutationObserver(function () { if (sc) return; sc = true; raf(function () { sc = false; scan(); onScroll(); }); }).observe(app, { childList: true, subtree: true });
  scan();

  /* ───── 3) عمق ثلاثي الأبعاد + لمعة + زر مغناطيسي + مؤشر ───── */
  if (FINE) {
    var cur = null, btn = null, cx = -100, cy = -100, rx = -100, ry = -100, ring, dot, ptick = false, lx = 0, ly = 0, tgt = null;
    ring = doc.createElement('div'); ring.id = 'fx-ring'; dot = doc.createElement('div'); dot.id = 'fx-dot';
    ring.setAttribute('aria-hidden', 'true'); dot.setAttribute('aria-hidden', 'true'); doc.body.appendChild(ring); doc.body.appendChild(dot);
    function loop() { rx += (cx - rx) * 0.2; ry += (cy - ry) * 0.2; ring.style.transform = 'translate3d(' + rx + 'px,' + ry + 'px,0)'; dot.style.transform = 'translate3d(' + cx + 'px,' + cy + 'px,0)'; raf(loop); }
    var started = false;
    function glare(c) { var g = c.querySelector(':scope>.fx-glare'); if (!g) { g = doc.createElement('span'); g.className = 'fx-glare'; g.setAttribute('aria-hidden', 'true'); c.appendChild(g); } return g; }
    function untilt(c) { if (!c) return; c.classList.remove('tilting'); c.style.removeProperty('--rx'); c.style.removeProperty('--ry'); }
    function unmag(b) { if (b) b.style.translate = ''; }
    function frame() {
      ptick = false;
      var t = tgt, c = t && t.closest ? t.closest('.pcard,.sec-card') : null;
      if (c !== cur) { untilt(cur); cur = c; if (c && !LOW) c.classList.add('tilting'); }
      if (cur && !LOW) {
        var r = cur.getBoundingClientRect(), nx = (lx - r.left) / r.width - 0.5, ny = (ly - r.top) / r.height - 0.5;
        cur.style.setProperty('--rx', (-ny * 9).toFixed(2) + 'deg'); cur.style.setProperty('--ry', (nx * 11).toFixed(2) + 'deg');
        cur.style.setProperty('--tx', (nx * -10).toFixed(1) + 'px'); cur.style.setProperty('--ty', (ny * -10).toFixed(1) + 'px');
        var g = glare(cur); g.style.setProperty('--gx', (lx - r.left) + 'px'); g.style.setProperty('--gy', (ly - r.top) + 'px');
      }
      var b = t && t.closest ? t.closest('.btn:not([disabled]):not(.ghost)') : null;
      if (b !== btn) { unmag(btn); btn = b; }
      if (btn) { var q = btn.getBoundingClientRect(); btn.style.translate = ((lx - (q.left + q.width / 2)) * 0.18).toFixed(1) + 'px ' + ((ly - (q.top + q.height / 2)) * 0.3).toFixed(1) + 'px'; }
      var hot = t && t.closest && t.closest('a,button,[data-act],[data-xa],.pcard,.sec-card,select,summary,label');
      var txt = t && t.closest && t.closest('input,textarea');
      ring.classList.toggle('hot', !!hot && !txt); ring.classList.toggle('txt', !!txt); dot.classList.toggle('hot', !!hot);
    }
    doc.addEventListener('pointermove', function (ev) {
      if (ev.pointerType && ev.pointerType !== 'mouse') return;
      cx = ev.clientX; cy = ev.clientY; lx = cx; ly = cy; tgt = ev.target;
      if (!started) { started = true; rx = cx; ry = cy; root.classList.add('fx-cur-on'); raf(loop); }
      if (!ptick) { ptick = true; raf(frame); }
    }, { passive: true });
    doc.addEventListener('mouseout', function (ev) { if (!ev.relatedTarget) { tgt = null; untilt(cur); cur = null; unmag(btn); btn = null; ring.classList.remove('hot', 'txt'); root.classList.remove('fx-cur-on'); started = false; } });
    doc.addEventListener('mousedown', function () { ring.classList.add('down'); }); doc.addEventListener('mouseup', function () { ring.classList.remove('down'); });
  }

  /* ───── 4) موجة الضغط ───── */
  doc.addEventListener('pointerdown', function (ev) {
    var b = ev.target.closest && ev.target.closest('.btn:not([disabled])'); if (!b) return;
    var r = b.getBoundingClientRect(), s = Math.max(r.width, r.height) * 2, p = doc.createElement('span');
    p.className = 'fx-rip'; p.style.cssText = 'width:' + s + 'px;height:' + s + 'px;left:' + (ev.clientX - r.left - s / 2) + 'px;top:' + (ev.clientY - r.top - s / 2) + 'px';
    b.appendChild(p); setTimeout(function () { p.remove(); }, 750);
  }, { passive: true });

  /* ───── 5) الطيران إلى السلة ───── */
  doc.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-act=add]'); if (!b || b.disabled || !b.animate) return;
    var cart = $('.iconbtn[href="#/cart"]'); if (!cart) return;
    var card = b.closest('.pcard,.modal'), img = card && card.querySelector('.pimg img, .modal img, img');
    var s = (img || b).getBoundingClientRect(), c = cart.getBoundingClientRect();
    var size = img ? Math.min(72, s.width) : 28, el = doc.createElement('div'); el.className = 'fx-fly';
    if (img && img.currentSrc) el.style.backgroundImage = 'url("' + img.currentSrc.replace(/"/g, '') + '")';
    el.style.cssText += ';width:' + size + 'px;height:' + size + 'px;left:' + (s.left + s.width / 2 - size / 2) + 'px;top:' + (s.top + s.height / 2 - size / 2) + 'px';
    doc.body.appendChild(el);
    var dx = c.left + c.width / 2 - (s.left + s.width / 2), dy = c.top + c.height / 2 - (s.top + s.height / 2);
    var a = el.animate([
      { transform: 'translate(0,0) scale(1)', opacity: 1, offset: 0 },
      { transform: 'translate(' + dx * 0.45 + 'px,' + (dy * 0.45 - 90) + 'px) scale(.7) rotate(-8deg)', opacity: 1, offset: 0.55 },
      { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(.12)', opacity: 0.25, offset: 1 }], { duration: 760, easing: 'cubic-bezier(.5,0,.25,1)' });
    a.onfinish = function () { el.remove(); cart.classList.remove('fx-bump'); void cart.offsetWidth; cart.classList.add('fx-bump'); setTimeout(function () { cart.classList.remove('fx-bump'); }, 600); };
  });

  /* ───── 6) انتقال الصفحات: خروج ناعم ثم دخول ───── */
  var lock = false;
  doc.addEventListener('click', function (ev) {
    if (lock || ev.defaultPrevented || ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target.closest && ev.target.closest('a[href^="#/"]');
    if (!a || a.hasAttribute('data-xa') || a.hasAttribute('data-act') || a.target || a.closest('[role=dialog],.drawer,.modal')) return;
    var h = a.getAttribute('href'), m = $('main'); if (!m || h === location.hash) return;
    ev.preventDefault(); lock = true; m.classList.add('fx-out');
    setTimeout(function () { location.hash = h; setTimeout(function () { lock = false; var mm = $('main'); if (mm) mm.classList.remove('fx-out'); }, 120); }, 170);
  });
  addEventListener('hashchange', function () {
    raf(function () { var m = $('main'); if (!m) return; m.classList.remove('fx-out'); m.classList.remove('fx-enter'); void m.offsetWidth; m.classList.add('fx-enter'); setTimeout(function () { m.classList.remove('fx-enter'); }, 800); scan(); });
  });
})();
