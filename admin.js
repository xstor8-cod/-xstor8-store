(function () {
'use strict';
const e = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const $ = (s, el) => (el || document).querySelector(s), $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
const root = $('#root');
let me = null, tab = 'dash', sub = null, badges = { orders: 0, req: 0 };
let ordF = { status: '', q: '' }, prodF = { sec: '', q: '' }, statInc = 'completed';
const ST = { new: 'جديد', processing: 'قيد التنفيذ', completed: 'مكتمل', cancelled: 'ملغي' };
const RST = { new: 'جديد', replied: 'تم الرد', closed: 'مغلق', completed: 'مكتمل' };

function toast(m, err) { const t = $('#toast'); const txt = String(m == null ? '' : m).replace(/^\s*[✓✔]\s*/, ''); t.textContent = ''; const ic = document.createElement('span'); ic.className = 'ti'; ic.textContent = err ? '!' : '✓'; const tx = document.createElement('span'); tx.textContent = txt; t.append(ic, tx); t.className = 'show' + (err ? ' err' : ''); t.setAttribute('role', err ? 'alert' : 'status'); clearTimeout(toast._t); toast._t = setTimeout(() => t.className = '', err ? 4200 : 2600); }
async function api(path, body, method) {
  const opt = { method: method || (body !== undefined ? 'POST' : 'GET'), headers: { 'X-Requested-With': 'xs' } };
  if (body !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
  const r = await fetch('/api/admin/' + path, opt); let d = {}; try { d = await r.json(); } catch (x) {}
  if (r.status === 401 && path !== 'login') { me = null; login(); throw new Error('auth'); }
  if (!r.ok) throw new Error(d.error || 'خطأ');
  return d;
}
const U = v => '$' + (Math.abs(v - Math.round(v)) < 1e-9 ? Math.round(v) : Number(v || 0).toFixed(2));
const K = v => { let s = Number(v || 0).toFixed(3); if (s.endsWith('0')) s = s.slice(0, -1); return s + ' د.ك'; };
const money = (o, k) => o.currency === 'KWD' ? K(o['total_kwd']) : U(o['total_usd']);
const payTag = o => o.paid ? '<span class="st completed">مدفوع بالرصيد</span>' : (o.pay_method === 'wallet' ? '' : '<span class="st new">واتساب</span>');
function contactLink(c) { c = (c || '').trim(); if (!c) return ''; if (c[0] === '@') return 'https://t.me/' + c.slice(1); const d = c.replace(/\D/g, ''); return d.length >= 7 ? 'https://wa.me/' + d : ''; }
const guard = fn => async (...a) => { try { return await fn(...a); } catch (er) { if (er.message !== 'auth') toast(er.message, true); } };

/* ───── الدخول ───── */
function login(msg) {
  root.innerHTML = '<div class="login"><div class="logo">Xsto.r8</div><p class="muted" style="text-align:center">لوحة التحكم</p><form class="card" data-f="login">' + (msg ? '<div class="warn">' + e(msg) + '</div>' : '') +
    '<label class="f">اسم المستخدم</label><input class="i ltr" name="u" autocomplete="username" autocapitalize="none" required><label class="f">كلمة المرور</label><input class="i ltr" type="password" name="p" autocomplete="current-password" required><br><button class="btn block" type="submit">دخول</button></form></div>';
}
function forcePw() {
  root.innerHTML = '<div class="login"><div class="logo">Xsto.r8</div><form class="card" data-f="chpw"><div class="warn">لأمان متجرك: اختر اسم مستخدم وكلمة مرور جديدين قبل المتابعة.</div>' + pwFields(true) + '<br><button class="btn block" type="submit">حفظ ومتابعة</button></form></div>';
}
const pwFields = user => (user ? '<label class="f">اسم المستخدم الجديد</label><input class="i ltr" name="user" value="' + e(me ? me.username : '') + '" autocapitalize="none" required>' : '') +
  '<label class="f">كلمة المرور الحالية</label><input class="i ltr" type="password" name="cur" required><label class="f">كلمة المرور الجديدة (8 أحرف على الأقل)</label><input class="i ltr" type="password" name="new" minlength="8" required>';

let aTheme = 'dark'; try { aTheme = localStorage.getItem('xs_admin_theme') === 'light' ? 'light' : 'dark'; } catch (x) {}
function applyATheme() { document.documentElement.setAttribute('data-theme', aTheme); const b = document.querySelector('.bar .thm'); if (b) b.textContent = aTheme === 'light' ? 'داكن' : 'فاتح'; const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = aTheme === 'light' ? '#26262a' : '#0e0e12'; }
applyATheme();
document.addEventListener('click', ev => { if (!ev.target.closest('[data-athm]')) return; aTheme = aTheme === 'light' ? 'dark' : 'light'; try { localStorage.setItem('xs_admin_theme', aTheme); } catch (x) {} applyATheme(); });
async function boot() {
  try { me = await api('me'); } catch (er) { return; }
  if (me.must_change) return forcePw();
  shell(); go('dash');
}
function shell() {
  root.innerHTML = '<div class="bar"><b>Xsto.r8</b><span class="muted" style="color:#aaa">لوحة التحكم</span><span class="sp"></span><button class="thm" data-athm type="button">' + (aTheme === 'light' ? 'داكن' : 'فاتح') + '</button><a href="/" target="_blank">المتجر ↗</a></div><div class="wrap" id="view"></div>' +
    '<div class="nav"><b class="pill"></b>' + [['dash', '📊', 'الرئيسية'], ['orders', '🧾', 'الطلبات'], ['products', '📦', 'المنتجات'], ['customers', '👥', 'العملاء'], ['more', '⚙️', 'المزيد']].map(x => '<button data-a="tab" data-t="' + x[0] + '" id="nv-' + x[0] + '"><span>' + x[1] + '</span>' + x[2] + '</button>').join('') + '</div>';
}
function setBadges() {
  const set = (id, n) => { const b = $('#nv-' + id); if (!b) return; const old = $('i', b); if (old) old.remove(); if (n > 0) b.insertAdjacentHTML('beforeend', '<i>' + n + '</i>'); };
  set('orders', badges.orders); set('more', badges.req);
}
const SKEL = '<div class="skel-wrap" aria-busy="true"><div class="skel sk-h"></div><div class="skel sk-c"></div><div class="skel sk-c"></div><div class="skel sk-c short"></div></div>';
const REDUCE = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
let navBusy = false, navNext = null, enterNext = false;
/* انتقال واحد في كل مرة: آخر نقرة تفوز، ولا يتداخل تحميلان */
async function go(t, s) {
  if (navBusy) { navNext = [t, s]; return; }
  navBusy = true;
  try {
    for (;;) {
      tab = t; sub = s || null; $$('.nav button').forEach(b => b.classList.toggle('on', b.dataset.t === t)); slidePill($('.nav button.on'));
      $('#view').innerHTML = SKEL; window.scrollTo(0, 0); enterNext = true;
      try {
        if (t === 'dash') await vDash(); else if (t === 'orders') await vOrders(); else if (t === 'products') await vProducts(); else if (t === 'customers') await vCustomers(); else await vMore();
      } catch (er) { enterNext = false; if (!navNext) throw er; }
      if (!navNext) break;
      [t, s] = navNext; navNext = null;
    }
  } finally { navBusy = false; enterNext = false; }
}

/* مؤشر التبويب المنزلق: الحافة الأمامية تسبق والخلفية تلحق */
const pillSt = { t: 0, r: 0, b: 0, l: 0, on: false }; let pillRaf = 0;
function slidePill(btn, instant) {
  const box = btn && btn.parentElement, pill = box && box.querySelector('.pill'); if (!pill) return;
  const to = { l: btn.offsetLeft, t: btn.offsetTop, r: box.offsetWidth - (btn.offsetLeft + btn.offsetWidth), b: box.offsetHeight - (btn.offsetTop + btn.offsetHeight) };
  const clip = e2 => 'inset(' + e2.t + 'px ' + e2.r + 'px ' + e2.b + 'px ' + e2.l + 'px round 14px)';
  const paint = () => { pill.style.clipPath = pill.style.webkitClipPath = clip(pillSt); };
  cancelAnimationFrame(pillRaf);
  if (instant || !pillSt.on || REDUCE) { Object.assign(pillSt, to, { on: true }); paint(); return; }
  const fwd = to.t > pillSt.t || to.l > pillSt.l, [lead, trail] = fwd ? ['b', 't'] : ['t', 'b'], from = Object.assign({}, pillSt), t0 = performance.now();
  const ez = k => 1 - Math.pow(1 - k, 3), d = { lead: 360, trail: 550, side: 450 };
  const step = now => {
    const el = now - t0; let busy = false;
    for (const k of ['l', 't', 'r', 'b']) { const du = k === lead ? d.lead : k === trail ? d.trail : d.side, p = Math.min(1, el / du); pillSt[k] = from[k] + (to[k] - from[k]) * ez(p); if (p < 1) busy = true; }
    paint(); if (busy) pillRaf = requestAnimationFrame(step);
  };
  pillRaf = requestAnimationFrame(step);
}
function pillSync() { const b = document.querySelector('.nav button.on'); if (b) slidePill(b, true); }
window.addEventListener('resize', () => pillSync());
const guardGo = guard(go);
function countUp(root) {
  if (REDUCE) return;
  $$('.sc-v', root).forEach(el => {
    const m = /-?\d[\d,]*(\.\d+)?/.exec(el.textContent); if (!m) return;
    const raw = m[0], dec = (raw.split('.')[1] || '').length, to = parseFloat(raw.replace(/,/g, '')); if (!isFinite(to) || Math.abs(to) < 1) return;
    const pre = el.textContent.slice(0, m.index), post = el.textContent.slice(m.index + raw.length), t0 = performance.now(), dur = 750;
    const fmt = n => raw.includes(',') ? n.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : n.toFixed(dec);
    const step = now => { const k = Math.min(1, (now - t0) / dur), ez = 1 - Math.pow(1 - k, 3); el.textContent = pre + fmt(to * ez) + post; if (k < 1) requestAnimationFrame(step); else el.textContent = pre + raw + post; };
    requestAnimationFrame(step);
  });
}
const view = h => { const v = $('#view'); v.innerHTML = h; if (enterNext) { enterNext = false; v.classList.remove('pg-in'); void v.offsetWidth; v.classList.add('pg-in'); countUp(v); } };

/* ───── النوافذ السفلية ───── */
function sheet(title, html) {
  closeSheet(); const ov = document.createElement('div'); ov.className = 'ov'; ov.id = 'sheet';
  ov.innerHTML = '<div class="sheet"><div class="sheet-h"><h3 style="margin:0">' + title + '</h3><button class="btn ghost sm" data-a="close">✕ إغلاق</button></div>' + html + '</div>';
  ov.addEventListener('mousedown', ev => { if (ev.target === ov) closeSheet(); }); document.body.appendChild(ov); document.body.style.overflow = 'hidden'; return ov;
}
function closeSheet() { const s = $('#sheet'); if (s) s.remove(); document.body.style.overflow = ''; }
const SCI = {
  dollar: '<path d="M12 2v20M17 6.5c0-2-2.2-3.5-5-3.5s-5 1.4-5 3.5 2.2 3 5 3.5 5 1.5 5 3.5-2.2 3.5-5 3.5-5-1.5-5-3.5"/>',
  bag: '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
  up: '<path d="m3 17 6-6 4 4 8-8M15 7h6v6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
};
const sic = n => '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + SCI[n] + '</svg>';
const pct = (arr, k) => { if (!arr || arr.length < 2) return null; const c = arr[arr.length - 1][k], p = arr[arr.length - 2][k]; if (!(p > 0)) return null; return (c - p) / p * 100; };
const sc = (title, value, sub, icon, tone, change) => '<div class="glass-card sc ' + tone + '"><div class="row sb"><div><p class="sc-t">' + title + '</p><h2 class="sc-v">' + value + '</h2>' +
  (change == null ? (sub ? '<p class="sc-s">' + sub + '</p>' : '') : '<p class="sc-ch ' + (change >= 0 ? 'up' : 'dn') + '"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="' + (change >= 0 ? 'M7 17 17 7M8 7h9v9' : 'M7 7l10 10M17 8v9H8') + '"/></svg> ' + Math.abs(change).toFixed(1) + '%<span class="sc-s2"> ' + (sub || '') + '</span></p>') +
  '</div><div class="sc-i">' + sic(icon) + '</div></div></div>';
const confirmx = m => window.confirm(m);

/* ───── لوحة الإحصائيات ───── */
async function vDash() {
  const d = await api('stats?include=' + statInc); badges.orders = (d.orders_by_status.new || 0); badges.req = d.new_requests; setBadges();
  const b = (o, k) => '<b>' + U(o[k + '_usd']) + '</b><span class="k">' + K(o[k + '_kwd']) + '</span>';
  const mx = Math.max.apply(null, d.days.map(x => x.sales_usd).concat([1])), mm = Math.max.apply(null, d.months.map(x => x.sales_usd).concat([1]));
  view('<div class="row sb"><h2>الإحصائيات</h2><select class="i" style="width:auto" id="statinc"><option value="completed"' + (statInc === 'completed' ? ' selected' : '') + '>الطلبات المكتملة فقط</option><option value="all"' + (statInc === 'all' ? ' selected' : '') + '>كل الطلبات النشطة</option></select></div>' +
    (d.total.missing ? '<div class="warn">⚠️ ' + d.total.missing + ' عنصر مباع بلا تكلفة شراء مسجلة، لذا الأرباح غير دقيقة. سجّل التكلفة من المنتجات.</div>' : '') +
    '<div class="grid3 sgrid">' +
    sc('مبيعات اليوم', U(d.today.sales_usd), K(d.today.sales_kwd), 'dollar', 'gold', pct(d.days, 'sales_usd')) +
    sc('مبيعات الشهر', U(d.month.sales_usd), K(d.month.sales_kwd), 'dollar', 'gold', pct(d.months, 'sales_usd')) +
    sc('إجمالي المبيعات', U(d.total.sales_usd), K(d.total.sales_kwd), 'bag', 'blue') +
    sc('إجمالي التكاليف', U(d.total.cost_usd), K(d.total.cost_kwd), 'dollar', 'red') +
    sc('صافي الأرباح', U(d.total.profit_usd), K(d.total.profit_kwd), 'up', 'green') +
    sc('أرباح هذا الشهر', U(d.month.profit_usd), K(d.month.profit_kwd), 'up', 'green') +
    sc('عدد الطلبات', d.total.orders, 'الكل: ' + Object.values(d.orders_by_status).reduce((a, c) => a + c, 0), 'bag', 'blue') +
    sc('عدد العملاء', d.customers, '', 'users', 'violet') +
    sc('بانتظار التنفيذ', U(d.pending_usd), K(d.pending_kwd), 'clock', 'gold') + '</div>' +
    vzCard('آخر 30 يوماً', d.days, 'day', true) + vzCard('آخر 12 شهراً', d.months, 'month', false) +
    '<div class="card"><h3>الأكثر مبيعاً</h3>' + (d.top.length ? d.top.map(x => '<div class="li"><span>' + e(x.name) + '</span><b>' + x.qty + ' • ' + U(x.usd) + '</b></div>').join('') : '<div class="muted">لا توجد بيانات بعد</div>') + '</div>' +
    '<p class="muted">الأرباح = المبيعات − تكلفة الشراء المسجلة. الأرباح بالدينار تُحسب بسعر الصرف ' + d.rate + ' للتكلفة.</p>');
}

/* ───── الطلبات ───── */
async function vOrders() {
  const d = await api('orders?limit=100&status=' + ordF.status + '&q=' + encodeURIComponent(ordF.q));
  view('<h2>الطلبات <span class="muted">(' + d.total + ')</span></h2><div class="chips">' + [['', 'الكل'], ['new', 'جديد'], ['processing', 'قيد التنفيذ'], ['completed', 'مكتمل'], ['cancelled', 'ملغي']].map(x => '<button class="chip' + (ordF.status === x[0] ? ' on' : '') + '" data-a="ofilter" data-s="' + x[0] + '">' + x[1] + '</button>').join('') + '</div>' +
    '<input class="i" id="oq" placeholder="بحث: رقم الطلب / الاسم / البريد" value="' + e(ordF.q) + '" style="margin-bottom:10px">' +
    (d.orders.length ? d.orders.map(o => '<div class="card tap ord-c s-' + o.status + '" data-a="order" data-id="' + o.id + '"><div class="row sb"><b class="ltr">' + e(o.order_no) + '</b><span>' + payTag(o) + ' <span class="st ' + o.status + '">' + ST[o.status] + '</span></span></div><div>' + e(o.name) + ' <span class="muted ltr">' + e(o.email) + '</span></div><div class="muted">' + e(o.items_summary) + '</div><div class="row sb"><span class="muted">' + o.created_local + '</span><b>' + money(o) + '</b></div></div>').join('') : '<div class="empty">لا توجد طلبات</div>'));
}
async function orderSheet(id) {
  const o = await api('orders/' + id), cl = contactLink(o.contact), cur = o.currency;
  const up = i => cur === 'KWD' ? K(i.unit_kwd) : U(i.unit_usd);
  const ov = sheet('طلب <span class="ltr">' + e(o.order_no) + '</span>',
    '<div class="card"><div class="row sb"><span>' + payTag(o) + ' <span class="st ' + o.status + '">' + ST[o.status] + '</span></span><span class="muted">' + o.created_local + '</span></div><div class="li"><span>الاسم</span><b>' + e(o.name) + '</b></div><div class="li"><span>البريد</span><a class="lnk ltr" href="mailto:' + e(o.email) + '">' + e(o.email) + '</a></div>' +
    '<div class="li"><span>التواصل</span>' + (cl ? '<a class="lnk ltr" target="_blank" rel="noopener" href="' + e(cl) + '">' + e(o.contact) + ' ↗</a>' : '<b class="ltr">' + e(o.contact) + '</b>') + '</div>' + (o.notes ? '<div class="li"><span>ملاحظات العميل</span><b>' + e(o.notes) + '</b></div>' : '') + '</div>' +
    '<div class="card">' + o.items.map(i => '<div class="li"><span>' + e(i.name_ar) + ' — ' + e(i.label_ar) + ' × ' + i.qty + '</span><b>' + up(i) + '</b></div>').join('') +
    (o.discount_usd ? '<div class="li"><span>خصم ' + e(o.coupon_code || '') + '</span><b>-' + (cur === 'KWD' ? K(o.discount_kwd) : U(o.discount_usd)) + '</b></div>' : '') +
    '<div class="li"><b>الإجمالي (' + cur + ')</b><b style="color:var(--gold-d);font-size:18px">' + money(o) + '</b></div><div class="muted">≈ ' + U(o.total_usd) + ' / ' + K(o.total_kwd) + '</div></div>' +
    '<h3>تغيير الحالة</h3><div class="chips" style="flex-wrap:wrap">' + Object.keys(ST).map(s => '<button class="chip' + (o.status === s ? ' on' : '') + '" data-a="ostatus" data-id="' + id + '" data-s="' + s + '">' + ST[s] + '</button>').join('') + '</div>' +
    '<label class="f">ملاحظات داخلية (لا تظهر للعميل)</label><textarea class="i" id="onotes">' + e(o.admin_notes) + '</textarea><div class="row wrap2" style="margin-top:10px"><button class="btn" data-a="onotes" data-id="' + id + '">حفظ الملاحظات</button>' +
    '<a class="btn ghost" target="_blank" href="' + e(o.invoice_url) + '">🧾 الفاتورة</a><button class="btn ghost" data-a="oresend" data-id="' + id + '">📧 إعادة إرسال الفاتورة</button>' + (o.status === 'cancelled' ? '<button class="btn red" data-a="odel" data-id="' + id + '">حذف</button>' : '') + '</div>' +
    '<p class="muted">حالة البريد: ' + e({ sent: '✅ أُرسلت', failed: '❌ فشل الإرسال', not_configured: '⚠️ البريد غير مفعّل (الإعدادات)', pending: '⏳ قيد الإرسال' }[o.email_status] || o.email_status) + (o.outbox[0] && o.outbox[0].error ? ' — ' + e(o.outbox[0].error) : '') + '</p>');
  loadOrderDelivery(ov, id, o);
}

/* ───── المنتجات ───── */
let PD = null;
async function vProducts() {
  const [p, s] = await Promise.all([api('products'), api('sections')]); PD = { products: p.products, rate: p.rate, secs: s };
  renderProducts();
}
const secName = id => { const s = PD.secs.find(x => x.id === id); if (!s) return ''; const par = PD.secs.find(x => x.id === s.parent_id); return (par ? par.name_ar + ' › ' : '') + s.name_ar; };
const leafSecs = () => PD.secs.filter(s => s.kind === 'products' && !PD.secs.some(c => c.parent_id === s.id));
function renderProducts() {
  const q = prodF.q.toLowerCase(), list = PD.products.filter(p => (!prodF.sec || String(p.section_id) === prodF.sec) && (!q || (p.name_ar + p.name_en).toLowerCase().includes(q)));
  view('<div class="row sb"><h2>المنتجات <span class="muted">(' + list.length + ')</span></h2><button class="btn" data-a="pnew">＋ منتج</button></div>' +
    '<div class="grid2" style="margin-bottom:10px"><input class="i" id="pq" placeholder="بحث…" value="' + e(prodF.q) + '"><select class="i" id="psec"><option value="">كل الأقسام</option>' + PD.secs.filter(s => s.kind === 'products').map(s => '<option value="' + s.id + '"' + (String(s.id) === prodF.sec ? ' selected' : '') + '>' + e(secName(s.id)) + '</option>').join('') + '</select></div>' +
    (list.length ? list.map(p => '<div class="card"><div class="row sb"><div style="flex:1"><b>' + e(p.name_ar) + '</b>' + (p.status === 'sold' ? ' <span class="st cancelled">مباع</span>' : '') + '<div class="muted">' + e(secName(p.section_id)) + '</div></div>' +
      '<label class="sw"><input type="checkbox" data-a="pvis" data-id="' + p.id + '"' + (p.visible ? ' checked' : '') + '><s></s></label></div><div style="margin:6px 0">' +
      p.options.map(o => '<span class="st ' + (o.visible ? 'new' : 'closed') + '" style="margin:2px">' + e(o.label_ar) + ' · ' + (o.price_usd != null ? U(o.price_usd) : '—') + (o.price_kwd != null ? ' / ' + K(o.price_kwd) : '') + (o.stock != null ? ' · مخزون ' + o.stock : '') + '</span>').join('') + '</div><button class="btn ghost sm" data-a="pedit" data-id="' + p.id + '">✏️ تعديل</button></div>').join('') : '<div class="empty">لا توجد منتجات</div>'));
}
function optBox(o) {
  o = o || { label_ar: '', visible: 1 };
  return '<div class="optbox" data-oid="' + (o.id || '') + '"><div class="row sb"><b>خيار / مدة</b><button type="button" class="btn red sm" data-a="odelopt">حذف</button></div><div class="grid2"><div><label class="f">الاسم (عربي) *</label><input class="i" data-k="label_ar" value="' + e(o.label_ar) + '" placeholder="شهر"></div><div><label class="f">الاسم (إنجليزي)</label><input class="i ltr" data-k="label_en" value="' + e(o.label_en || '') + '" placeholder="1 month"></div>' +
    '<div><label class="f">السعر $ (USD)</label><input class="i ltr" data-k="price_usd" inputmode="decimal" value="' + (o.price_usd ?? '') + '"></div><div><label class="f">السعر د.ك (فارغ = تلقائي بسعر الصرف)</label><input class="i ltr" data-k="price_kwd" inputmode="decimal" value="' + (o.price_kwd ?? '') + '"></div>' +
    '<div><label class="f">السعر القديم $ (يظهر مشطوباً)</label><input class="i ltr" data-k="old_price_usd" inputmode="decimal" value="' + (o.old_price_usd ?? '') + '"></div><div><label class="f">السعر القديم د.ك</label><input class="i ltr" data-k="old_price_kwd" inputmode="decimal" value="' + (o.old_price_kwd ?? '') + '"></div>' +
    '<div><label class="f">تكلفة الشراء $ (للأرباح)</label><input class="i ltr" data-k="cost_usd" inputmode="decimal" value="' + (o.cost_usd ?? '') + '"></div><div><label class="f">المخزون (فارغ = غير محدود)</label><input class="i ltr" data-k="stock" inputmode="numeric" value="' + (o.stock ?? '') + '"></div>' +
    '<div><label class="f">سعر البائع $ (فارغ = لا يوجد خصم بائع)</label><input class="i ltr" data-k="reseller_price_usd" inputmode="decimal" value="' + (o.reseller_price_usd ?? '') + '"></div><div><label class="f">سعر البائع د.ك</label><input class="i ltr" data-k="reseller_price_kwd" inputmode="decimal" value="' + (o.reseller_price_kwd ?? '') + '"></div>' +
    '<div><label class="f">خصم %</label><input class="i ltr" data-k="sale_percent" inputmode="decimal" value="' + (o.sale_percent ?? '') + '"></div><div></div><div><label class="f">بداية الخصم</label><input class="i ltr" type="datetime-local" data-k="sale_start" value="' + e(o.sale_start || '') + '"></div><div><label class="f">نهاية الخصم</label><input class="i ltr" type="datetime-local" data-k="sale_end" value="' + e(o.sale_end || '') + '"></div></div>' +
    '<div class="row" style="margin-top:10px"><label class="sw"><input type="checkbox" data-k="visible"' + (o.visible ? ' checked' : '') + '><s></s></label><span>ظاهر للزبائن</span></div></div>';
}
function productSheet(id) {
  const p = id ? PD.products.find(x => x.id === id) : { section_id: (leafSecs()[0] || {}).id, images: [], options: [{ label_ar: 'شهر', visible: 1 }], visible: 1, status: 'available', sort: 0 };
  let imgs = (p.images || []).slice();
  const ov = sheet(id ? 'تعديل منتج' : 'منتج جديد', '<form data-f="product" data-id="' + (id || '') + '"><label class="f">القسم</label><select class="i" name="section_id">' + PD.secs.filter(s => s.kind === 'products').map(s => '<option value="' + s.id + '"' + (s.id === p.section_id ? ' selected' : '') + '>' + e(secName(s.id)) + '</option>').join('') + '</select>' +
    '<div class="grid2"><div><label class="f">اسم المنتج (عربي) *</label><input class="i" name="name_ar" required value="' + e(p.name_ar || '') + '"></div><div><label class="f">الاسم (إنجليزي)</label><input class="i ltr" name="name_en" value="' + e(p.name_en || '') + '"></div></div>' +
    '<label class="f">الوصف (عربي) — كل سطر نقطة مستقلة</label><textarea class="i" name="desc_ar">' + e(p.desc_ar || '') + '</textarea><label class="f">الوصف (إنجليزي)</label><textarea class="i ltr" name="desc_en">' + e(p.desc_en || '') + '</textarea>' +
    '<label class="f">تنبيه المخاطر (عربي) — يظهر في صندوق تنبيه</label><textarea class="i" name="notice_ar" style="min-height:70px">' + e(p.notice_ar || '') + '</textarea><label class="f">التنبيه (إنجليزي)</label><textarea class="i ltr" name="notice_en" style="min-height:70px">' + e(p.notice_en || '') + '</textarea>' +
    '<div class="grid2"><div><label class="f">شارة (مثال: الأكثر طلباً)</label><input class="i" name="badge" maxlength="30" value="' + e(p.badge || '') + '"></div><div><label class="f">الحالة</label><select class="i" name="status"><option value="available"' + (p.status !== 'sold' ? ' selected' : '') + '>متوفر</option><option value="sold"' + (p.status === 'sold' ? ' selected' : '') + '>مباع</option></select></div><div><label class="f">الترتيب (الأصغر أولاً)</label><input class="i ltr" name="sort" inputmode="numeric" value="' + (p.sort || 0) + '"></div>' +
    '<div class="row" style="margin-top:28px"><label class="sw"><input type="checkbox" name="visible"' + (p.visible ? ' checked' : '') + '><s></s></label><span>ظاهر في المتجر</span></div></div>' +
    '<label class="f">صور المنتج</label><p class="muted" style="margin:0 0 6px">＋ لإضافة صورة جديدة · ✕ لحذف صورة · اضغط على صورة لجعلها الرئيسية (الأولى بإطار ذهبي)</p><div class="thumbs" id="thumbs"></div><input type="file" id="imgfile" accept="image/*" multiple hidden>' +
    '<h3 style="margin-top:16px">الخيارات والأسعار</h3><div id="opts">' + (p.options || []).map(optBox).join('') + '</div><button type="button" class="btn ghost" data-a="addopt">＋ إضافة خيار / مدة</button>' +
    '<p class="muted">سعر الصرف الحالي: 1$ = ' + PD.rate + ' د.ك. إذا تركت سعر الدينار فارغاً يُحسب تلقائياً ويظهر بعلامة ≈ ؛ اكتب سعراً ثابتاً لتثبيته.</p>' +
    '<div class="row" style="margin-top:14px"><button class="btn" type="submit" style="flex:1">💾 حفظ</button>' + (id ? '<button type="button" class="btn red" data-a="pdel" data-id="' + id + '">حذف</button>' : '') + '</div></form>');
  const draw = () => { $('#thumbs', ov).innerHTML = imgs.map((u, i) => '<div class="th" style="' + (i === 0 ? 'border:2px solid var(--gold)' : '') + '"><img src="' + e(u) + '" alt="" data-a="mkmain" data-i="' + i + '" style="cursor:pointer"><button type="button" data-a="rmimg" data-i="' + i + '">✕</button></div>').join('') + '<button type="button" class="up" data-a="pickimg">＋</button>'; };
  draw(); ov._imgs = imgs; ov._draw = draw;
  $('#imgfile', ov).addEventListener('change', guard(async ev => { for (const f of ev.target.files) { if (imgs.length >= 8) break; toast('جارٍ رفع الصورة…'); imgs.push(await uploadImage(f)); draw(); } ev.target.value = ''; toast('✓ تم الرفع'); }));
}
function drawToJpeg(w, h, drawFn) {
  const mx = 1400, k = Math.min(1, mx / Math.max(w, h)), c = document.createElement('canvas');
  c.width = Math.round(w * k); c.height = Math.round(h * k);
  const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); drawFn(x, c.width, c.height);
  return c.toDataURL('image/jpeg', 0.86);
}
function readImageViaFileReader(file) {
  return new Promise((res, rej) => {
    if (typeof FileReader === 'undefined') return rej(new Error('متصفحك لا يدعم رفع الصور حالياً. أغلق المتصفح بالكامل وافتحه من جديد، أو حدّث نظام الجهاز، ثم أعد المحاولة.'));
    const fr = new FileReader(); fr.onerror = () => rej(new Error('تعذر قراءة الملف')); fr.onload = () => { const im = new Image(); im.onerror = () => rej(new Error('ملف صورة غير صالح')); im.onload = () => {
      res(drawToJpeg(im.width, im.height, (x, w, h) => x.drawImage(im, 0, 0, w, h))); }; im.src = fr.result; }; fr.readAsDataURL(file);
  });
}
function readImage(file) {
  if (typeof createImageBitmap === 'function') {
    return createImageBitmap(file).then(bmp => {
      const url = drawToJpeg(bmp.width, bmp.height, (x, w, h) => x.drawImage(bmp, 0, 0, w, h));
      if (bmp.close) bmp.close();
      return url;
    }).catch(() => readImageViaFileReader(file));
  }
  return readImageViaFileReader(file);
}
async function uploadImage(file) { const data = await readImage(file); return (await api('upload', { data })).url; }
function collectProduct(form) {
  const fd = Object.fromEntries(new FormData(form)), ov = $('#sheet');
  const opts = $$('.optbox', form).map(b => { const o = { id: b.dataset.oid ? +b.dataset.oid : undefined }; $$('[data-k]', b).forEach(i => { o[i.dataset.k] = i.type === 'checkbox' ? i.checked : i.value; }); return o; });
  return Object.assign({}, fd, { section_id: +fd.section_id, visible: !!form.visible.checked, images: ov._imgs, options: opts });
}

/* ───── العملاء ───── */
async function vCustomers(q) {
  const d = await api('customers?q=' + encodeURIComponent(q || ''));
  view('<h2>العملاء <span class="muted">(' + d.length + ')</span></h2><input class="i" id="cq" placeholder="بحث بالاسم أو البريد" value="' + e(q || '') + '" style="margin-bottom:10px">' +
    (d.length ? d.map(c => '<div class="card tap cust-c" data-a="cust" data-id="' + c.id + '"><span class="av">' + e((c.name || '?').trim().charAt(0).toUpperCase()) + '</span><div class="cb"><div class="row sb"><b>' + e(c.name) + '</b><b class="gold-n">' + U(c.spent_usd) + '</b></div><div class="muted ltr">' + e(c.email) + '</div><div class="row sb"><span class="muted ltr">' + e(c.contact) + '</span><span class="pill-n">' + c.orders + ' طلب</span></div></div></div>').join('') : '<div class="empty">لا يوجد عملاء بعد</div>'));
}
async function custSheet(id) {
  const c = await api('customers/' + id), cl = contactLink(c.contact);
  sheet(e(c.name), '<div class="card"><div class="li"><span>البريد</span><a class="lnk ltr" href="mailto:' + e(c.email) + '">' + e(c.email) + '</a></div><div class="li"><span>التواصل</span>' + (cl ? '<a class="lnk ltr" target="_blank" rel="noopener" href="' + e(cl) + '">' + e(c.contact) + ' ↗</a>' : '<b class="ltr">' + e(c.contact) + '</b>') + '</div><div class="li"><span>منذ</span><b>' + e(c.created_at.slice(0, 10)) + '</b></div></div><h3>سجل المشتريات</h3>' +
    c.orders.map(o => '<div class="card tap" data-a="order" data-id="' + o.id + '"><div class="row sb"><b class="ltr">' + e(o.order_no) + '</b><span class="st ' + o.status + '">' + ST[o.status] + '</span></div><div class="muted">' + e(o.items_summary) + '</div><div class="row sb"><span class="muted">' + o.created_local + '</span><b>' + money(o) + '</b></div></div>').join(''));
}

/* ───── المزيد ───── */
async function vMore() {
  if (!sub) {
    const [st, pays, vreqs] = await Promise.all([api('stats'), api('payments?status=pending'), api('vendor-requests?status=pending')]);
    badges.req = st.new_requests; badges.orders = st.orders_by_status.new || 0; setBadges();
    const item = (k, ic, t, d, n) => '<div class="card tap row sb" data-a="sub" data-s="' + k + '"><div><b>' + ic + ' ' + t + '</b><div class="muted">' + d + '</div></div>' + (n ? '<span class="st new">' + n + '</span>' : '<span>‹</span>') + '</div>';
    return view('<h2>المزيد</h2>' + item('coupons', '🏷️', 'كوبونات الخصم', 'إنشاء وإدارة الكوبونات') + item('sales', '🔥', 'عروض الخصم', 'خصم بنسبة مئوية على منتجات أو أقسام') + item('requests', '✉️', 'الطلبات الخاصة وعروض الحسابات', 'طلبات العملاء الواردة', st.new_requests) +
      item('delivery', '📦', 'التسليم والحسابات', 'كود التفعيل بعد الشراء + مخزون الحسابات (إيميل/باسورد/ملاحظة)') + item('auctions', '🔨', 'المزاد', 'إضافة عناصر وتحديد الفتح والإغلاق وقيمة المزايدة') + item('codes', '🎟️', 'أكواد شحن الرصيد', 'إنشاء أكواد عشوائية بمبلغ تحدده ليشحن بها الزبون رصيده') + item('members', '👤', 'أرصدة الزبائن', 'عدد الحسابات والأرصدة وسجل كل زبون وبحث بالـ ID') + item('payments', '💳', 'طلبات الدفع المخصص', 'عميل يحدد مبلغاً مقابل شي معيّن (طلب خاص/خدمة) — منفصل تماماً عن رصيد المحفظة', pays.payments.length) +
      item('vendors', '🏪', 'الموردون (البائعون الرسميون)', 'طلبات الانضمام، حسابات الموردين، الرتب وأسعار كل رتبة', vreqs.requests.length) +
      item('sections', '🗂️', 'الأقسام', 'الأقسام الرئيسية والفرعية وصورها') + item('settings', '⚙️', 'إعدادات المتجر', 'التواصل، العملة، الشروط، البريد، الشعار') + item('backup', '💾', 'النسخ الاحتياطي والتصدير', 'تنزيل نسخة كاملة أو ملف الطلبات') + item('loginlog', '🛡️', 'محاولات الدخول', 'من حاول الدخول، من وين، وأي جهاز — بدون كلمات المرور') + item('account', '🔐', 'حسابي', 'تغيير اسم المستخدم وكلمة المرور') +
      '<button class="btn red block" data-a="logout">تسجيل الخروج</button>');
  }
  const back = '<button class="btn ghost sm" data-a="tab" data-t="more">‹ رجوع</button>';
  if (sub === 'coupons') { const d = await api('coupons'); return view(back + '<div class="row sb"><h2>الكوبونات</h2><button class="btn" data-a="cnew">＋ كوبون</button></div>' + (d.length ? d.map(c => '<div class="card tap" data-a="cedit" data-id="' + c.id + '"><div class="row sb"><b class="ltr">' + e(c.code) + '</b><span class="st ' + (c.active ? 'completed' : 'closed') + '">' + (c.active ? 'فعّال' : 'موقوف') + '</span></div><div>' + (c.type === 'percent' ? c.value + '%' : U(c.value)) + '</div><div class="muted">استُخدم ' + c.used + (c.max_uses ? ' / ' + c.max_uses : '') + (c.start_at ? ' • من ' + c.start_at.replace('T', ' ') : '') + (c.end_at ? ' • حتى ' + c.end_at.replace('T', ' ') : '') + '</div></div>').join('') : '<div class="empty">لا توجد كوبونات</div>')); }
  if (sub === 'sales') { const p = await api('products'), s = await api('sections'); PD = { products: p.products, secs: s, rate: p.rate }; return view(back + '<h2>عروض الخصم</h2><form class="card" data-f="sale"><label class="f">النطاق</label><select class="i" name="scope" id="sscope"><option value="all">كل المنتجات</option><option value="section">قسم محدد</option><option value="products">منتجات محددة</option></select>' +
    '<div id="sscopebox"></div><div class="grid2"><div><label class="f">نسبة الخصم %</label><input class="i ltr" name="percent" inputmode="decimal" required></div><div></div><div><label class="f">بداية العرض (اختياري)</label><input class="i ltr" type="datetime-local" name="start"></div><div><label class="f">نهاية العرض (اختياري)</label><input class="i ltr" type="datetime-local" name="end"></div></div>' +
    '<div class="row" style="margin-top:12px"><button class="btn" type="submit" style="flex:1">تطبيق الخصم</button><button type="button" class="btn red" data-a="saleclear">إلغاء الخصومات</button></div><p class="muted">يُعرض السعر القديم مشطوباً والسعر الجديد تلقائياً خلال مدة العرض، ويعود السعر الأصلي بعد انتهائه. لتحديد سعر قديم/جديد يدوياً استخدم خيارات المنتج.</p></form>'); }
  if (sub === 'requests') { const d = await api('requests'); return view(back + '<h2>الطلبات الخاصة</h2>' + (d.length ? d.map(r => { const cl = contactLink(r.contact); return '<div class="card"><div class="row sb"><b>' + ({ account: 'عرض حساب للبيع' }[r.kind] || e(r.kind)) + '</b><span class="st ' + r.status + '">' + RST[r.status] + '</span></div><div class="muted">' + e(r.created_at.slice(0, 16)) + ' • ' + e(r.name || 'بدون اسم') + '</div><p style="white-space:pre-wrap">' + e(r.message) + '</p>' + reqExtraHtml(r) + (r.status === 'completed' && r.sale != null ? '<div class="card" style="background:rgba(111,174,131,.1)"><div class="li"><span>سعر البيع</span><b>' + (r.cur === 'USD' ? U(r.sale) : K(r.sale)) + '</b></div><div class="li"><span>التكلفة</span><b>' + (r.cur === 'USD' ? U(r.cost) : K(r.cost)) + '</b></div><div class="li"><span>الربح</span><b style="color:var(--ok,#2f7d4f)">' + (r.cur === 'USD' ? U(r.sale - r.cost) : K(r.sale - r.cost)) + '</b></div><button class="btn ghost sm" data-a="rdone" data-id="' + r.id + '" data-sale="' + r.sale + '" data-cost="' + r.cost + '" data-cur="' + (r.cur || 'KWD') + '">تعديل المبلغ</button></div>' : '') + '<div class="row wrap2">' + (r.email ? '<a class="lnk ltr" href="mailto:' + e(r.email) + '">' + e(r.email) + '</a>' : '') + (r.contact ? (cl ? '<a class="lnk ltr" target="_blank" rel="noopener" href="' + e(cl) + '">' + e(r.contact) + ' ↗</a>' : '<span class="ltr">' + e(r.contact) + '</span>') : '') + '</div><div class="row wrap2" style="margin-top:8px">' + ['new', 'replied', 'completed', 'closed'].map(s => '<button class="chip' + (r.status === s ? ' on' : '') + '" data-a="rstatus" data-id="' + r.id + '" data-s="' + s + '">' + RST[s] + '</button>').join('') + '<button class="btn red sm" data-a="rdel" data-id="' + r.id + '">حذف</button></div></div>'; }).join('') : '<div class="empty">لا توجد طلبات</div>')); }
  if (sub === 'sections') {
    const d = await api('sections'); PD = Object.assign({ products: [], rate: 0.307 }, PD || {}, { secs: d });
    const th = s => '<div class="th" style="width:54px;height:54px;flex:none;display:flex;align-items:center;justify-content:center;font-size:26px">' + (s.image ? '<img src="' + e(s.image) + '" alt="">' : e(s.icon || '📁')) + '</div>';
    const vis = s => '<span class="st ' + (s.visible ? 'completed' : 'closed') + '">' + (s.visible ? 'ظاهر' : 'مخفي') + '</span>';
    const info = s => (s.kind === 'custom' ? 'نموذج طلب خاص' : s.products + ' منتج');
    const tops = d.filter(s => !s.parent_id);
    const arr = (s, i, n) => '<span class="mv"><button class="btn ghost sm" data-a="smove" data-id="' + s.id + '" data-d="-1" aria-label="أعلى"' + (i === 0 ? ' disabled' : '') + '>▲</button><button class="btn ghost sm" data-a="smove" data-id="' + s.id + '" data-d="1" aria-label="أسفل"' + (i === n - 1 ? ' disabled' : '') + '>▼</button></span>';
    return view(back + '<div class="row sb"><h2>الأقسام</h2><button class="btn" data-a="snew">＋ قسم رئيسي</button></div><p class="muted" style="margin:0 0 10px">كل قسم رئيسي له صورة وأيقونة، وتضيف داخله الأقسام الفرعية التي تريدها.</p>' +
      tops.map((t, ti) => { const kids = d.filter(c => c.parent_id === t.id);
        return '<div class="card"><div class="row sb" style="gap:12px">' + th(t) + '<div style="flex:1"><b>' + e(t.name_ar) + '</b><div class="muted">' + (kids.length ? kids.length + ' قسم فرعي' : info(t)) + '</div></div>' + vis(t) + arr(t, ti, tops.length) + '<button class="btn ghost sm" data-a="sedit" data-id="' + t.id + '" data-s=\'' + e(JSON.stringify(t)) + '\'>✏️ تعديل</button></div>' +
          kids.map((k, ki) => '<div class="row sb" style="gap:10px;margin-top:10px;padding:8px 10px;border:1px solid var(--line);border-radius:12px">' + th(k).replace('54px', '40px').replace('54px', '40px') + '<div style="flex:1"><b>' + e(k.name_ar) + '</b><div class="muted">' + info(k) + '</div></div>' + vis(k) + arr(k, ki, kids.length) + '<button class="btn ghost sm" data-a="sedit" data-id="' + k.id + '" data-s=\'' + e(JSON.stringify(k)) + '\'>✏️</button></div>').join('') +
          '<button class="btn ghost" style="width:100%;margin-top:12px" data-a="snew" data-p="' + t.id + '">＋ إضافة قسم فرعي داخل «' + e(t.name_ar) + '»</button></div>'; }).join(''));
  }
  if (sub === 'delivery') return vDelivery(back);
  if (sub === 'auctions') return vAuctions(back);
  if (sub === 'members') return vMembers(back);
  if (sub === 'codes') return vCodes(back);
  if (sub === 'settings') { const s = await api('settings'); return view(back + '<h2>إعدادات المتجر</h2>' + settingsForm(s)); }
  if (sub === 'backup') { const d = await api('backups'); return view(back + '<h2>النسخ الاحتياطي</h2><div class="ok">يُنشأ نسخ احتياطي تلقائي كل 24 ساعة (يُحتفظ بآخر 14 نسخة) على الخادم. نزّل نسخة دورياً إلى جهازك للأمان.</div><div class="row wrap2"><button class="btn" data-a="bknew">＋ إنشاء نسخة الآن</button><a class="btn ghost" href="/api/admin/export/orders.csv">⬇️ تصدير الطلبات CSV</a></div><br>' +
    (d.length ? d.map(b => '<div class="card row sb"><div><b class="ltr">' + e(b.name) + '</b><div class="muted">' + e(b.time) + ' • ' + (b.size / 1024).toFixed(0) + ' KB</div></div><a class="btn ghost sm" href="/api/admin/backups/' + e(b.name) + '">تنزيل</a></div>').join('') : '<div class="empty">لا توجد نسخ</div>')); }
  if (sub === 'loginlog') return vLoginLog(back);
  if (sub === 'payments') return vPayments(back);
  if (sub === 'vendors') return vVendors(back);
  if (sub === 'account') return view(back + '<h2>حسابي</h2><form class="card" data-f="chpw">' + pwFields(true) + '<br><button class="btn" type="submit">تغيير</button></form>');
}
async function vLoginLog(back) {
  const d = await api('login-log');
  const row = r => {
    const kindLbl = r.kind === 'admin' ? 'لوحة الإدارة' : 'حساب عميل';
    const st = r.success ? '<span class="st completed">نجح</span>' : '<span class="st closed">فشل</span>';
    const q = ((r.username || '') + ' ' + (r.ip || '') + ' ' + (r.device || '')).toLowerCase();
    return '<div class="card llrow" data-q="' + e(q) + '" data-k="' + r.kind + '"><div class="row sb"><b class="ltr">' + e(r.username || '—') + '</b>' + st + '</div>' +
      '<div class="muted">' + kindLbl + ' • ' + e(r.device || 'غير معروف') + '</div>' +
      '<div class="muted ltr" style="direction:ltr;text-align:right">IP: ' + e(r.ip || '—') + '</div>' +
      '<div class="muted">' + e(r.created_at || '') + ' UTC</div></div>';
  };
  return view(back + '<h2>محاولات الدخول</h2>' +
    '<p class="muted" style="margin:0 0 12px">آخر 400 محاولة دخول للوحة الإدارة وحسابات العملاء: الاسم/الإيميل المُدخَل، عنوان IP، نوع الجهاز والمتصفح، والنتيجة — بدون أي تخزين لكلمات المرور.</p>' +
    '<div class="row" style="gap:8px;margin-bottom:12px"><button class="btn ghost sm" data-a="llfilter" data-k="all">الكل</button><button class="btn ghost sm" data-a="llfilter" data-k="admin">لوحة الإدارة</button><button class="btn ghost sm" data-a="llfilter" data-k="member">حسابات العملاء</button></div>' +
    '<input class="i" id="llsearch" type="search" placeholder="بحث بالإيميل/الاسم أو IP أو الجهاز" autocomplete="off" style="margin-bottom:12px">' +
    '<div id="lllist">' + (d.length ? d.map(row).join('') : '<div class="empty">لا توجد محاولات مسجّلة بعد</div>') + '</div><div class="empty" id="llnone" style="display:none">لا توجد نتائج</div>');
}
let llKind = 'all';
function llApply() {
  const qi = document.getElementById('llsearch');
  const q = qi ? qi.value.trim().toLowerCase() : '';
  let n = 0;
  document.querySelectorAll('#lllist .llrow').forEach(r => {
    const okK = llKind === 'all' || r.dataset.k === llKind;
    const okQ = !q || r.dataset.q.indexOf(q) > -1;
    const ok = okK && okQ; r.style.display = ok ? '' : 'none'; if (ok) n++;
  });
  const z = document.getElementById('llnone'); if (z) z.style.display = n ? 'none' : '';
}
document.addEventListener('input', ev => { if (ev.target.id === 'llsearch') llApply(); });
document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-a="llfilter"]'); if (!el) return;
  llKind = el.dataset.k; llApply();
});
let payFilter = 'pending';
let vendTab = 'requests', vendReqFilter = 'pending', vendPriceRank = 0;
async function vPayments(back) {
  const d = await api('payments?status=' + payFilter);
  const row = r => {
    const st = { pending: ['st new', 'قيد المراجعة'], paid: ['st completed', 'تم الاستلام'], rejected: ['st closed', 'مرفوض'] }[r.status] || ['st', r.status];
    return '<div class="card"><div class="row sb"><b class="ltr">' + e(r.amount_kwd) + ' د.ك</b><span class="' + st[0] + '">' + st[1] + '</span></div>' +
      '<div class="muted">' + e(r.member_name || '') + ' • <span class="ltr">' + e(r.member_email || '') + '</span></div>' +
      '<div style="margin:6px 0">' + e(r.purpose) + '</div>' +
      '<div class="muted">' + e(r.created_local) + (r.reviewed_local ? ' • راجعها ' + e(r.reviewed_by || '') + ' في ' + e(r.reviewed_local) : '') + '</div>' +
      (r.status === 'rejected' && r.admin_note ? '<div class="muted" style="font-size:12px">السبب: ' + e(r.admin_note) + '</div>' : '') +
      (r.status === 'pending' ? '<div class="row wrap2" style="margin-top:8px"><button class="btn sm" data-a="paymark" data-id="' + r.id + '">✓ تم استلام المبلغ</button><button class="btn red sm" data-a="payreject" data-id="' + r.id + '">رفض</button></div>' : '') + '</div>';
  };
  return view(back + '<h2>طلبات الدفع المخصص</h2>' +
    '<p class="muted" style="margin:0 0 12px">عميل يحدد مبلغاً مقابل شي معيّن (طلب خاص أو خدمة) ويرسل طلب دفع — هذا منفصل تماماً عن رصيد المحفظة ولا يضيف أو يخصم أي رصيد تلقائياً.</p>' +
    '<div class="row" style="gap:8px;margin-bottom:12px"><button class="btn ghost sm' + (payFilter === 'pending' ? ' on' : '') + '" data-a="payfilter" data-s="pending">قيد المراجعة</button><button class="btn ghost sm' + (payFilter === 'paid' ? ' on' : '') + '" data-a="payfilter" data-s="paid">تم الاستلام</button><button class="btn ghost sm' + (payFilter === 'rejected' ? ' on' : '') + '" data-a="payfilter" data-s="rejected">مرفوض</button></div>' +
    (d.payments.length ? d.payments.map(row).join('') : '<div class="empty">لا توجد طلبات</div>'));
}

async function vVendors(back) {
  const tabs = [['requests', 'طلبات الانضمام'], ['accounts', 'حسابات الموردين'], ['ranks', 'الرتب'], ['pricing', 'أسعار الرتب']];
  const tabsHtml = '<div class="row wrap2" style="gap:8px;margin-bottom:12px">' + tabs.map(t => '<button class="btn ghost sm' + (vendTab === t[0] ? ' on' : '') + '" data-a="vtab" data-s="' + t[0] + '">' + t[1] + '</button>').join('') + '</div>';
  const head = back + '<h2>الموردون (البائعون الرسميون)</h2><p class="muted" style="margin:0 0 12px">حسابات مستقلة تماماً عن أعضاء المتجر — باسم مستخدم وكلمة مرور خاصة بها، لها رصيدها ورتبتها وأسعارها الخاصة.</p>' + tabsHtml;

  if (vendTab === 'ranks') {
    const d = await api('vendor-ranks');
    return view(head + '<form class="card" data-f="vrank"><div class="grid2"><div><label class="f">اسم الرتبة الجديدة</label><input class="i" name="name" placeholder="مثال: موزّع ذهبي" required></div><div><label class="f">الترتيب</label><input class="i ltr" name="sort" inputmode="numeric" value="0"></div></div><button class="btn" type="submit" style="margin-top:10px">＋ إضافة رتبة</button></form>' +
      (d.ranks.length ? d.ranks.map(r => '<div class="card row sb"><b>' + e(r.name) + '</b><div class="row wrap2"><button class="btn ghost sm" data-a="vrankdel" data-id="' + r.id + '">حذف</button></div></div>').join('') : '<div class="empty">لا توجد رتب بعد — أضف رتبة أولاً</div>'));
  }

  if (vendTab === 'pricing') {
    const ranks = await api('vendor-ranks');
    if (!ranks.ranks.length) return view(head + '<div class="empty">أضف رتبة أولاً من تبويب «الرتب»</div>');
    if (!vendPriceRank) vendPriceRank = ranks.ranks[0].id;
    const d = await api('vendor-prices?rank_id=' + vendPriceRank);
    return view(head + '<label class="f">الرتبة</label><select class="i" id="vprank" style="margin-bottom:12px">' + ranks.ranks.map(r => '<option value="' + r.id + '"' + (r.id === vendPriceRank ? ' selected' : '') + '>' + e(r.name) + '</option>').join('') + '</select>' +
      '<p class="muted" style="margin:0 0 10px">اترك الحقل فارغاً ليشتري المورد بهذا الخيار بسعر المتجر العادي.</p>' +
      (d.products.length ? d.products.map(p => '<div class="card"><b>' + e(p.name_ar) + '</b>' + p.options.map(o => '<div class="grid2" style="margin-top:8px;align-items:end"><div><label class="f">' + e(o.label_ar) + ' — سعر $ (الأصلي ' + (o.price_usd ?? '-') + ')</label><input class="i ltr vprice" data-oid="' + o.option_id + '" data-cur="usd" inputmode="decimal" value="' + (o.vendor_price_usd ?? '') + '"></div><div><label class="f">سعر د.ك (الأصلي ' + (o.price_kwd ?? '-') + ')</label><input class="i ltr vprice" data-oid="' + o.option_id + '" data-cur="kwd" inputmode="decimal" value="' + (o.vendor_price_kwd ?? '') + '"></div></div>').join('') + '</div>').join('') : '<div class="empty">لا توجد منتجات بخيارات</div>') +
      '<button class="btn block" data-a="vpricesave" style="margin-top:12px">💾 حفظ أسعار هذه الرتبة</button>');
  }

  if (vendTab === 'accounts') {
    const [d, ranks] = await Promise.all([api('vendors'), api('vendor-ranks')]);
    const rankOpts = ranks.ranks.map(r => '<option value="' + r.id + '">' + e(r.name) + '</option>').join('');
    return view(head + (ranks.ranks.length ? '<button class="btn" data-a="vnew">＋ إنشاء حساب مورد جديد</button>' : '<div class="warn">أضف رتبة أولاً قبل إنشاء حساب مورد</div>') +
      (d.vendors.length ? d.vendors.map(v => '<div class="card"><div class="row sb"><b class="ltr">' + e(v.username) + '</b><span class="row wrap2" style="gap:4px;justify-content:flex-end">' + (v.banned ? '<span class="st closed">موقوف</span>' : '<span class="st completed">فعّال</span>') + (v.balance_frozen ? '<span class="st processing">الرصيد مجمّد</span>' : '') + '</span></div><div class="muted">' + e(v.name || '') + (v.contact ? ' • ' + e(v.contact) : '') + '</div><div class="row sb" style="margin-top:6px"><span>الرتبة: ' + e(v.rank_name || '—') + '</span><b class="ltr">' + K(v.balance) + '</b></div>' +
        '<div class="row wrap2" style="margin-top:8px"><button class="btn ghost sm" data-a="vwallet" data-id="' + v.id + '">💰 الرصيد</button><button class="btn ghost sm" data-a="vfreeze" data-id="' + v.id + '" data-v="' + (v.balance_frozen ? 0 : 1) + '">' + (v.balance_frozen ? 'إلغاء تجميد الرصيد' : 'تجميد الرصيد') + '</button><button class="btn ghost sm" data-a="vban" data-id="' + v.id + '" data-v="' + (v.banned ? 0 : 1) + '">' + (v.banned ? 'رفع الإيقاف' : 'إيقاف الحساب') + '</button><button class="btn ghost sm" data-a="vpw" data-id="' + v.id + '">إعادة تعيين كلمة المرور</button></div></div>').join('') : '<div class="empty">لا توجد حسابات موردين بعد</div>'));
  }

  const d = await api('vendor-requests?status=' + vendReqFilter);
  const filt = '<div class="row wrap2" style="gap:8px;margin-bottom:12px">' + ['pending', 'approved', 'rejected'].map(s => '<button class="chip' + (vendReqFilter === s ? ' on' : '') + '" data-a="vreqfilter" data-s="' + s + '">' + ({ pending: 'قيد المراجعة', approved: 'تمت الموافقة', rejected: 'مرفوض' }[s]) + '</button>').join('') + '</div>';
  return view(head + filt + (d.requests.length ? d.requests.map(r => '<div class="card"><div class="row sb"><b>' + e(r.name) + '</b><span class="st ' + ({ pending: 'new', approved: 'completed', rejected: 'closed' }[r.status]) + '">' + ({ pending: 'قيد المراجعة', approved: 'تمت الموافقة', rejected: 'مرفوض' }[r.status]) + '</span></div><div class="muted ltr">' + e(r.contact) + '</div>' + (r.note ? '<p style="white-space:pre-wrap">' + e(r.note) + '</p>' : '') + '<div class="muted">' + e(r.created_local) + '</div>' +
    (r.status === 'pending' ? '<div class="row wrap2" style="margin-top:8px"><button class="btn sm" data-a="vreqapprove" data-id="' + r.id + '" data-name="' + e(r.name) + '" data-contact="' + e(r.contact) + '">✓ موافقة وإنشاء حساب</button><button class="btn red sm" data-a="vreqreject" data-id="' + r.id + '">رفض</button></div>' : '') + '</div>').join('') : '<div class="empty">لا توجد طلبات</div>'));
}

async function vReqApproveSheet(id, name, contact) {
  const ranks = await api('vendor-ranks');
  if (!ranks.ranks.length) return toast('أضف رتبة أولاً من تبويب «الرتب»', true);
  sheet('الموافقة على طلب: ' + name, '<form data-f="vreqapprove" data-id="' + id + '">' +
    '<p class="muted ltr">' + e(contact) + '</p>' +
    '<label class="f">اسم المستخدم</label><input class="i ltr" name="username" required minlength="3" placeholder="مثال: vendor1">' +
    '<label class="f">كلمة المرور</label><input class="i ltr" name="password" required minlength="8" placeholder="8 أحرف على الأقل">' +
    '<label class="f">الرتبة</label><select class="i" name="rank_id">' + ranks.ranks.map(r => '<option value="' + r.id + '">' + e(r.name) + '</option>').join('') + '</select>' +
    '<button class="btn block" type="submit" style="margin-top:12px">✓ إنشاء الحساب والموافقة</button></form>');
}
async function vAcctSheet() {
  const ranks = await api('vendor-ranks');
  if (!ranks.ranks.length) return toast('أضف رتبة أولاً من تبويب «الرتب»', true);
  sheet('إنشاء حساب مورد', '<form data-f="vacct">' +
    '<label class="f">الاسم</label><input class="i" name="name" required>' +
    '<label class="f">جهة التواصل (اختياري)</label><input class="i ltr" name="contact">' +
    '<label class="f">اسم المستخدم</label><input class="i ltr" name="username" required minlength="3">' +
    '<label class="f">كلمة المرور</label><input class="i ltr" name="password" required minlength="8">' +
    '<label class="f">الرتبة</label><select class="i" name="rank_id">' + ranks.ranks.map(r => '<option value="' + r.id + '">' + e(r.name) + '</option>').join('') + '</select>' +
    '<button class="btn block" type="submit" style="margin-top:12px">＋ إنشاء الحساب</button></form>');
}
async function vVendorWalletSheet(id) {
  const d = await api('vendors'); const v = d.vendors.find(x => x.id === id); if (!v) return;
  sheet(e(v.username) + ' — الرصيد', '<div class="card"><div class="muted">الرصيد الحالي</div><div style="font-size:26px;font-weight:700" class="ltr">' + K(v.balance) + '</div></div>' +
    '<form data-f="vvwallet" data-id="' + id + '"><div class="grid2"><div><label class="f">المبلغ (د.ك)</label><input class="i ltr" name="amount" inputmode="decimal" placeholder="مثال: 5" required></div><div><label class="f">ملاحظة</label><input class="i" name="note"></div></div>' +
    '<div class="grid2" style="margin-top:12px"><button class="btn" type="submit" name="op" value="add">+ شحن</button><button class="btn ghost" type="submit" name="op" value="sub" style="color:var(--bad,#e5736b)">− خصم</button></div></form>');
}
function vPwSheet(id) {
  sheet('إعادة تعيين كلمة المرور', '<form data-f="vpwset" data-id="' + id + '"><label class="f">كلمة المرور الجديدة</label><input class="i ltr" name="password" required minlength="8"><button class="btn block" type="submit" style="margin-top:12px">حفظ</button></form>');
}
function settingsForm(s) {
  const f = (k, l, ltr, ph) => '<label class="f">' + l + '</label><input class="i' + (ltr ? ' ltr' : '') + '" name="' + k + '" value="' + e(s[k]) + '"' + (ph ? ' placeholder="' + ph + '"' : '') + '>';
  return '<form data-f="settings"><div class="card"><h3>الهوية</h3>' + f('store_name', 'اسم المتجر') + f('tagline_ar', 'الوصف المختصر (عربي)') + f('tagline_en', 'الوصف المختصر (إنجليزي)', 1) + f('announcement_ar', 'شريط إعلان أعلى الموقع (عربي، اتركه فارغاً لإخفائه)') + f('announcement_en', 'شريط الإعلان (إنجليزي)', 1) +
    '<label class="f">الشعار (يظهر في الترويسة وكعلامة مائية)</label><div class="row"><img id="logoimg" src="' + e(s.logo_url) + '" style="width:56px;height:56px;border-radius:50%;background:#34343a;object-fit:cover" alt=""><input type="hidden" name="logo_url" value="' + e(s.logo_url) + '"><button type="button" class="btn ghost sm" data-a="logopick">تغيير الشعار</button><button type="button" class="btn ghost sm" data-a="logoreset">الافتراضي</button><input type="file" id="logofile" accept="image/png,image/jpeg,image/webp" hidden></div>' +
    '<div class="row" style="margin-top:12px"><label class="sw"><input type="checkbox" name="watermark"' + (s.watermark === '1' ? ' checked' : '') + '><s></s></label><span>إظهار الشعار كعلامة مائية</span></div></div>' +
    '<div class="card"><h3>بوابة الدخول</h3><label class="f">ماذا يظهر أولاً للزائر بعد الموافقة على الشروط؟</label><select class="i" name="entry_mode"><option value="login"' + (s.entry_mode !== 'open' ? ' selected' : '') + '>تسجيل الدخول أولاً (لا يُفتح المتجر إلا بعد الدخول)</option><option value="open"' + (s.entry_mode === 'open' ? ' selected' : '') + '>المتجر مفتوح للجميع (الدخول اختياري)</option></select></div>' +
    '<div class="card"><h3>التواصل</h3>' + f('whatsapp', 'واتساب (مع رمز الدولة)', 1) + f('telegram', 'تيليجرام (بدون @)', 1) + f('tiktok', 'تيك توك (بدون @)', 1) + f('instagram', 'إنستغرام (بدون @)', 1) + '</div>' +
    '<div class="card"><h3>العملة</h3>' + f('kwd_per_usd', 'سعر الصرف: كم دينار = 1 دولار (للأسعار غير المثبتة)', 1) + '<label class="f">العملة الافتراضية للزوار</label><select class="i" name="default_currency"><option value="KWD"' + (s.default_currency !== 'USD' ? ' selected' : '') + '>الدينار الكويتي KWD</option><option value="USD"' + (s.default_currency === 'USD' ? ' selected' : '') + '>الدولار USD</option></select></div>' +
    '<div class="card"><h3>الشروط والأحكام</h3><label class="f">النص العربي — كل سطر بند</label><textarea class="i" name="terms_ar" style="min-height:200px">' + e(s.terms_ar) + '</textarea><label class="f">النص الإنجليزي</label><textarea class="i ltr" name="terms_en" style="min-height:200px">' + e(s.terms_en) + '</textarea><p class="muted">عند تعديل الشروط يُطلب من الزوار الموافقة عليها من جديد.</p></div>' +
    '<div class="card"><h3>البريد الإلكتروني (إرسال الفواتير)</h3><div class="warn">بدون هذه البيانات لن تُرسل الفواتير بالبريد (تبقى متاحة برابط الفاتورة). استخدم أي مزود SMTP (Gmail بكلمة مرور تطبيق، Brevo، Resend…).</div>' + f('smtp_host', 'خادم SMTP', 1, 'smtp.gmail.com') + f('smtp_port', 'المنفذ', 1) +
    '<label class="f">التشفير</label><select class="i" name="smtp_security"><option value="starttls"' + (s.smtp_security === 'starttls' ? ' selected' : '') + '>STARTTLS (587)</option><option value="ssl"' + (s.smtp_security === 'ssl' ? ' selected' : '') + '>SSL (465)</option><option value="none"' + (s.smtp_security === 'none' ? ' selected' : '') + '>بدون</option></select>' +
    f('smtp_user', 'اسم المستخدم', 1) + '<label class="f">كلمة المرور</label><input class="i ltr" type="password" name="smtp_pass" value="' + e(s.smtp_pass) + '" autocomplete="new-password">' + f('mail_from', 'عنوان المُرسِل (From)', 1) + f('notify_email', 'بريدك لاستلام تنبيه بكل طلب جديد وتنبيهات الأمان عند رصد هجوم (اختياري)', 1) +
    '<div class="row" style="margin-top:10px"><button type="button" class="btn ghost sm" data-a="testmail">📧 إرسال بريد تجريبي</button></div></div><button class="btn block" type="submit">💾 حفظ الإعدادات</button></form>';
}

/* ───── الأحداث ───── */
document.addEventListener('click', guard(async ev => {
  const el = ev.target.closest('[data-a]'); if (!el) return; const a = el.dataset.a, id = el.dataset.id;
  if (a === 'tab') return go(el.dataset.t);
  if (a === 'close') return closeSheet();
  if (a === 'sub') return go('more', el.dataset.s);
  if (a === 'ofilter') { ordF.status = el.dataset.s; return vOrders(); }
  if (a === 'order') return orderSheet(+id);
  if (a === 'ostatus') { await api('orders/' + id, { status: el.dataset.s }, 'PUT'); toast('✓ تم تحديث الحالة'); await orderSheet(+id); if (tab === 'orders') vOrders(); else if (tab === 'dash') vDash(); return; }
  if (a === 'onotes') { await api('orders/' + id, { admin_notes: $('#onotes').value }, 'PUT'); return toast('✓ تم الحفظ'); }
  if (a === 'oresend') { toast('جارٍ الإرسال…'); const r = await api('orders/' + id + '/resend', {}); return toast(r.status === 'sent' ? '✓ أُرسلت الفاتورة' : (r.status === 'not_configured' ? 'فعّل إعدادات البريد أولاً' : 'فشل الإرسال: ' + (r.error || '')), r.status !== 'sent'); }
  if (a === 'odel') { if (!confirmx('حذف هذا الطلب الملغي نهائياً؟')) return; await api('orders/' + id, undefined, 'DELETE'); closeSheet(); return vOrders(); }
  if (a === 'pnew') return productSheet(null);
  if (a === 'pedit') return productSheet(+id);
  if (a === 'pdel') { if (!confirmx('حذف المنتج نهائياً؟ (يُفضّل إخفاؤه للحفاظ على السجل)')) return; await api('products/' + id, undefined, 'DELETE'); closeSheet(); return vProducts(); }
  if (a === 'addopt') return $('#opts').insertAdjacentHTML('beforeend', optBox());
  if (a === 'odelopt') return el.closest('.optbox').remove();
  if (a === 'pickimg') return $('#imgfile').click();
  if (a === 'rmimg') { const ov = $('#sheet'); ov._imgs.splice(+el.dataset.i, 1); return ov._draw(); }
  if (a === 'cust') return custSheet(+id);
  if (a === 'cnew' || a === 'cedit') { const c = a === 'cedit' ? (await api('coupons')).find(x => x.id === +id) : { type: 'percent', active: 1 }; return couponSheet(c); }
  if (a === 'cdel') { if (!confirmx('حذف الكوبون؟')) return; await api('coupons/' + id, undefined, 'DELETE'); closeSheet(); return go('more', 'coupons'); }
  if (a === 'saleclear') { const f = el.closest('form'); const r = await api('sales/clear', saleBody(f)); return toast('✓ أُلغيت الخصومات (' + r.options + ' خيار)'); }
  if (a === 'rstatus' && el.dataset.s === 'completed') return reqDoneSheet(id, '', '', 'KWD');
  if (a === 'rdone') return reqDoneSheet(id, el.dataset.sale, el.dataset.cost, el.dataset.cur);
  if (a === 'rstatus') { await api('requests/' + id, { status: el.dataset.s }, 'PUT'); return go('more', 'requests'); }
  if (a === 'rdel') { if (!confirmx('حذف الطلب؟')) return; await api('requests/' + id, undefined, 'DELETE'); return go('more', 'requests'); }
  if (a === 'payfilter') { payFilter = el.dataset.s; return go('more', 'payments'); }
  if (a === 'paymark') { if (!confirmx('تأكيد استلام هذا المبلغ؟ هذا لا يضيف أي رصيد للمحفظة تلقائياً — فقط يسجّل أن الدفع استُلم.')) return; await api('payments/' + id + '/mark_paid', {}); toast('✓ تم التأكيد'); return go('more', 'payments'); }
  if (a === 'payreject') { const reason = window.prompt('سبب الرفض (اختياري):') || ''; await api('payments/' + id + '/reject', { reason }); toast('تم الرفض'); return go('more', 'payments'); }
  if (a === 'vtab') { vendTab = el.dataset.s; vendPriceRank = 0; return go('more', 'vendors'); }
  if (a === 'vreqfilter') { vendReqFilter = el.dataset.s; return go('more', 'vendors'); }
  if (a === 'vreqapprove') return vReqApproveSheet(+id, el.dataset.name, el.dataset.contact);
  if (a === 'vreqreject') { const reason = window.prompt('سبب الرفض (اختياري):') || ''; await api('vendor-requests/' + id + '/reject', { reason }); toast('تم الرفض'); return go('more', 'vendors'); }
  if (a === 'vrankdel') { if (!confirmx('حذف هذه الرتبة؟')) return; await api('vendor-ranks/' + id, undefined, 'DELETE'); toast('تم الحذف'); return go('more', 'vendors'); }
  if (a === 'vnew') return vAcctSheet();
  if (a === 'vwallet') return vVendorWalletSheet(+id);
  if (a === 'vban') { await api('vendors/' + id, { banned: +el.dataset.v }, 'PUT'); toast('تم'); return go('more', 'vendors'); }
  if (a === 'vfreeze') { await api('vendors/' + id, { balance_frozen: +el.dataset.v }, 'PUT'); toast('تم'); return go('more', 'vendors'); }
  if (a === 'vpw') return vPwSheet(+id);
  if (a === 'vpricesave') {
    const rows = {};
    document.querySelectorAll('.vprice').forEach(inp => { const oid = inp.dataset.oid; rows[oid] = rows[oid] || {}; rows[oid][inp.dataset.cur] = inp.value.trim(); });
    for (const oid of Object.keys(rows)) {
      const r = rows[oid];
      await api('vendor-prices', { rank_id: vendPriceRank, option_id: +oid, price_usd: r.usd === '' ? null : r.usd, price_kwd: r.kwd === '' ? null : r.kwd });
    }
    toast('✓ تم حفظ الأسعار'); return go('more', 'vendors');
  }
  if (a === 'snew') return sectionSheet(null, +el.dataset.p || 0);
  if (a === 'sedit') return sectionSheet(JSON.parse(el.dataset.s));
  if (a === 'smove') {
    const d = PD.secs, me = d.find(x => x.id === +id); if (!me) return;
    const grp = d.filter(x => (x.parent_id || 0) === (me.parent_id || 0)), i = grp.findIndex(x => x.id === +id), j = i + (+el.dataset.d);
    if (j < 0 || j >= grp.length) return;
    [grp[i], grp[j]] = [grp[j], grp[i]];
    await Promise.all(grp.map((x, n) => api('sections/' + x.id, { sort: n + 1 }, 'PUT')));
    toast('تم تغيير الترتيب'); return go('more', 'sections');
  }
  if (a === 'sdel') { if (!confirmx('حذف القسم؟')) return; await api('sections/' + id, undefined, 'DELETE'); closeSheet(); return go('more', 'sections'); }
  if (a === 'bknew') { toast('جارٍ إنشاء النسخة…'); await api('backups', {}); return go('more', 'backup'); }
  if (a === 'secpick') return $('#secfile').click();
  if (a === 'secrm') { const f = el.closest('form'); f.image.value = ''; $('#secimg').style.display = 'none'; $('#secimgph').style.display = ''; return; }
  if (a === 'mkmain') { const ov = $('#sheet'), i = +el.dataset.i; if (i > 0) { ov._imgs.unshift(ov._imgs.splice(i, 1)[0]); ov._draw(); toast('✓ صارت الصورة الرئيسية'); } return; }
  if (a === 'logopick') return $('#logofile').click();
  if (a === 'logoreset') { $('[name=logo_url]').value = '/static/logo.png'; $('#logoimg').src = '/static/logo.png'; return; }
  if (a === 'testmail') { const r = await api('settings/test-email', { to: '' }); return toast(r.status === 'sent' ? '✓ أُرسل البريد التجريبي' : (r.status === 'not_configured' ? 'احفظ إعدادات SMTP أولاً' : 'فشل: ' + r.error), r.status !== 'sent'); }
  if (a === 'logout') { await api('logout', {}); me = null; return login(); }
}));
document.addEventListener('change', guard(async ev => {
  const el = ev.target;
  if (el.dataset.a === 'pvis') { await api('products/' + el.dataset.id, { visible: el.checked }, 'PUT'); const p = PD.products.find(x => x.id === +el.dataset.id); if (p) p.visible = el.checked ? 1 : 0; return toast(el.checked ? '✓ ظاهر' : '✓ مخفي'); }
  if (el.id === 'psec') { prodF.sec = el.value; return renderProducts(); }
  if (el.id === 'statinc') { statInc = el.value; return vDash(); }
  if (el.id === 'sscope') return scopeBox();
  if (el.id === 'vprank') { vendPriceRank = +el.value; return go('more', 'vendors'); }
  if (el.id === 'secfile') { toast('جارٍ رفع الصورة…'); const url = await uploadImage(el.files[0]); el.closest('form').image.value = url; $('#secimg').src = url; $('#secimg').style.display = ''; $('#secimgph').style.display = 'none'; el.value = ''; return toast('✓ تم الرفع، اضغط حفظ'); }
  if (el.id === 'logofile') { toast('جارٍ الرفع…'); const url = await uploadImage(el.files[0]); $('[name=logo_url]').value = url; $('#logoimg').src = url; return toast('✓ تم الرفع، اضغط حفظ الإعدادات'); }
}));
let tmr; document.addEventListener('input', ev => { const id = ev.target.id; if (!['oq', 'pq', 'cq'].includes(id)) return; clearTimeout(tmr); tmr = setTimeout(guard(async () => { if (id === 'oq') { ordF.q = ev.target.value; const p = ev.target.selectionStart; await vOrders(); const n = $('#oq'); n.focus(); n.setSelectionRange(p, p); } else if (id === 'pq') { prodF.q = ev.target.value; const p = ev.target.selectionStart; renderProducts(); const n = $('#pq'); n.focus(); n.setSelectionRange(p, p); } else { const p = ev.target.selectionStart, v = ev.target.value; await vCustomers(v); const n = $('#cq'); n.focus(); n.setSelectionRange(p, p); } }), 350); });
function scopeBox() {
  const v = $('#sscope').value, b = $('#sscopebox');
  if (v === 'section') b.innerHTML = '<label class="f">القسم</label><select class="i" name="section_id">' + PD.secs.filter(s => s.kind === 'products').map(s => '<option value="' + s.id + '">' + e(secName(s.id)) + '</option>').join('') + '</select>';
  else if (v === 'products') b.innerHTML = '<label class="f">المنتجات</label><div class="card" style="max-height:200px;overflow:auto">' + PD.products.map(p => '<label style="display:block"><input type="checkbox" name="pid" value="' + p.id + '"> ' + e(p.name_ar) + '</label>').join('') + '</div>';
  else b.innerHTML = '';
}
const saleBody = f => { const fd = new FormData(f), sc = fd.get('scope'); return { scope: sc, section_id: +fd.get('section_id') || 0, product_ids: fd.getAll('pid').map(Number), percent: fd.get('percent'), start: fd.get('start'), end: fd.get('end') }; };
function couponSheet(c) {
  sheet(c.id ? 'تعديل كوبون' : 'كوبون جديد', '<form data-f="coupon" data-id="' + (c.id || '') + '"><label class="f">الكود (إنجليزي/أرقام)</label><input class="i ltr" name="code" value="' + e(c.code || '') + '" required style="text-transform:uppercase"><div class="grid2"><div><label class="f">النوع</label><select class="i" name="type"><option value="percent"' + (c.type === 'percent' ? ' selected' : '') + '>نسبة %</option><option value="fixed"' + (c.type === 'fixed' ? ' selected' : '') + '>مبلغ ثابت</option></select></div>' +
    '<div><label class="f">القيمة (% أو $)</label><input class="i ltr" name="value" inputmode="decimal" value="' + (c.value ?? '') + '" required></div><div><label class="f">قيمة الدينار (للثابت، اختياري)</label><input class="i ltr" name="value_kwd" inputmode="decimal" value="' + (c.value_kwd ?? '') + '"></div><div><label class="f">حد أدنى للطلب $</label><input class="i ltr" name="min_total_usd" inputmode="decimal" value="' + (c.min_total_usd || '') + '"></div>' +
    '<div><label class="f">أقصى عدد استخدامات</label><input class="i ltr" name="max_uses" inputmode="numeric" value="' + (c.max_uses ?? '') + '"></div><div></div><div><label class="f">بداية الصلاحية</label><input class="i ltr" type="datetime-local" name="start_at" value="' + e(c.start_at || '') + '"></div><div><label class="f">نهاية الصلاحية</label><input class="i ltr" type="datetime-local" name="end_at" value="' + e(c.end_at || '') + '"></div></div>' +
    '<label class="f">ملاحظة</label><input class="i" name="note" value="' + e(c.note || '') + '"><div class="row" style="margin-top:10px"><label class="sw"><input type="checkbox" name="active"' + (c.active ? ' checked' : '') + '><s></s></label><span>فعّال</span></div><div class="row" style="margin-top:14px"><button class="btn" style="flex:1" type="submit">💾 حفظ</button>' + (c.id ? '<button type="button" class="btn red" data-a="cdel" data-id="' + c.id + '">حذف</button>' : '') + '</div></form>');
}
function reqExtraHtml(r) {
  let h = '', ex = []; try { ex = JSON.parse(r.extra || '[]'); } catch (x) {}
  if (r.budget != null && r.budget !== '') h += '<div class="li"><span>💰 الميزانية</span><b class="ltr">' + (r.budget_cur === 'USD' ? U(r.budget) : K(r.budget)) + '</b></div>';
  h += ex.map(x => '<div class="li"><span>' + e(x.label) + '</span><b>' + e(x.value) + '</b></div>').join('');
  return h ? '<div class="card" style="background:rgba(201,162,75,.07)">' + h + '</div>' : '';
}
function cfRow(f) {
  f = f || { label_ar: '', label_en: '', type: 'text', required: 0, options: [] };
  return '<div class="card cfrow" style="margin:8px 0"><div class="grid2"><div><label class="f">اسم الحقل (عربي)</label><input class="i" data-cf="label_ar" value="' + e(f.label_ar) + '"></div><div><label class="f">الاسم (إنجليزي)</label><input class="i ltr" data-cf="label_en" value="' + e(f.label_en) + '"></div>' +
    '<div><label class="f">النوع</label><select class="i" data-cf="type">' + [['text', 'نص قصير'], ['textarea', 'نص طويل'], ['number', 'رقم'], ['select', 'قائمة اختيارات']].map(x => '<option value="' + x[0] + '"' + (f.type === x[0] ? ' selected' : '') + '>' + x[1] + '</option>').join('') + '</select></div>' +
    '<div><label class="f">الاختيارات (للقائمة، افصل بفاصلة)</label><input class="i" data-cf="options" value="' + e((f.options || []).join('، ')) + '"></div></div>' +
    '<div class="row sb" style="margin-top:8px"><span class="row" style="gap:8px"><label class="sw"><input type="checkbox" data-cf="required"' + (f.required ? ' checked' : '') + '><s></s></label><span>مطلوب</span></span><button type="button" class="btn red sm" data-xa="cfdel">حذف الحقل</button></div></div>';
}
function cfEditor(s) {
  let fl = []; try { fl = JSON.parse((s && s.fields) || '[]'); } catch (x) {}
  const show = !s || s.kind === 'custom';
  return '<div id="cfbox"' + (s ? '' : ' hidden') + '><h3 style="margin-top:16px">حقول إضافية في نموذج الطلب</h3><p class="muted" style="margin:0 0 6px">أضف أسئلة تظهر للزبون في هذا القسم (مثل: اللعبة، الرتبة، رابط الحساب…).</p><div id="cfrows">' + fl.map(cfRow).join('') + '</div>' +
    '<button type="button" class="btn ghost" data-xa="cfadd">＋ إضافة حقل</button>' +
    '<h3 style="margin-top:16px">الميزانية</h3><div class="row"><label class="sw"><input type="checkbox" name="budget_on"' + (s && s.budget_on ? ' checked' : '') + '><s></s></label><span>اطلب من الزبون تحديد ميزانيته</span></div>' +
    '<div class="grid2"><div><label class="f">أقل ميزانية مقبولة (د.ك — اختياري)</label><input class="i ltr" name="budget_min" inputmode="decimal" value="' + e(s && s.budget_min != null ? s.budget_min : '') + '"></div><div><label class="f">أعلى ميزانية (د.ك — اختياري)</label><input class="i ltr" name="budget_max" inputmode="decimal" value="' + e(s && s.budget_max != null ? s.budget_max : '') + '"></div></div></div>';
}
function cfCollect(f) {
  return [...f.querySelectorAll('.cfrow')].map(r => { const g = k => r.querySelector('[data-cf=' + k + ']'); return { label_ar: g('label_ar').value, label_en: g('label_en').value, type: g('type').value, required: g('required').checked ? 1 : 0, options: g('options').value.split(/[,،]/).map(x => x.trim()).filter(Boolean) }; }).filter(x => x.label_ar.trim());
}
function sectionSheet(s, pid) {
  const tops = (PD && PD.secs || []).filter(x => !x.parent_id);
  sheet(s ? 'تعديل قسم' : (pid ? 'قسم فرعي جديد' : 'قسم رئيسي جديد'), '<form data-f="section" data-id="' + (s ? s.id : '') + '"><div class="grid2"><div><label class="f">الاسم (عربي) *</label><input class="i" name="name_ar" required value="' + e(s ? s.name_ar : '') + '"></div><div><label class="f">الاسم (إنجليزي)</label><input class="i ltr" name="name_en" value="' + e(s ? s.name_en : '') + '"></div><div><label class="f">أيقونة (إيموجي)</label><input class="i" name="icon" maxlength="4" value="' + e(s ? s.icon : '📁') + '"></div><div><label class="f">الترتيب</label><input class="i ltr" name="sort" inputmode="numeric" value="' + (s ? s.sort : 0) + '"></div></div>' +
    '<label class="f">صورة القسم</label><div class="row" style="gap:12px"><div class="th" style="width:84px;height:84px;display:flex;align-items:center;justify-content:center"><img id="secimg" alt="" src="' + e(s && s.image || '') + '" style="' + (s && s.image ? '' : 'display:none') + '"><span id="secimgph" class="muted" style="' + (s && s.image ? 'display:none' : '') + '">بدون</span></div><div style="flex:1;display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="btn ghost" data-a="secpick">📷 ' + (s && s.image ? 'تغيير الصورة' : 'إرفاق صورة') + '</button><button type="button" class="btn ghost" data-a="secrm">إزالة</button></div></div><input type="hidden" name="image" value="' + e(s && s.image || '') + '"><input type="file" id="secfile" accept="image/*" hidden>' +
    '<label class="f">وصف قصير (عربي)</label><input class="i" name="desc_ar" value="' + e(s ? s.desc_ar : '') + '"><label class="f">الوصف (إنجليزي)</label><input class="i ltr" name="desc_en" value="' + e(s ? s.desc_en : '') + '">' +
    (s ? '' : '<div class="grid2"><div><label class="f">قسم رئيسي أم فرعي؟</label><select class="i" name="parent_id"><option value="">رئيسي</option>' + tops.map(t => '<option value="' + t.id + '"' + (t.id === pid ? ' selected' : '') + '>فرعي تحت: ' + e(t.name_ar) + '</option>').join('') + '</select></div><div><label class="f">النوع</label><select class="i" name="kind"><option value="products">منتجات</option><option value="custom">نموذج طلب خاص</option></select></div></div>') +
    (!s || s.kind === 'custom' ? cfEditor(s) : '') +
    (s ? '<div class="row" style="margin-top:10px"><label class="sw"><input type="checkbox" name="visible"' + (s.visible ? ' checked' : '') + '><s></s></label><span>ظاهر في المتجر</span></div>' : '') +
    '<div class="row" style="margin-top:14px"><button class="btn" style="flex:1" type="submit">💾 حفظ</button>' + (s ? '<button type="button" class="btn red" data-a="sdel" data-id="' + s.id + '">حذف</button>' : '') + '</div></form>');
}
document.addEventListener('submit', guard(async ev => {
  const f = ev.target.closest('form[data-f]'); if (!f) return; ev.preventDefault(); const k = f.dataset.f, id = f.dataset.id, fd = Object.fromEntries(new FormData(f)), btn = f.querySelector('button[type=submit]'); if (btn) btn.disabled = true;
  try {
    if (k === 'login') { const r = await api('login', { username: fd.u, password: fd.p }); me = r; return r.must_change ? forcePw() : (shell(), go('dash')); }
    if (k === 'chpw') { await api('password', { current: fd.cur, new: fd.new, username: fd.user }); toast('✓ تم تغيير بيانات الدخول'); me = await api('me'); if (!$('#view')) { shell(); go('dash'); } return; }
    if (k === 'product') { const body = collectProduct(f); const r = id ? await api('products/' + id, body, 'PUT') : await api('products', body); (r.warnings || []).forEach(w => toast(w, true)); if (!r.warnings || !r.warnings.length) toast('✓ تم الحفظ'); closeSheet(); return vProducts(); }
    if (k === 'coupon') { const body = Object.assign({}, fd, { active: !!f.active.checked }); await api(id ? 'coupons/' + id : 'coupons', body, id ? 'PUT' : 'POST'); closeSheet(); toast('✓ تم الحفظ'); return go('more', 'coupons'); }
    if (k === 'section') { const body = Object.assign({}, fd); if (f.visible) body.visible = f.visible.checked; if (f.querySelector('#cfbox') && (id || fd.kind === 'custom')) { body.fields = cfCollect(f); body.budget_on = f.budget_on.checked ? 1 : 0; } else { delete body.budget_min; delete body.budget_max; delete body.budget_on; } await api(id ? 'sections/' + id : 'sections', body, id ? 'PUT' : 'POST'); closeSheet(); toast('✓ تم الحفظ'); return go('more', 'sections'); }
    if (k === 'sale') { const r = await api('sales', saleBody(f)); return toast('✓ طُبّق الخصم على ' + r.options + ' خيار'); }
    if (k === 'settings') { const body = Object.assign({}, fd, { watermark: f.watermark.checked ? '1' : '0' }); await api('settings', body, 'PUT'); return toast('✓ تم حفظ الإعدادات'); }
    if (k === 'vrank') { await api('vendor-ranks', { name: fd.name, sort: fd.sort || 0 }); toast('✓ تمت الإضافة'); return go('more', 'vendors'); }
    if (k === 'vreqapprove') { await api('vendor-requests/' + id + '/approve', fd); closeSheet(); toast('✓ تم إنشاء الحساب'); return go('more', 'vendors'); }
    if (k === 'vacct') { await api('vendors', fd); closeSheet(); toast('✓ تم إنشاء الحساب'); return go('more', 'vendors'); }
    if (k === 'vvwallet') {
      const op = (ev.submitter && ev.submitter.value) === 'sub' ? -1 : 1, amt = Math.abs(parseFloat(String(fd.amount).replace(/[^0-9.\-]/g, '')));
      if (!(amt > 0)) return toast('أدخل مبلغاً صحيحاً', true);
      if (op < 0 && !confirmx('خصم ' + amt + ' د.ك من رصيد المورد؟')) return;
      await api('vendors/' + id + '/wallet', { amount: op * amt, note: fd.note || (op < 0 ? 'خصم من الإدارة' : 'شحن من الإدارة') });
      closeSheet(); toast(op < 0 ? 'تم الخصم' : 'تم الشحن'); return go('more', 'vendors');
    }
    if (k === 'vpwset') { await api('vendors/' + id + '/password', { password: fd.password }); closeSheet(); toast('✓ تم تغيير كلمة المرور'); return go('more', 'vendors'); }
  } finally { if (btn) btn.disabled = false; }
}));
/* ═════════ المزاد وأعضاء الموقع والمحفظة ═════════ */
const AST = { upcoming: ['new', 'لم يفتح بعد'], live: ['processing', 'مباشر الآن'], ended: ['completed', 'انتهى'], cancelled: ['closed', 'ملغي'] };
const fmtTs = ts => ts ? new Date(ts * 1000).toLocaleString('ar-KW', { timeZone: 'Asia/Kuwait', dateStyle: 'medium', timeStyle: 'short' }) : '';
let AUC = [];
async function vAuctions(back) {
  const d = await api('auctions'); AUC = d.auctions;
  return view(back + '<div class="row sb"><h2>المزاد</h2><button class="btn" data-xa="anew">＋ مزاد جديد</button></div><p class="muted" style="margin:0 0 10px">أضف العنصر وحدّد وقت الفتح والإغلاق وسعر البداية وقيمة المزايدة. الزوار يشوفون الموعد قبل الفتح ثم السعر لحظة بلحظة.</p>' +
    (AUC.length ? AUC.map(a => { const s = AST[a.state] || ['closed', a.state];
      return '<div class="card"><div class="row sb" style="gap:12px"><div style="flex:1"><b>' + e(a.title_ar) + '</b><div class="muted">يفتح: ' + fmtTs(a.start_ts) + '<br>يغلق: ' + fmtTs(a.end_ts) + '</div></div><span class="st ' + s[0] + '">' + s[1] + '</span></div>' +
        '<div class="row sb" style="margin-top:10px"><span>السعر الحالي: <b class="ltr">' + K(a.current) + '</b> • ' + a.bids + ' مزايدة</span></div>' +
        (a.bids ? '<div class="muted">الأعلى: ' + e(a.leader_name) + ' — <span class="ltr">' + e(a.leader_email) + (a.leader_phone ? ' • ' + e(a.leader_phone) : '') + '</span></div>' : '') +
        '<div class="row" style="gap:8px;margin-top:12px;flex-wrap:wrap"><button class="btn sm" data-xa="aedit" data-id="' + a.id + '">تعديل</button><button class="btn ghost sm" data-xa="abids" data-id="' + a.id + '">المزايدات</button>' +
        '<button class="btn ghost sm" data-xa="acancel" data-id="' + a.id + '">' + (a.state === 'cancelled' ? 'إعادة التفعيل' : 'إلغاء المزاد') + '</button><button class="btn red sm" data-xa="adel" data-id="' + a.id + '">حذف</button></div></div>'; }).join('') : '<div class="empty">لا توجد مزادات بعد</div>'));
}
function auctionSheet(a) {
  a = a || {};
  const ov = sheet(a.id ? 'تعديل مزاد' : 'مزاد جديد', '<form data-f="auction" data-id="' + (a.id || '') + '"><label class="f">اسم العنصر (عربي) *</label><input class="i" name="title_ar" value="' + e(a.title_ar || '') + '" required>' +
    '<label class="f">الاسم (إنجليزي)</label><input class="i ltr" name="title_en" value="' + e(a.title_en || '') + '"><label class="f">الوصف (عربي)</label><textarea class="i" name="desc_ar" rows="3">' + e(a.desc_ar || '') + '</textarea>' +
    '<label class="f">الوصف (إنجليزي)</label><textarea class="i ltr" name="desc_en" rows="3">' + e(a.desc_en || '') + '</textarea>' +
    '<label class="f">صورة العنصر</label><div class="row" style="gap:12px"><div class="th" style="width:84px;height:84px;display:flex;align-items:center;justify-content:center;overflow:hidden"><img id="aimg" alt="" src="' + e(a.image || '') + '" style="' + (a.image ? '' : 'display:none;') + 'width:100%;height:100%;object-fit:cover"></div><button type="button" class="btn ghost sm" id="apick">اختيار صورة</button><button type="button" class="btn ghost sm" id="arm">إزالة</button></div><input type="hidden" name="image" value="' + e(a.image || '') + '"><input type="file" id="afile" accept="image/*" hidden>' +
    '<div class="grid2"><div><label class="f">يفتح (بتوقيت الكويت) *</label><input class="i ltr" type="datetime-local" name="start_local" value="' + e(a.start_local || '') + '" required></div><div><label class="f">يغلق (بتوقيت الكويت) *</label><input class="i ltr" type="datetime-local" name="end_local" value="' + e(a.end_local || '') + '" required></div>' +
    '<div><label class="f">سعر البداية (د.ك)</label><input class="i ltr" name="start_price_kwd" inputmode="decimal" value="' + (a.start_price ?? 0) + '"></div><div><label class="f">قيمة المزايدة / الحد الأدنى للزيادة (د.ك) *</label><input class="i ltr" name="increment_kwd" inputmode="decimal" value="' + (a.increment ?? 1) + '" required></div></div>' +
    '<div class="row" style="margin-top:10px"><label class="sw"><input type="checkbox" name="visible"' + (a.id && !a.visible ? '' : ' checked') + '><s></s></label><span>ظاهر في الموقع</span></div>' +
    '<div class="row" style="margin-top:14px"><button class="btn" style="flex:1" type="submit">حفظ</button></div></form>');
  const f = $('form', ov), img = $('#aimg', ov);
  $('#apick', ov).onclick = () => $('#afile', ov).click();
  $('#arm', ov).onclick = () => { f.image.value = ''; img.style.display = 'none'; };
  $('#afile', ov).onchange = guard(async ev => { const file = ev.target.files[0]; if (!file) return; toast('جارٍ رفع الصورة…'); const u = await uploadImage(file); f.image.value = u; img.src = u; img.style.display = ''; toast('تم رفع الصورة'); });
}
async function vCodes(back) {
  const d = await api('codes'); const cs = d.codes, free = cs.filter(c => !c.used).length;
  return view(back + '<h2>أكواد شحن الرصيد</h2><p class="muted" style="margin:0 0 12px">حدّد المبلغ وعدد الأكواد، وينشئ النظام أكواداً عشوائية. الزبون يدخل الكود في حسابه فيُضاف المبلغ لرصيده مرة واحدة فقط.</p>' +
    '<form class="card" data-f="codegen"><div class="grid2"><div><label class="f">المبلغ لكل كود (د.ك)</label><input class="i ltr" name="amount" inputmode="decimal" required placeholder="5"></div><div><label class="f">عدد الأكواد</label><input class="i ltr" name="count" inputmode="numeric" value="1" required></div></div><label class="f">ملاحظة (اختياري)</label><input class="i" name="note" maxlength="80" placeholder="مثال: دفعة محمد"><br><br><button class="btn block" type="submit">إنشاء الأكواد</button></form>' +
    '<div class="row sb" style="margin:14px 0 8px"><b>الأكواد (' + cs.length + ')</b><span class="muted">غير مستخدمة: ' + free + '</span></div>' +
    (cs.length ? cs.map(c => '<div class="card"><div class="row sb" style="gap:10px"><b class="ltr" style="font-size:17px;letter-spacing:.06em">' + e(c.code) + '</b><b class="ltr">' + K(c.amount) + '</b></div><div class="row sb" style="margin-top:8px"><span class="muted">' + (c.used ? 'استُخدم بواسطة ' + e(c.by) + ' • ' + e(c.used_at) : 'غير مستخدم • ' + e(c.at)) + (c.note ? ' • ' + e(c.note) : '') + '</span>' +
      (c.used ? '<span class="st completed">مستخدم</span>' : '<span><button class="btn ghost sm" data-xa="ccopy" data-v="' + e(c.code) + '">نسخ</button> <button class="btn red sm" data-xa="cdel" data-id="' + c.id + '">حذف</button></span>') + '</div></div>').join('') : '<div class="empty">لا توجد أكواد بعد</div>'));
}
const MID = id => '#' + String(id).padStart(4, '0');
function memRow(m) {
  const q = (MID(m.id) + ' ' + m.id + ' ' + m.name + ' ' + m.email + ' ' + (m.phone || '')).toLowerCase();
  return '<div class="card tap row sb mrow" data-xa="mopen" data-id="' + m.id + '" data-q="' + e(q) + '"><div style="min-width:0"><div class="row" style="gap:8px;flex-wrap:wrap"><span class="st new ltr">ID ' + MID(m.id) + '</span><b>' + e(m.name) + '</b>' + (m.banned ? '<span class="st cancelled">موقوف</span>' : '') + (m.verified ? '' : '<span class="st new">غير مفعّل</span>') + (m.is_reseller ? '<span class="st completed">بائع</span>' : '') + '</div><div class="muted ltr" style="overflow-wrap:anywhere">' + e(m.email) + (m.phone ? ' • ' + e(m.phone) : '') + '</div></div><b class="ltr">' + K(m.balance) + '</b></div>';
}
async function vMembers(back) {
  const d = await api('members'); MEM = d.members;
  const tot = MEM.reduce((x, m) => x + (+m.balance || 0), 0), ver = MEM.filter(m => m.verified).length, held = MEM.filter(m => +m.balance > 0).length;
  const box = (l, v) => '<div class="card" style="text-align:center;margin:0"><div class="muted">' + l + '</div><div style="font-size:22px;font-weight:700" class="ltr">' + v + '</div></div>';
  return view(back + '<h2>أرصدة الزبائن</h2><p class="muted" style="margin:0 0 12px">شحن المحفظة يتم يدوياً بعد تأكيد الدفع. لكل زبون رقم تعريف ثابت (ID).</p>' +
    '<div class="grid2" style="margin-bottom:12px">' + box('عدد الحسابات', MEM.length) + box('إجمالي الأرصدة', K(tot)) + box('حسابات مفعّلة', ver) + box('حسابات فيها رصيد', held) + '</div>' +
    '<input class="i" id="msearch" type="search" placeholder="بحث بالاسم أو الـ ID أو البريد أو الجوال" autocomplete="off" style="margin-bottom:12px">' +
    '<div id="mlist">' + (MEM.length ? MEM.map(memRow).join('') : '<div class="empty">لا يوجد أعضاء بعد</div>') + '</div><div class="empty" id="mnone" style="display:none">لا توجد نتائج</div>');
}
document.addEventListener('input', ev => {
  if (ev.target.id !== 'msearch') return;
  const q = ev.target.value.trim().toLowerCase().replace(/^id\s*/, ''); let n = 0;
  document.querySelectorAll('#mlist .mrow').forEach(r => { const ok = !q || r.dataset.q.indexOf(q) > -1; r.style.display = ok ? '' : 'none'; if (ok) n++; });
  const z = document.getElementById('mnone'); if (z) z.style.display = n ? 'none' : '';
});
let MEM = [];
async function memberSheet(id) {
  const m = MEM.find(x => x.id === id); if (!m) return; const t = (await api('members/' + id + '/tx')).tx;
  sheet(e(m.name) + ' <span class="st new ltr">ID ' + MID(m.id) + '</span>' + (m.is_reseller ? ' <span class="st completed">بائع</span>' : ''),
    '<div class="muted ltr">' + e(m.email) + (m.phone ? ' • ' + e(m.phone) : '') + '</div><div class="card" style="margin-top:12px"><div class="muted">الرصيد الحالي</div><div style="font-size:28px;font-weight:700" class="ltr">' + K(m.balance) + '</div></div>' +
    '<form data-f="wallet" data-id="' + id + '"><div class="grid2"><div><label class="f">المبلغ (د.ك)</label><input class="i ltr" name="amount" inputmode="decimal" placeholder="مثال: 5" required></div><div><label class="f">ملاحظة</label><input class="i" name="note" placeholder="شحن بعد تحويل / خصم مخالفة"></div></div><div class="grid2" style="margin-top:12px"><button class="btn" type="submit" name="op" value="add">+ شحن الرصيد</button><button class="btn ghost" type="submit" name="op" value="sub" style="color:var(--bad,#e5736b)">− خصم من الرصيد</button></div></form>' +
    '<div class="row" style="gap:8px;margin:12px 0;flex-wrap:wrap"><button class="btn ghost sm" data-xa="mban" data-id="' + id + '" data-v="' + (m.banned ? 0 : 1) + '">' + (m.banned ? 'رفع الإيقاف' : 'إيقاف الحساب') + '</button>' + (m.verified ? '' : '<button class="btn ghost sm" data-xa="mver" data-id="' + id + '">تفعيل الحساب يدوياً</button>') + '<button class="btn ghost sm" data-xa="mreseller" data-id="' + id + '" data-v="' + (m.is_reseller ? 0 : 1) + '">' + (m.is_reseller ? 'إلغاء رتبة البائع' : 'ترقية إلى بائع') + '</button></div>' +
    '<h3>حركات المحفظة</h3>' + (t.length ? t.map(r => '<div class="row sb" style="padding:8px 0;border-bottom:1px solid var(--line)"><span class="muted ltr">' + e(r.at) + '</span><span>' + e(r.note || '') + (r.kind === 'reseller' ? ' <span class="st new">بائع</span>' : '') + '</span><b class="ltr" style="color:' + (r.amount < 0 ? '#f0b4b4' : '#a7d6b6') + '">' + (r.amount > 0 ? '+' : '') + K(r.amount) + '</b></div>').join('') : '<p class="muted">لا توجد حركات</p>') +
    (m.is_reseller ? ('<h3 style="margin-top:16px">رصيد البائع</h3><div class="card" style="margin-bottom:10px"><div class="muted">الرصيد الحالي</div><div style="font-size:24px;font-weight:700" class="ltr">' + K(m.reseller_balance) + '</div></div>' +
      '<form data-f="reseller-wallet" data-id="' + id + '"><div class="grid2"><div><label class="f">المبلغ (د.ك)</label><input class="i ltr" name="amount" inputmode="decimal" placeholder="مثال: 5" required></div><div><label class="f">ملاحظة</label><input class="i" name="note" placeholder="شحن بعد تحويل / خصم"></div></div><div class="grid2" style="margin-top:12px"><button class="btn" type="submit" name="op" value="add">+ شحن رصيد البائع</button><button class="btn ghost" type="submit" name="op" value="sub" style="color:var(--bad,#e5736b)">− خصم من رصيد البائع</button></div></form>') : ''));
}
function reqDoneSheet(id, sale, cost, cur) {
  sheet('إكمال الطلب الخاص', '<form data-f="reqdone" data-id="' + id + '"><p class="muted" style="margin:0 0 10px">اكتب سعر البيع (الذي دفعه الزبون) وتكلفة الشراء، ويُحسب الربح تلقائياً ويدخل في الإحصائيات.</p>' +
    '<label class="f">العملة</label><select class="i" name="cur"><option value="KWD"' + (cur !== 'USD' ? ' selected' : '') + '>دينار كويتي (د.ك)</option><option value="USD"' + (cur === 'USD' ? ' selected' : '') + '>دولار ($)</option></select>' +
    '<div class="grid2"><div><label class="f">سعر البيع (الذي تم الشراء به)</label><input class="i ltr" name="sale" inputmode="decimal" required value="' + e(sale) + '" placeholder="10"></div>' +
    '<div><label class="f">سعر التكلفة</label><input class="i ltr" name="cost" inputmode="decimal" required value="' + e(cost) + '" placeholder="7"></div></div>' +
    '<div class="card" style="margin-top:10px"><div class="li"><span>الربح</span><b id="rprofit" class="ltr">—</b></div></div>' +
    '<button class="btn block" type="submit" style="margin-top:10px">✔ تأكيد الإكمال</button></form>');
  const f = $('form[data-f="reqdone"]'), upd = () => { const s = parseFloat(String(f.sale.value).replace(',', '.')), c = parseFloat(String(f.cost.value).replace(',', '.')); $('#rprofit').textContent = (isNaN(s) || isNaN(c)) ? '—' : (s - c).toFixed(3).replace(/\.?0+$/, '') + ' ' + (f.cur.value === 'USD' ? '$' : 'د.ك'); };
  f.addEventListener('input', upd); f.cur.addEventListener('change', upd); upd();
}
document.addEventListener('submit', guard(async ev => {
  const f = ev.target.closest('form[data-f="reqdone"]'); if (!f) return; ev.preventDefault(); ev.stopImmediatePropagation();
  await api('requests/' + f.dataset.id, { status: 'completed', sale: f.sale.value, cost: f.cost.value, cur: f.cur.value }, 'PUT');
  closeSheet(); toast('✓ تم إكمال الطلب وحساب الربح'); go('more', 'requests');
}), true);
/* ───── التسليم والحسابات ───── */
const DMODE = { none: 'بدون تسليم', code: 'كود تفعيل', account: 'حساب (إيميل + باسورد)' };
async function vDelivery(back) {
  const d = await api('delivery');
  view(back + '<h2>التسليم والحسابات</h2><p class="muted" style="margin:0 0 12px">اختر لكل منتج طريقة التسليم بعد الدفع: <b>كود تفعيل</b> (هاك البلياردو / كود موبايل) تكتبه أنت من الطلب، أو <b>حساب</b> يُسحب تلقائياً من المخزون ويظهر للزبون مع ملاحظتك. البيانات تظهر للزبون فقط بعد تأكيد الدفع.</p>' +
    (d.products.length ? d.products.map(p => '<div class="card"><div class="row sb" style="gap:10px"><b>' + e(p.name_ar) + '</b>' + (p.delivery !== 'none' ? '<span class="muted">متوفر ' + p.free + ' · مُسلَّم ' + p.sold + '</span>' : '') + '</div>' +
      '<select class="i" data-xdm="' + p.id + '" style="margin-top:8px">' + Object.keys(DMODE).map(k => '<option value="' + k + '"' + (p.delivery === k ? ' selected' : '') + '>' + DMODE[k] + '</option>').join('') + '</select>' +
      (p.delivery !== 'none' ? '<button class="btn ghost" style="width:100%;margin-top:8px" data-xa="dstock" data-id="' + p.id + '" data-n="' + e(p.name_ar) + '">📋 ' + (p.delivery === 'code' ? 'مخزون الأكواد' : 'إدارة مخزون الحسابات') + '</button>' : '') + '</div>').join('') : '<div class="empty">لا توجد منتجات</div>'));
}
async function stockSheet(pid, name) {
  const d = await api('stock/' + pid);
  const isC = d.mode === 'code', DUR = [['', 'بدون مدة'], ['day', 'يوم'], ['3days', '3 أيام'], ['week', 'أسبوع'], ['month', 'شهر']], dn = { day: 'يوم', '3days': '3 أيام', week: 'أسبوع', month: 'شهر' };
  const form = isC ? '<form data-f="stockadd" data-id="' + pid + '"><label class="f">الكود</label><input class="i ltr" name="code" type="text" autocomplete="off" required>' +
    '<label class="f">ملاحظة — تظهر للزبون</label><textarea class="i" name="note" style="min-height:80px"></textarea>' +
    '<label class="f">المدة (حسب نوع الاشتراك)</label><select class="i" name="dur">' + DUR.map(x => '<option value="' + x[0] + '">' + x[1] + '</option>').join('') + '</select>' +
    '<button class="btn block" type="submit" style="margin-top:10px">＋ إضافة</button></form>'
    : '<form data-f="stockadd" data-id="' + pid + '"><label class="f">الإيميل</label><input class="i ltr" name="email" type="text" autocomplete="off" required>' +
    '<label class="f">كلمة المرور</label><input class="i ltr" name="password" type="text" autocomplete="off" required>' +
    '<label class="f">ملاحظة — تظهر للزبون (من أي برنامج الإيميل والطريقة)</label><textarea class="i" name="note" style="min-height:80px"></textarea>' +
    '<button class="btn block" type="submit" style="margin-top:10px">＋ إضافة</button></form>';
  sheet('مخزون: ' + e(name), form + '<h3 style="margin-top:16px">' + (isC ? 'الأكواد' : 'الحسابات') + ' (' + d.items.length + ')</h3>' + (d.items.length ? d.items.map(i => '<div class="card"><div class="row sb" style="gap:8px"><b class="ltr">' + e(i.email) + '</b>' + (i.order_id ? '<span class="st completed">مُسلَّم · <span class="ltr">' + e(i.order_no || '') + '</span></span>' : '<button class="btn red sm" data-xa="ddel" data-id="' + i.id + '" data-p="' + pid + '" data-n="' + e(name) + '">حذف</button>') + '</div>' +
      (i.password ? '<div class="muted ltr">' + e(i.password) + '</div>' : '') + (i.dur ? '<div class="muted">المدة: ' + dn[i.dur] + '</div>' : '') + (i.note ? '<div class="muted">' + e(i.note) + '</div>' : '') + '</div>').join('') : '<div class="empty">المخزون فارغ</div>'));
}
function dlvHtml(d, o) {
  let h = '<h3 style="margin-top:16px">التسليم بعد الدفع</h3>';
  if (!o.paid) h += '<div class="card"><p class="muted" style="margin:0 0 8px">الطلب غير مدفوع — بيانات التسليم لا تظهر للزبون حتى تؤكد الدفع.</p><button class="btn" data-xa="opaid" data-id="' + o.id + '">✔ تأكيد الدفع وتسليم الحسابات</button></div>';
  if (!d) return h + '<p class="muted">لا توجد منتجات بطريقة تسليم في هذا الطلب (فعّلها من المزيد ‹ التسليم والحسابات).</p>';
  if (d.codes && d.codes.length) h += d.codes.map(a => '<div class="card"><b class="ltr">' + e(a.code) + '</b>' + (a.dur ? '<div class="muted">المدة: ' + e(a.dur) + '</div>' : '') + (a.note ? '<div class="muted">' + e(a.note) + '</div>' : '') + '</div>').join('');
  if (d.need_code && !(d.codes && d.codes.length)) h += '<div class="card"><label class="f">كود التفعيل (أو أضف أكواد مسبقاً من مخزون الأكواد وتُسحب تلقائياً)</label><input class="i ltr" id="odcode" value="' + e(d.code) + '" placeholder="XXXX-XXXX-XXXX">' +
    '<label class="f">ملاحظة للزبون</label><textarea class="i" id="odnote" style="min-height:70px">' + e(d.code_note || '') + '</textarea>' +
    '<label class="f">المدة (تظهر للزبون مع الكود)</label><select class="i" id="oddur">' + [['', 'بدون مدة'], ['day', 'يوم'], ['3days', '3 أيام'], ['week', 'أسبوع'], ['month', 'شهر']].map(x => '<option value="' + x[0] + '"' + ((d.code_dur || '') === x[0] ? ' selected' : '') + '>' + x[1] + '</option>').join('') + '</select>' +
    '<button class="btn block" style="margin-top:8px" data-xa="odsave" data-id="' + o.id + '">＋ ' + (d.code ? 'حفظ الكود' : 'إضافة الكود') + '</button></div>';
  if (d.accounts.length) h += d.accounts.map(a => '<div class="card"><b class="ltr">' + e(a.email) + '</b><div class="ltr muted">' + e(a.password) + '</div>' + (a.note ? '<div class="muted">' + e(a.note) + '</div>' : '') + '</div>').join('');
  if (d.pending && !d.need_code) h += '<div class="warn">⚠️ المخزون لا يكفي لهذا الطلب — أضف حسابات ثم اضغط الزر.</div>';
  if (o.paid && d.pending && !(d.need_code && !d.accounts.length && !(d.codes||[]).length && false)) h += '<button class="btn ghost block" style="margin-top:8px" data-xa="oassign" data-id="' + o.id + '">🔄 سحب حسابات من المخزون</button>';
  return h;
}
function loadOrderDelivery(ov, id, o) {
  const box = document.createElement('div'); box.id = 'odl'; box.innerHTML = dlvHtml(o.delivery, o); ov.querySelector('.sheet').appendChild(box);
}
/* ───── الرسوم البيانية: مبيعات / تكلفة / ربح بألوان وأرقام ───── */
function vzCard(title, rows, kind, open) {
  rows = rows || [];
  const f = (r, k) => +(r[k] || 0), mx = Math.max(1, ...rows.map(r => Math.max(f(r, 'sales_usd'), f(r, 'cost_usd'), f(r, 'profit_usd'), 0)));
  const sum = k => rows.reduce((a, r) => a + f(r, k), 0), sumK = k => rows.reduce((a, r) => a + f(r, k), 0);
  const ser = [['s', 'المبيعات', 'sales'], ['c', 'التكلفة', 'cost'], ['p', 'الربح', 'profit']];
  const h = v => Math.max(0, v) / mx * 100;
  const lab = r => kind === 'day' ? r.key.slice(8) : r.key.slice(5);
  const nm = r => kind === 'day' ? r.key : r.key;
  const every = kind === 'day' ? 5 : 1;
  const tip = r => e(nm(r)) + '|' + ser.map(x => x[1] + ': ' + U(f(r, x[2] + '_usd')) + ' · ' + K(f(r, x[2] + '_kwd'))).join('|') + '|الطلبات: ' + f(r, 'orders');
  return '<div class="card vz"><h3>' + title + '</h3><div class="vz-leg">' + ser.map(x => '<div class="vz-l"><i class="vz-k ' + x[0] + '"></i><span>' + x[1] + '</span><b class="ltr">' + U(sum(x[2] + '_usd')) + '</b><small class="ltr">' + K(sumK(x[2] + '_kwd')) + '</small></div>').join('') + '</div>' +
    '<div class="vz-wrap"><div class="vz-plot">' +
    [100, 50, 0].map(p => '<div class="vz-g" style="bottom:' + p + '%"><span class="ltr">' + U(mx * p / 100).replace(/\.00$/, '') + '</span></div>').join('') +
    '<div class="vz-bars">' + rows.map((r, i) => '<div class="vg" tabindex="0" data-tip="' + tip(r) + '">' + ser.map(x => '<i class="' + x[0] + '" style="height:' + h(f(r, x[2] + '_usd')) + '%"></i>').join('') + '</div>').join('') + '</div><div class="vz-tip" hidden></div></div>' +
    '<div class="vz-x">' + rows.map((r, i) => '<span>' + ((i % every === 0 || i === rows.length - 1) ? e(lab(r)) : '') + '</span>').join('') + '</div></div>' +
    '<details class="vz-tb"' + (open ? '' : '') + '><summary>عرض جدول الأرقام</summary><div class="vz-tw"><table><thead><tr><th>' + (kind === 'day' ? 'اليوم' : 'الشهر') + '</th><th>المبيعات</th><th>التكلفة</th><th>الربح</th><th>طلبات</th></tr></thead><tbody>' +
    rows.slice().reverse().map(r => '<tr><td class="ltr">' + e(nm(r)) + '</td><td class="ltr">' + U(f(r, 'sales_usd')) + '</td><td class="ltr">' + U(f(r, 'cost_usd')) + '</td><td class="ltr vp">' + U(f(r, 'profit_usd')) + '</td><td>' + f(r, 'orders') + '</td></tr>').join('') + '</tbody></table></div></details></div>';
}
function vzShow(g) {
  const w = g.closest('.vz-wrap'), t = w.querySelector('.vz-tip'); if (!t) return;
  w.querySelectorAll('.vg.on').forEach(x => x.classList.remove('on')); g.classList.add('on');
  const p = (g.dataset.tip || '').split('|'); t.innerHTML = '<b>' + p[0] + '</b>' + p.slice(1).map((x, i) => '<div class="' + (['s', 'c', 'p', ''][i] || '') + '">' + x + '</div>').join('');
  t.hidden = false; const pr = w.querySelector('.vz-plot').getBoundingClientRect(), gr = g.getBoundingClientRect(), tw = t.offsetWidth;
  let l = gr.left - pr.left + gr.width / 2 - tw / 2; l = Math.max(0, Math.min(pr.width - tw, l)); t.style.left = l + 'px';
}
document.addEventListener('pointerover', ev => { const g = ev.target.closest('.vg'); if (g) vzShow(g); });
document.addEventListener('click', ev => { const g = ev.target.closest('.vg'); if (g) vzShow(g); else if (!ev.target.closest('.vz-tip')) document.querySelectorAll('.vz-tip').forEach(t => { t.hidden = true; }); });
document.addEventListener('focusin', ev => { const g = ev.target.closest && ev.target.closest('.vg'); if (g) vzShow(g); });
document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-xa=cfadd],[data-xa=cfdel]'); if (!el) return;
  if (el.dataset.xa === 'cfadd') { const box = document.getElementById('cfrows'); if (box && box.children.length < 12) box.insertAdjacentHTML('beforeend', cfRow()); }
  else { const r = el.closest('.cfrow'); if (r) r.remove(); }
});
document.addEventListener('change', ev => { if (ev.target.name === 'kind') { const f = ev.target.closest('form[data-f=section]'), b = f && f.querySelector('#cfbox'); if (b) b.hidden = ev.target.value !== 'custom'; } });
document.addEventListener('change', guard(async ev => {
  const s = ev.target.closest('[data-xdm]'); if (!s) return;
  await api('delivery/' + s.dataset.xdm, { mode: s.value }, 'PUT'); toast('✓ تم الحفظ'); go('more', 'delivery');
}));
document.addEventListener('submit', guard(async ev => {
  const f = ev.target.closest('form[data-f="stockadd"]'); if (!f) return; ev.preventDefault(); ev.stopImmediatePropagation();
  const fd = Object.fromEntries(new FormData(f)), r = await api('stock/' + f.dataset.id, { email: fd.email, password: fd.password, code: fd.code, dur: fd.dur, note: fd.note });
  toast('✓ أُضيف ' + r.added + ' حساب'); const n = (document.querySelector('.sheet-h h3') || {}).textContent || ''; await stockSheet(+f.dataset.id, n.replace(/^مخزون:\s*/, ''));
}), true);
document.addEventListener('click', guard(async ev => {
  const el = ev.target.closest('[data-xa]'); if (!el) return; const a = el.dataset.xa, id = +el.dataset.id;
  if (a === 'dstock') return stockSheet(id, el.dataset.n);
  if (a === 'ddel') { if (!confirmx('حذف هذا الحساب من المخزون؟')) return; await api('stock-item/' + id, undefined, 'DELETE'); toast('تم الحذف'); return stockSheet(+el.dataset.p, el.dataset.n); }
  if (a === 'odsave') { const v = ($('#odcode') || {}).value || ''; await api('orders/' + id, { delivery_text: v, delivery_note: ($('#odnote') || {}).value || '', delivery_dur: ($('#oddur') || {}).value || '' }, 'PUT'); toast('✓ حُفظ الكود وظهر للزبون'); return orderSheet(id); }
  if (a === 'opaid') { const r = await api('orders/' + id + '/paid', {}); toast('✓ تم تأكيد الدفع' + (r.assigned ? ' وسُحب ' + r.assigned + ' حساب' : '')); await orderSheet(id); if (tab === 'orders') vOrders(); return; }
  if (a === 'oassign') { const r = await api('orders/' + id + '/assign', {}); toast(r.assigned ? '✓ سُحب ' + r.assigned + ' حساب' : 'لا يوجد مخزون كافٍ', !r.assigned); return orderSheet(id); }
}));
document.addEventListener('click', guard(async ev => {
  const el = ev.target.closest('[data-xa]'); if (!el) return; const a = el.dataset.xa, id = +el.dataset.id;
  const reload = () => go('more', sub);
  if (a === 'anew') auctionSheet();
  else if (a === 'aedit') auctionSheet(AUC.find(x => x.id === id));
  else if (a === 'abids') { const d = await api('auctions/' + id + '/bids'); sheet('المزايدات', d.bids.length ? d.bids.map(b => '<div class="card"><div class="row sb"><b class="ltr">' + K(b.amount) + '</b><span class="muted ltr">' + e(b.at) + '</span></div><div>' + e(b.name) + ' — <span class="ltr muted">' + e(b.email) + (b.phone ? ' • ' + e(b.phone) : '') + '</span></div><button class="btn red sm" style="margin-top:8px" data-xa="bdel" data-id="' + b.id + '">حذف هذه المزايدة</button></div>').join('') : '<div class="empty">لا توجد مزايدات</div>'); }
  else if (a === 'bdel') { if (!confirmx('حذف هذه المزايدة؟')) return; await api('bids/' + id, undefined, 'DELETE'); closeSheet(); toast('تم الحذف'); reload(); }
  else if (a === 'acancel') { await api('auctions/' + id + '/cancel', {}); toast('تم'); reload(); }
  else if (a === 'adel') { if (!confirmx('حذف المزاد وكل مزايداته نهائياً؟')) return; await api('auctions/' + id, undefined, 'DELETE'); toast('تم الحذف'); reload(); }
  else if (a === 'ccopy') { try { await navigator.clipboard.writeText(el.dataset.v); toast('تم نسخ الكود'); } catch (x) { toast(el.dataset.v); } }
  else if (a === 'cdel') { if (!confirmx('حذف هذا الكود؟')) return; await api('codes/' + id, undefined, 'DELETE'); toast('تم الحذف'); reload(); }
  else if (a === 'mopen') memberSheet(id);
  else if (a === 'mban') { await api('members/' + id, { banned: +el.dataset.v }, 'PUT'); closeSheet(); toast('تم'); reload(); }
  else if (a === 'mver') { await api('members/' + id, { verified: 1 }, 'PUT'); closeSheet(); toast('تم التفعيل'); reload(); }
  else if (a === 'mreseller') { const v = +el.dataset.v; if (v && !confirmx('ترقية هذا العضو إلى بائع؟ سيظهر له سعر البائع في المنتجات المحددة.')) return; await api('members/' + id, { is_reseller: v }, 'PUT'); closeSheet(); toast(v ? 'تمت الترقية' : 'تم الإلغاء'); go('more', 'members'); }
}));
document.addEventListener('submit', guard(async ev => {
  const f = ev.target.closest('form[data-f="auction"], form[data-f="wallet"], form[data-f="reseller-wallet"], form[data-f="codegen"]'); if (!f) return; ev.preventDefault();
  const k = f.dataset.f, id = f.dataset.id, fd = Object.fromEntries(new FormData(f));
  if (k === 'codegen') {
    const d = await api('codes', { amount: fd.amount, count: fd.count, note: fd.note });
    go('more', 'codes');
    sheet('تم إنشاء ' + d.codes.length + ' كود', '<p class="muted">المبلغ لكل كود: <b class="ltr">' + K(d.amount) + '</b></p>' + d.codes.map(c => '<div class="card row sb"><b class="ltr" style="letter-spacing:.06em">' + e(c) + '</b><button class="btn ghost sm" data-xa="ccopy" data-v="' + e(c) + '">نسخ</button></div>').join('') + (d.codes.length > 1 ? '<button class="btn block" data-xa="ccopy" data-v="' + e(d.codes.join('\n')) + '">نسخ الكل</button>' : ''));
    return;
  }
  if (k === 'auction') { const body = Object.assign({}, fd, { visible: f.visible.checked ? 1 : 0 }); await api(id ? 'auctions/' + id : 'auctions', body, id ? 'PUT' : 'POST'); closeSheet(); toast('تم الحفظ'); go('more', 'auctions'); }
  else { const isRes = k === 'reseller-wallet'; const op = (ev.submitter && ev.submitter.value) === 'sub' ? -1 : 1, amt = Math.abs(parseFloat(String(fd.amount).replace(/[^0-9.\-]/g, ''))); if (!(amt > 0)) return toast('أدخل مبلغاً صحيحاً', true); if (op < 0 && !confirmx('خصم ' + amt + ' د.ك من رصيد ' + (isRes ? 'البائع' : 'الزبون') + '؟')) return; await api('members/' + id + (isRes ? '/reseller-wallet' : '/wallet'), { amount: op * amt, note: fd.note || (op < 0 ? 'خصم من الإدارة' : 'شحن من الإدارة') }); closeSheet(); toast(op < 0 ? 'تم الخصم' : 'تم الشحن'); go('more', 'members'); }
}));

document.addEventListener('change', ev => { if (ev.target.id === 'sscope') scopeBox(); });
boot();
})();
