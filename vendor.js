(function () {
'use strict';
const $ = (s, el) => (el || document).querySelector(s);
const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
const e = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const root = $('#root');

const _m = n => { const m = document.querySelector('meta[name=' + n + ']'); return m ? m.content : ''; };
const XSK = _m('xs-k'), XSH = _m('xs-h');
if (XSK.indexOf('__') === 0) { document.documentElement.innerHTML = '<body style="background:#0a0c10;color:#e7ebf0;font:16px sans-serif;display:grid;place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center" dir="rtl"><p>هذه الصفحة تشتغل فقط من خلال السيرفر.<br>شغّل server.py وافتح عنوان الموقع بدل فتح الملف مباشرة.</p></body>'; throw new Error('blocked'); }
if (!XSK || (XSH && XSH.indexOf('__') !== 0 && XSH !== location.host.toLowerCase())) { document.documentElement.innerHTML = '<body style="background:#0a0c10"></body>'; throw new Error('blocked'); }

function toast(msg, err) {
  const t = $('#toast'); t.textContent = String(msg == null ? '' : msg);
  t.className = 'show' + (err ? ' err' : '');
  clearTimeout(toast._t); toast._t = setTimeout(() => t.className = '', err ? 4200 : 2600);
}
async function api(path, body, method) {
  const opt = { method: method || (body !== undefined ? 'POST' : 'GET'), headers: { 'X-Requested-With': 'xs', 'X-XS-K': XSK } };
  if (body !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
  const r = await fetch('/api/vendor/' + path, opt);
  let d = {}; try { d = await r.json(); } catch (x) {}
  if (r.status === 401) { V = null; renderLogin(); throw new Error('auth'); }
  if (!r.ok) throw new Error((d.error_ar || d.error || 'حدث خطأ، حاول مجدداً'));
  return d;
}
const guard = fn => async (...a) => { try { return await fn(...a); } catch (er) { if (er.message !== 'auth') toast(er.message, true); } };

const K = v => { let s = Number(v || 0).toFixed(3); if (s.endsWith('0')) s = s.slice(0, -1); if (s.endsWith('0')) s = s.slice(0, -1); return s + ' د.ك'; };
const U = v => '$' + (Math.abs(v - Math.round(v)) < 1e-9 ? Math.round(v) : Number(v || 0).toFixed(2));
const STL = { new: 'جديد', processing: 'قيد التنفيذ', completed: 'مكتمل', cancelled: 'ملغي' };

/* أيقونات SVG خطية — بدون أي إيموجي */
const ICO = {
  mark: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none"><path d="M12 2.5 20.5 7v10L12 21.5 3.5 17V7L12 2.5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M12 2.5V12M12 12 20.5 7M12 12 3.5 7M12 12v9.5" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" opacity=".55"/></svg>',
  store: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none"><path d="M4 9.5 5 4h14l1 5.5M4 9.5A2 2 0 0 0 6 11.5a2 2 0 0 0 2-2 2 2 0 0 0 2 2 2 2 0 0 0 2-2 2 2 0 0 0 2 2 2 2 0 0 0 2-2 2 2 0 0 0 2-2M4 9.5V19a1 1 0 0 0 1 1h5v-5h4v5h5a1 1 0 0 0 1-1V9.5" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
  orders: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none"><path d="M7 3h10l1 4H6l1-4Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M4 7h16l-1.2 13.1a1 1 0 0 1-1 .9H6.2a1 1 0 0 1-1-.9L4 7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M9.5 11v4M14.5 11v4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
  tx: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none"><path d="M4 8h13m0 0-3.3-3.3M17 8l-3.3 3.3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M20 16H7m0 0 3.3-3.3M7 16l3.3 3.3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  logout: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none"><path d="M9 4H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h3M15 8l4 4-4 4M19 12H9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  lock: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none"><rect x="5" y="10.5" width="14" height="9.5" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5" stroke="currentColor" stroke-width="1.5"/></svg>',
  empty: '<svg viewBox="0 0 24 24" width="30" height="30" fill="none"><path d="M4 9.5 5 4h14l1 5.5M4 9.5V19a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V9.5M4 9.5h16" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" opacity=".6"/></svg>'
};

let V = null;          // معلومات البائع الحالي
let TAB = 'store';     // store | orders | tx
let STORE = null;      // كتالوج المتجر بسعر البائع
let CART = {};         // {option_id: qty}
let VSEC = 0;          // القسم المختار بالمتجر (0 = الكل)

/* ───────── شاشة الدخول ───────── */
function renderLogin(msg) {
  root.innerHTML = '<div class="vlogin-wrap"><div class="vlogin vfade">' +
    '<div class="vmark">' + ICO.mark + '<b class="ltr">Xsto.r8</b></div><small style="display:block;text-align:center;color:var(--mut);margin-top:-18px;margin-bottom:22px">VENDOR CONSOLE</small>' +
    '<div class="vcard">' + (msg ? '<div class="vmsg err">' + e(msg) + '</div>' : '') +
    '<form id="vloginf"><label class="vf">اسم المستخدم</label><input class="vi ltr" name="u" autocomplete="username" autocapitalize="none" required>' +
    '<label class="vf">كلمة المرور</label><input class="vi ltr" type="password" name="p" autocomplete="current-password" required>' +
    '<button class="vbtn block" type="submit" style="margin-top:18px">دخول</button></form></div>' +
    '<p class="vfoot-link">بوابة خاصة بالموردين المعتمدين من Xsto.r8</p></div></div>';
  $('#vloginf').addEventListener('submit', guard(async ev => {
    ev.preventDefault(); const fd = new FormData(ev.target); const btn = ev.target.querySelector('button'); btn.disabled = true;
    try {
      const r = await api('login', { username: fd.get('u'), password: fd.get('p') });
      if (r.must_change) return renderForceChange();
      await boot();
    } finally { btn.disabled = false; }
  }));
}
function renderForceChange() {
  root.innerHTML = '<div class="vlogin-wrap"><div class="vlogin vfade"><div class="vmark">' + ICO.mark + '<b class="ltr">Xsto.r8</b></div>' +
    '<div class="vcard"><h3 style="margin:0 0 4px">تحديث كلمة المرور</h3><p class="vmuted" style="margin:0 0 6px">هذا أول دخول لك — لازم تغيّر كلمة المرور المؤقتة قبل المتابعة.</p>' +
    '<form id="vchf"><label class="vf">كلمة المرور الحالية</label><input class="vi ltr" type="password" name="cur" required>' +
    '<label class="vf">كلمة المرور الجديدة</label><input class="vi ltr" type="password" name="new" minlength="8" required>' +
    '<button class="vbtn block" type="submit" style="margin-top:18px">حفظ والمتابعة</button></form></div></div></div>';
  $('#vchf').addEventListener('submit', guard(async ev => {
    ev.preventDefault(); const fd = new FormData(ev.target); const btn = ev.target.querySelector('button'); btn.disabled = true;
    try {
      const r = await api('password', { current: fd.get('cur'), new: fd.get('new') });
      toast('تم تحديث كلمة المرور');
      V = r.vendor;
      if (V && V.must_change) return renderForceChange();
      if (V) return renderShell();
      await boot();
    } finally { btn.disabled = false; }
  }));
}

/* ───────── إقلاع ───────── */
async function boot() {
  try {
    const r = await api('me');
    V = r.vendor;
    if (V.must_change) return renderForceChange();
    renderShell();
  } catch (x) {
    if (x.message !== 'auth') renderLogin(x.message);
  }
}

/* ───────── الهيكل العام ───────── */
function renderShell() {
  root.innerHTML = '<div class="vshell vfade">' +
    '<div class="vtop"><div class="vmark">' + ICO.mark + '<b class="ltr">Xsto.r8</b></div>' +
    '<div class="vtop-sp"></div><div class="vwho"><b class="ltr">' + e(V.username) + '</b><br><span class="vrank-pill">' + e(V.rank || '—') + '</span></div>' +
    '<button class="vbtn ghost sm icon" id="vlogout" style="margin-inline-start:10px">' + ICO.logout + '<span>خروج</span></button></div>' +
    '<div class="vbal"><div class="vbal-l">الرصيد المتاح</div><div class="vbal-n ltr" id="vbaln">0.000<small>د.ك</small></div></div>' +
    (V.balance_frozen ? '<div class="vmsg err" style="margin:10px 18px 0">رصيدك مجمّد مؤقتاً من الإدارة — تقدر تتصفح المتجر لكن ما تقدر تشتري حالياً. تواصل معنا.</div>' : '') +
    '<div class="vtabs">' +
    '<button class="vtab-btn' + (TAB === 'store' ? ' on' : '') + '" data-t="store">' + ICO.store + '<span>المتجر</span></button>' +
    '<button class="vtab-btn' + (TAB === 'orders' ? ' on' : '') + '" data-t="orders">' + ICO.orders + '<span>طلباتي</span></button>' +
    '<button class="vtab-btn' + (TAB === 'tx' ? ' on' : '') + '" data-t="tx">' + ICO.tx + '<span>الحركات المالية</span></button>' +
    '</div><div class="vmain" id="vmain"></div></div>' +
    '<div class="vcartbar" id="vcartbar"><div class="vcartbar-row"><span class="vmuted" id="vcartcount"></span><div style="flex:1"></div><b class="ltr" id="vcarttot"></b><button class="vbtn sm" id="vcartopen">مراجعة السلة</button></div></div>' +
    '<div class="vsheet-wrap" id="vsheetwrap"><div class="vsheet-bg" id="vsheetbg"></div><div class="vsheet" id="vsheet"><div class="vsheet-grab"></div><button class="vsheet-close" id="vsheetclose">×</button><div id="vsheetbody"></div></div></div>';
  $('#vlogout').addEventListener('click', guard(async () => { await api('logout', {}); V = null; renderLogin(); }));
  $$('.vtab-btn').forEach(b => b.addEventListener('click', () => { TAB = b.dataset.t; renderTabs(); renderTab(); }));
  $('#vsheetbg').addEventListener('click', closeSheet);
  $('#vsheetclose').addEventListener('click', closeSheet);
  $('#vcartopen').addEventListener('click', openCartSheet);
  animateBalance(V.balance);
  renderTab();
}
function renderTabs() { $$('.vtab-btn').forEach(b => b.classList.toggle('on', b.dataset.t === TAB)); }
function animateBalance(to) {
  const el = $('#vbaln'); if (!el) return;
  const from = 0, dur = 650, t0 = performance.now();
  const step = now => {
    const p = Math.min(1, (now - t0) / dur), v = from + (to - from) * (1 - Math.pow(1 - p, 3));
    el.innerHTML = v.toFixed(3) + '<small>د.ك</small>';
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function openSheet(html) { $('#vsheetbody').innerHTML = html; $('#vsheetwrap').classList.add('on'); }
function closeSheet() { $('#vsheetwrap').classList.remove('on'); }

function skRows(n) { return '<div class="vprod">' + Array.from({ length: n }).map(() => '<div class="vsk vsk-row"></div>').join('') + '</div>'; }

/* ───────── المتجر ───────── */
async function renderTab() {
  const m = $('#vmain'); if (!m) return;
  if (TAB === 'store') return renderStore(m);
  if (TAB === 'orders') return renderOrders(m);
  if (TAB === 'tx') return renderTx(m);
}
function topSectionOf(sid) {
  const s = (STORE.sections || []).find(x => x.id === sid);
  if (!s) return sid;
  return s.parent_id ? s.parent_id : s.id;
}
function renderSecTabs(m) {
  const tops = (STORE.sections || []).filter(s => !s.parent_id);
  if (!tops.length) return '';
  const chip = (id, label) => '<button class="vsec-chip' + (VSEC === id ? ' on' : '') + '" data-sec="' + id + '">' + e(label) + '</button>';
  return '<div class="vsecbar">' + chip(0, 'الكل') + tops.map(s => chip(s.id, s.name_ar)).join('') + '</div>';
}
async function renderStore(m) {
  m.innerHTML = skRows(5);
  try { STORE = await api('store'); } catch (x) { return; }
  let prods = (STORE.products || []).filter(p => (p.options || []).length);
  if (!prods.length) { m.innerHTML = '<div class="vempty">' + ICO.empty + '<p>لا توجد منتجات متاحة لرتبتك حالياً.</p></div>'; return; }
  const tabsHtml = renderSecTabs(m);
  const shown = VSEC ? prods.filter(p => topSectionOf(p.section_id) === VSEC) : prods;
  m.innerHTML = tabsHtml + (shown.length ? shown.map(p => '<div class="vprod-h vrise"><b>' + e(p.name_ar) + '</b></div>' +
    '<div class="vprod vrise">' + p.options.map(o => optRow(o, p.images && p.images[0] || '')).join('') + '</div>').join('')
    : '<div class="vempty">' + ICO.empty + '<p>لا توجد منتجات في هذا القسم.</p></div>');
  $$('.vsec-chip', m).forEach(b => b.addEventListener('click', () => { VSEC = +b.dataset.sec; renderStore(m); }));
  syncCartUI();
  $$('.vqty button[data-d]', m).forEach(b => b.addEventListener('click', () => changeQty(+b.dataset.oid, +b.dataset.d)));
}
function optRow(o, img) {
  const q = CART[o.id] || 0;
  const cur = o.price_kwd != null ? K(o.price_kwd) : U(o.price_usd);
  const old = o.vendor_price && (o.old_kwd != null) ? '<span class="old ltr">' + K(o.old_kwd) + '</span>' : '';
  const dis = !o.in_stock;
  return '<div class="vitem vopt" data-opt="' + o.id + '"><img class="vopt-img" src="' + e(img) + '" alt="" loading="lazy">' +
    '<div class="vopt-info"><div class="vopt-nm">' + e(o.label_ar) + (o.vendor_price ? '<span class="vbadge">سعر المورّد</span>' : '') + (dis ? '<span class="vbadge" style="color:var(--bad);border-color:rgba(255,107,107,.3);background:var(--bad-bg)">نفد</span>' : '') + '</div>' +
    '<div class="vopt-pr">' + old + '<span class="cur">' + cur + '</span></div></div>' +
    '<div class="vqty"><button data-oid="' + o.id + '" data-d="-1"' + (dis ? ' disabled' : '') + '>−</button><span>' + q + '</span><button data-oid="' + o.id + '" data-d="1"' + (dis ? ' disabled' : '') + '>+</button></div></div>';
}
function findOpt(oid) { for (const p of (STORE.products || [])) { const o = (p.options || []).find(x => x.id === oid); if (o) return o; } return null; }
function changeQty(oid, d) {
  const o = findOpt(oid); if (!o || !o.in_stock) return;
  const cap = o.max_qty || 1;
  const next = Math.max(0, Math.min(cap, (CART[oid] || 0) + d));
  if (next === 0) delete CART[oid]; else CART[oid] = next;
  const row = $('.vitem[data-opt="' + oid + '"]'); if (row) row.querySelector('.vqty span').textContent = CART[oid] || 0;
  syncCartUI();
}
function cartLines() {
  return Object.keys(CART).map(oid => ({ o: findOpt(+oid), qty: CART[oid] })).filter(x => x.o);
}
function cartTotalKwd() { return cartLines().reduce((s, x) => s + (x.o.price_kwd || 0) * x.qty, 0); }
function syncCartUI() {
  const lines = cartLines(), bar = $('#vcartbar'); if (!bar) return;
  if (!lines.length) { bar.classList.remove('on'); return; }
  bar.classList.add('on');
  $('#vcartcount').textContent = lines.reduce((s, x) => s + x.qty, 0) + ' عنصر';
  $('#vcarttot').textContent = K(cartTotalKwd());
}
function openCartSheet() {
  const lines = cartLines();
  if (!lines.length) return;
  const tot = cartTotalKwd();
  openSheet('<h3 style="margin:0 0 12px">مراجعة الطلب</h3>' +
    lines.map(x => '<div class="vcartline"><div style="flex:1"><div class="vopt-nm">' + e(x.o.label_ar) + '</div><div class="vmuted ltr">' + K(x.o.price_kwd) + ' × ' + x.qty + '</div></div><b class="ltr">' + K(x.o.price_kwd * x.qty) + '</b></div>').join('') +
    '<div class="vcart-tot"><span>الإجمالي</span><b class="ltr">' + K(tot) + '</b></div>' +
    '<p class="vmuted" style="margin:12px 0">سيُخصم المبلغ من رصيدك مباشرة، وسيصلك الكود فوراً بعد تأكيد الطلب.</p>' +
    (V.balance_frozen ? '<div class="vmsg err">رصيدك مجمّد مؤقتاً من الإدارة، تواصل معنا لإتمام الطلب.</div>' : (tot > (V.balance || 0) ? '<div class="vmsg err">رصيدك لا يكفي لإتمام هذا الطلب.</div>' : '')) +
    '<button class="vbtn block" id="vplace"' + (V.balance_frozen || tot > (V.balance || 0) ? ' disabled' : '') + '>تأكيد الطلب</button>');
  $('#vplace').addEventListener('click', guard(async () => {
    const btn = $('#vplace'); btn.disabled = true; btn.textContent = 'جارٍ التنفيذ…';
    const items = lines.map(x => ({ option_id: x.o.id, qty: x.qty }));
    const r = await api('order', { items });
    CART = {}; closeSheet();
    V.balance = r.total_kwd != null ? Math.max(0, (V.balance || 0) - r.total_kwd) : V.balance;
    animateBalance(V.balance);
    openSheet('<h3 style="margin:0 0 10px">تم تنفيذ الطلب</h3><p class="vmuted">رقم الطلب</p><p class="ltr" style="font-family:var(--mono);font-size:18px;font-weight:700">' + e(r.order_no) + '</p>' +
      '<a class="vbtn block" href="' + e(r.invoice_url) + '" target="_blank" rel="noopener" style="margin-top:14px;text-align:center;display:block;text-decoration:none">عرض الفاتورة والكود</a>' +
      '<button class="vbtn ghost block" id="vdoneclose" style="margin-top:10px">تم</button>');
    $('#vdoneclose').addEventListener('click', () => { closeSheet(); renderTab(); });
  }));
}

/* ───────── طلباتي ───────── */
async function renderOrders(m) {
  m.innerHTML = skRows(4);
  let d; try { d = await api('orders'); } catch (x) { return; }
  const rows = d.orders || [];
  if (!rows.length) { m.innerHTML = '<div class="vempty">' + ICO.empty + '<p>لا توجد طلبات بعد.</p></div>'; return; }
  m.innerHTML = rows.map(o => '<div class="vitem vrise"><div class="vrow sb"><b class="ltr">' + e(o.order_no) + '</b><span class="vst ' + (o.status || 'new') + '">' + (STL[o.status] || o.status) + '</span></div>' +
    '<div class="vrow sb" style="margin-top:8px"><span class="vmuted ltr">' + e(o.created_at) + '</span><b class="ltr">' + K(o.total_kwd) + '</b></div>' +
    '<a class="vbtn ghost sm" style="margin-top:10px;display:inline-block;text-decoration:none" href="' + e(o.invoice_url) + '" target="_blank" rel="noopener">عرض الفاتورة والكود</a></div>').join('');
}

/* ───────── الحركات المالية ───────── */
async function renderTx(m) {
  m.innerHTML = skRows(5);
  let d; try { d = await api('tx'); } catch (x) { return; }
  const rows = d.tx || [];
  if (!rows.length) { m.innerHTML = '<div class="vempty">' + ICO.empty + '<p>لا توجد حركات بعد.</p></div>'; return; }
  m.innerHTML = rows.map(t => '<div class="vitem vrow sb vrise"><div><div style="font-size:13.5px">' + e(t.note || '') + '</div><div class="vmuted ltr">' + e(t.at) + '</div></div>' +
    '<b class="vtx-amt ltr ' + (t.amount < 0 ? 'neg' : 'pos') + '">' + (t.amount > 0 ? '+' : '') + K(t.amount) + '</b></div>').join('');
}

boot();
})();
