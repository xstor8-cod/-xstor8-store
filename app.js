(function () {
'use strict';
/* ───────── نصوص الواجهة ───────── */
const T = {
  ar: {
    home:'الرئيسية',cart:'السلة',search:'بحث',track:'تتبع الطلب',contact:'تواصل معنا',add:'أضف للسلة',details:'التفاصيل',added:'تمت الإضافة إلى السلة',
    soldout:'نفد',sold:'مباع',subtotal:'المجموع الفرعي',discount:'الخصم',total:'الإجمالي',coupon:'كود الخصم',apply:'تطبيق',checkout:'إتمام الطلب',
    name:'الاسم',email:'البريد الإلكتروني',contactf:'واتساب أو تيليجرام للتواصل',contactph:'+965xxxxxxxx أو @username',notes:'ملاحظات (اختياري)',place:'تأكيد وتسجيل الطلب',
    done_t:'تم تسجيل طلبك بنجاح',order_no:'رقم الطلب',copy:'نسخ',copied:'تم النسخ',invoice:'عرض الفاتورة',
    agree:'أوافق',disagree:'لا أوافق',more:'المزيد',less:'أقل',terms:'الشروط والأحكام',blocked:'لا يمكنك استخدام المتجر دون الموافقة على الشروط والأحكام.',review:'مراجعة الشروط',
    close:'إغلاق',req_ph:'اكتب تفاصيل طلبك هنا…',send:'إرسال الطلب',sent:'تم إرسال طلبك، سنتواصل معك قريباً',empty_cart:'سلتك فارغة',shop:'تصفح المتجر',
    search_ph:'ابحث عن منتج…',all_sections:'كل الأقسام',min:'أقل سعر',max:'أعلى سعر',sort:'الترتيب',sort0:'الافتراضي',sort1:'الأقل سعراً',sort2:'الأعلى سعراً',
    no_results:'لا توجد نتائج مطابقة',track_ph:'أدخل رقم الطلب مثل XS-261202-ABCDE',track_btn:'تتبع',st_new:'جديد',st_processing:'قيد التنفيذ',st_completed:'مكتمل',st_cancelled:'ملغي',
    from:'من',qty:'الكمية',remove:'حذف',pay_note:'يجب دفع قيمة الطلب قبل التنفيذ. تواصل معنا لإتمام الدفع وتسليم الطلب.',pay_wa:'إتمام الدفع عبر واتساب',
    risk:'تنبيه مهم',empty_sec:'لا توجد منتجات في هذا القسم حالياً.',hero_btn:'تصفح الأقسام',sections:'الأقسام',you_email:'أدخل بريدك الإلكتروني ليصلك رقم الطلب والفاتورة.',
    inv_mail:'ستصلك نسخة من الفاتورة على بريدك الإلكتروني.',inv_manual:'يمكنك عرض الفاتورة وحفظها من الزر أدناه، وسنتواصل معك لتأكيد الدفع.',
    sell_acc:'هل لديك حساب تريد عرضه للبيع؟',sell_acc_d:'تواصل معنا وسيقوم فريقنا بمراجعة الحساب وإضافته بعد الموافقة.',sell_btn:'عرض حسابي للبيع',
    support:'الدعم والتواصل',follow:'نخدمك عبر',off:'خصم',err:'حدث خطأ، حاول مجدداً',loading:'جارٍ التحميل…',ends:'ينتهي العرض',wa_hi:'مرحباً، رقم طلبي',
    your_name:'اسمك',your_email:'بريدك الإلكتروني (اختياري)',your_contact:'واتساب / تيليجرام',acc_details:'اكتب تفاصيل الحساب (اللعبة، المستوى، السعر المتوقع…)',
    rights:'جميع الحقوق محفوظة',eyebrow:'متجر المنتجات الرقمية',t1:'الدفع والتسليم عبر واتساب',t2:'الفاتورة تصلك على بريدك',t3:'تتبّع طلبك برقمه في أي وقت',skip:'تخطَّ إلى المحتوى',back:'رجوع',view_cart:'عرض السلة',need_contact:'أدخل بريدك أو وسيلة تواصل',
  },
  en: {
    home:'Home',cart:'Cart',search:'Search',track:'Track order',contact:'Contact us',add:'Add to cart',details:'Details',added:'Added to cart',
    soldout:'Sold out',sold:'Sold',subtotal:'Subtotal',discount:'Discount',total:'Total',coupon:'Coupon code',apply:'Apply',checkout:'Checkout',
    name:'Name',email:'Email',contactf:'WhatsApp or Telegram',contactph:'+965xxxxxxxx or @username',notes:'Notes (optional)',place:'Confirm & place order',
    done_t:'Your order has been placed',order_no:'Order number',copy:'Copy',copied:'Copied',invoice:'View invoice',
    agree:'I agree',disagree:'I disagree',more:'More',less:'Less',terms:'Terms & Conditions',blocked:'You cannot use the store without accepting the Terms & Conditions.',review:'Review terms',
    close:'Close',req_ph:'Write your request here…',send:'Send request',sent:'Your request was sent. We will contact you soon.',empty_cart:'Your cart is empty',shop:'Browse the store',
    search_ph:'Search products…',all_sections:'All sections',min:'Min price',max:'Max price',sort:'Sort',sort0:'Default',sort1:'Price: low to high',sort2:'Price: high to low',
    no_results:'No matching results',track_ph:'Enter order number e.g. XS-261202-ABCDE',track_btn:'Track',st_new:'New',st_processing:'Processing',st_completed:'Completed',st_cancelled:'Cancelled',
    from:'From',qty:'Qty',remove:'Remove',pay_note:'Payment is required before the order is processed. Contact us to pay and receive your order.',pay_wa:'Pay via WhatsApp',
    risk:'Important notice',empty_sec:'No products in this section yet.',hero_btn:'Browse sections',sections:'Sections',you_email:'Enter your email to receive the order number and invoice.',
    inv_mail:'A copy of the invoice will be emailed to you.',inv_manual:'You can view and save the invoice with the button below. We will contact you to confirm payment.',
    sell_acc:'Have an account you want to sell?',sell_acc_d:'Contact us. Our team reviews the account and lists it after approval.',sell_btn:'Submit my account',
    support:'Support & contact',follow:'Reach us on',off:'off',err:'Something went wrong, please try again',loading:'Loading…',ends:'Offer ends',wa_hi:'Hello, my order number is',
    your_name:'Your name',your_email:'Your email (optional)',your_contact:'WhatsApp / Telegram',acc_details:'Describe the account (game, level, expected price…)',
    rights:'All rights reserved',eyebrow:'Digital products store',t1:'Payment and delivery via WhatsApp',t2:'Invoice sent to your email',t3:'Track your order anytime',skip:'Skip to content',back:'Back',view_cart:'View cart',need_contact:'Enter your email or a contact method',
  }
};

/* ───────── الحالة ───────── */
const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
let S = null;                       // بيانات المتجر
let lang = LS.get('xs_lang', 'ar');
let cur = LS.get('xs_cur', '');
let cart = []; try { cart = JSON.parse(LS.get('xs_cart', '[]')) || []; } catch (e) { cart = []; }
let coupon = null;                  // {code,discount_usd,discount_kwd}
const picked = {};                  // اختيار المدة لكل منتج
let loadedAt = 0, termsOpen = false;
const t = k => (T[lang][k] != null ? T[lang][k] : k);
const e = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const L = (o, f) => (lang === 'en' && o[f + '_en'] ? o[f + '_en'] : o[f + '_ar']);
const $ = (s, el) => (el || document).querySelector(s);
const app = $('#app');

function toast(msg, err) { const el = $('#toast'); el.textContent = msg; el.className = 'show' + (err ? ' err' : ''); clearTimeout(toast._t); toast._t = setTimeout(() => el.className = '', 2600); }
async function api(path, body, method) {
  const r = await fetch(path, { method: method || (body ? 'POST' : 'GET'), headers: body ? { 'Content-Type': 'application/json' } : {}, body: body ? JSON.stringify(body) : undefined });
  let d = {}; try { d = await r.json(); } catch (x) {}
  if (!r.ok) { const er = new Error((lang === 'en' ? d.error_en : d.error_ar) || d.error || t('err')); er.status = r.status; throw er; }
  return d;
}
async function load(force) {
  if (!force && S && Date.now() - loadedAt < 60000) return;
  S = await api('/api/store'); loadedAt = Date.now();
  if (!cur) cur = S.settings.default_currency === 'USD' ? 'USD' : 'KWD';
  const st = S.settings;
  document.title = st.store_name;
  document.body.style.setProperty('--wm', "url('" + ((!st.logo_url || /^\/static\/logo\.(png|svg)$/.test(st.logo_url)) ? '/static/wm-logo.png' : st.logo_url) + "')");
  document.body.classList.toggle('nowm', st.watermark !== '1');
}
const saveCart = () => { LS.set('xs_cart', JSON.stringify(cart)); };

/* ───────── مساعدات الأسعار والبيانات ───────── */
function fmt(v, derived) {
  if (cur === 'KWD') { let s = Number(v).toFixed(3); if (s.endsWith('0')) s = s.slice(0, -1); return (derived ? '≈ ' : '') + s + (lang === 'ar' ? ' د.ك' : ' KWD'); }
  return '$' + (Math.abs(v - Math.round(v)) < 1e-9 ? Math.round(v) : Number(v).toFixed(2));
}
const unit = o => cur === 'KWD' ? o.price_kwd : o.price_usd;
const oldp = o => cur === 'KWD' ? o.old_kwd : o.old_usd;
const prodById = id => S.products.find(p => p.id === id);
const secById = id => S.sections.find(s => s.id === id);
const secBySlug = s => S.sections.find(x => x.slug === s);
function findOpt(oid) { for (const p of S.products) { const o = p.options.find(x => x.id === oid); if (o) return { p, o }; } return null; }
function cartLines() {
  const out = [];
  cart = cart.filter(c => findOpt(c.o));
  for (const c of cart) { const f = findOpt(c.o); out.push({ p: f.p, o: f.o, q: Math.max(1, Math.min(c.q, f.o.max_qty || 1)) }); }
  return out;
}
const cartCount = () => cart.reduce((a, c) => a + c.q, 0);
function totals() {
  const ls = cartLines(); let su = 0, sk = 0;
  ls.forEach(l => { su += l.q * l.o.price_usd; sk += l.q * l.o.price_kwd; });
  const du = coupon ? coupon.discount_usd : 0, dk = coupon ? coupon.discount_kwd : 0;
  const sub = cur === 'KWD' ? sk : su, dis = cur === 'KWD' ? dk : du;
  return { ls, sub, dis, tot: Math.max(0, sub - dis) };
}
const ICON = {"wa": "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52s.198-.298.298-.497c.099-.198.05-.371-.025-.52s-.669-1.612-.916-2.207c-.242-.579-.487-.5-.669-.51a13 13 0 0 0-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074s2.096 3.2 5.077 4.487c.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413s.248-1.289.173-1.413c-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.82 9.82 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.82 11.82 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.9 11.9 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.82 11.82 0 0 0-3.48-8.413", "tg": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm4.962 7.224c.1-.002.321.023.465.14a.5.5 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024q-.159.037-5.061 3.345-.72.495-1.302.48c-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789q.04-.324.893-.663 5.247-2.286 6.998-3.014c3.332-1.386 4.025-1.627 4.476-1.635", "tt": "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07", "ig": "M7.03.084c-1.277.06-2.149.264-2.91.563a5.9 5.9 0 0 0-2.124 1.388 5.9 5.9 0 0 0-1.38 2.127C.321 4.926.12 5.8.064 7.076s-.069 1.688-.063 4.947.021 3.667.083 4.947c.061 1.277.264 2.149.563 2.911.308.789.72 1.457 1.388 2.123a5.9 5.9 0 0 0 2.129 1.38c.763.295 1.636.496 2.913.552 1.278.056 1.689.069 4.947.063s3.668-.021 4.947-.082c1.28-.06 2.147-.265 2.91-.563a5.9 5.9 0 0 0 2.123-1.388 5.9 5.9 0 0 0 1.38-2.129c.295-.763.496-1.636.551-2.912.056-1.28.07-1.69.063-4.948-.006-3.258-.02-3.667-.081-4.947-.06-1.28-.264-2.148-.564-2.911a5.9 5.9 0 0 0-1.387-2.123 5.86 5.86 0 0 0-2.128-1.38C19.074.322 18.202.12 16.924.066 15.647.009 15.236-.006 11.977 0S8.31.021 7.03.084m.14 21.693c-1.17-.05-1.805-.245-2.228-.408a3.7 3.7 0 0 1-1.382-.895 3.7 3.7 0 0 1-.9-1.378c-.165-.423-.363-1.058-.417-2.228-.06-1.264-.072-1.644-.08-4.848-.006-3.204.006-3.583.061-4.848.05-1.169.246-1.805.408-2.228.216-.561.477-.96.895-1.382a3.7 3.7 0 0 1 1.379-.9c.423-.165 1.057-.361 2.227-.417 1.265-.06 1.644-.072 4.848-.08 3.203-.006 3.583.006 4.85.062 1.168.05 1.804.244 2.227.408.56.216.96.475 1.382.895s.681.817.9 1.378c.165.422.362 1.056.417 2.227.06 1.265.074 1.645.08 4.848.005 3.203-.006 3.583-.061 4.848-.051 1.17-.245 1.805-.408 2.23-.216.56-.477.96-.896 1.38a3.7 3.7 0 0 1-1.378.9c-.422.165-1.058.362-2.226.418-1.266.06-1.645.072-4.85.079s-3.582-.006-4.848-.06m9.783-16.192a1.44 1.44 0 1 0 1.437-1.442 1.44 1.44 0 0 0-1.437 1.442M5.839 12.012a6.161 6.161 0 1 0 12.323-.024 6.162 6.162 0 0 0-12.323.024M8 12.008A4 4 0 1 1 12.008 16 4 4 0 0 1 8 12.008"};
const SI = {
  search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/></svg>',
  bag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8V7a3 3 0 0 1 6 0v1"/></svg>',
  chat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 5h14a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-8l-5 4v-4H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z"/></svg>',
  mail: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="m4 7 8 6 8-6"/></svg>',
  pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-6-5.2-6-10a6 6 0 1 1 12 0c0 4.800-6 10-6 10Z"/><circle cx="12" cy="11" r="2"/></svg>'
};
const ic = k => '<svg class="bi" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="' + ICON[k] + '"/></svg>';
const links = () => { const s = S.settings, wa = (s.whatsapp || '').replace(/\D/g, ''); return { wa: 'https://wa.me/' + wa, tg: 'https://t.me/' + (s.telegram || '').replace(/^@/, ''), tt: 'https://www.tiktok.com/@' + (s.tiktok || '').replace(/^@/, ''), ig: 'https://www.instagram.com/' + igName(s).toLowerCase() }; };
const igName = s => (s.instagram || '').trim().replace(/^https?:\/\/(www\.)?instagram\.com\//i, '').replace(/^@/, '').replace(/[\/?].*$/, '');
const igBtn = (st, l, cls) => igName(st) ? '<a class="' + cls + '" target="_blank" rel="noopener" href="' + l.ig + '">' + ic('ig') + ' Instagram <span class="ltr">@' + e(igName(st)) + '</span></a>' : '';
function descList(d, lines) {
  const a = String(d || '').split('\n').map(x => x.trim()).filter(Boolean);
  return lines ? a.slice(0, lines).join(' • ') : (a.length > 1 ? '<ul class="feat">' + a.map(x => '<li>' + e(x) + '</li>').join('') + '</ul>' : '<p>' + e(a[0] || '') + '</p>');
}
const phImg = p => { const s = secById(p.section_id) || {}; return '<div class="ph">' + e(s.icon || '✦') + '<small>' + e(p.name_en || p.name_ar) + '</small></div>'; };
const secIc = x => x.image ? '<img class="simg" loading="lazy" decoding="async" alt="" src="' + e(x.image) + '">' : '<span class="simg" aria-hidden="true">' + e(x.icon) + '</span>';
const imgOr = (p, i) => (p.images && p.images[i || 0]) ? '<img loading="lazy" decoding="async" width="600" height="600" alt="' + e(L(p, 'name')) + '" src="' + e(p.images[i || 0]) + '">' : phImg(p);
function priceHtml(o) {
  const old = oldp(o); let h = '<b>' + fmt(unit(o), cur === 'KWD' && o.derived_kwd) + '</b>';
  if (old && old > unit(o)) h += '<s>' + fmt(old, cur === 'KWD' && o.derived_kwd) + '</s>' + (o.percent ? '<span class="pct">-' + Math.round(o.percent) + '%</span>' : '');
  return h;
}
const selOpt = p => { const id = picked[p.id]; return p.options.find(o => o.id === id && o.in_stock) || p.options.find(o => o.in_stock) || p.options[0]; };

/* ───────── البطاقات ───────── */
function pcard(p, i) {
  const o = selOpt(p), sold = p.soldout, sc = secById(p.section_id);
  const label = sc && sc.slug === 'customer-accounts' ? t('sold') : t('soldout');
  return '<article class="pcard" id="pc-' + p.id + '"">' +
    '<div class="pimg" data-act="detail" data-id="' + p.id + '">' + imgOr(p) +
    (sold ? '<span class="tag red">' + label + '</span>' : (p.badge ? '<span class="tag">' + e(p.badge) + '</span>' : (o.on_sale ? '<span class="tag">-' + Math.round(o.percent) + '%</span>' : ''))) + '</div>' +
    '<div class="pbody"><h3>' + e(L(p, 'name')) + '</h3><p class="pdesc">' + e(descList(L(p, 'desc'), 3)) + '</p>' +
    '<div class="opts">' + p.options.map(x => '<button class="opt' + (x.id === o.id ? ' on' : '') + '" data-act="opt" data-p="' + p.id + '" data-o="' + x.id + '"' + (x.in_stock ? '' : ' disabled') + '>' + e(L(x, 'label')) + '</button>').join('') + '</div>' +
    '<div class="price">' + priceHtml(o) + '</div>' +
    '<div class="prow"><button class="btn" data-act="add" data-o="' + o.id + '"' + (sold || !o.in_stock ? ' disabled' : '') + '>' + SI.bag + ' ' + t('add') + '</button><button class="btn ghost" data-act="detail" data-id="' + p.id + '">' + t('details') + '</button></div></div></article>';
}
const grid = ps => ps.length ? '<div class="grid">' + ps.map(pcard).join('') + '</div>' : '<div class="empty"><div class="big">🗂️</div>' + t('empty_sec') + '</div>';

/* ───────── الصفحات ───────── */
function header() {
  const st = S.settings, tops = S.sections.filter(x => !x.parent_id);
  const h = location.hash || '#/';
  return (st['announcement_' + lang] ? '<div class="ann">' + e(st['announcement_' + lang]) + '</div>' : '') +
    '<header class="top"><div class="top-in"><a class="logo" href="#/"><img src="' + e(st.logo_url) + '" alt="" width="40" height="40"><span class="brand">' + e(st.store_name) + '</span></a><span class="sp"></span>' +
    '<div class="seg" aria-label="currency"><button data-act="cur" data-v="KWD" class="' + (cur === 'KWD' ? 'on' : '') + '">KWD</button><button data-act="cur" data-v="USD" class="' + (cur === 'USD' ? 'on' : '') + '">USD</button></div>' +
    '<div class="seg"><button data-act="lang" data-v="ar" class="' + (lang === 'ar' ? 'on' : '') + '">عربي</button><button data-act="lang" data-v="en" class="' + (lang === 'en' ? 'on' : '') + '">EN</button></div>' +
    '<a class="iconbtn" href="#/search" aria-label="' + t('search') + '">' + SI.search + '</a>' +
    '<a class="iconbtn" href="#/cart" aria-label="' + t('cart') + '">' + SI.bag + (cartCount() ? '<span class="badge">' + cartCount() + '</span>' : '') + '</a></div>' +
    '<nav class="nav"><div class="nav-in"><a href="#/" class="' + (h === '#/' ? 'on' : '') + '">' + t('home') + '</a>' +
    tops.map(s => { const on = h.indexOf('#/s/' + s.slug) === 0 || (secBySlug(h.split('/')[2]) || {}).parent_id === s.id; return '<a href="#/s/' + s.slug + '" class="' + (on ? 'on' : '') + '">' + e(s.icon) + ' ' + e(L(s, 'name')) + '</a>'; }).join('') +
    '<a href="#/track" class="' + (h.indexOf('#/track') === 0 ? 'on' : '') + '">' + t('track') + '</a><a href="#/contact" class="' + (h === '#/contact' ? 'on' : '') + '">' + t('contact') + '</a></div></nav></header>';
}
function footer() {
  const st = S.settings, l = links();
  return '<footer><div class="foot-in"><div><div class="brand">' + e(st.store_name) + '</div><p>' + e(st['tagline_' + lang] || st.tagline_ar) + '</p></div>' +
    '<div><b>' + t('support') + '</b><div class="contacts" style="margin-top:10px"><a class="cbtn wa" target="_blank" rel="noopener" href="' + l.wa + '">' + ic('wa') + ' WhatsApp <span class="ltr">' + e(st.whatsapp) + '</span></a>' +
    '<a class="cbtn" target="_blank" rel="noopener" href="' + l.tg + '">' + ic('tg') + ' Telegram <span class="ltr">@' + e((st.telegram || '').replace(/^@/, '')) + '</span></a>' +
    '<a class="cbtn" target="_blank" rel="noopener" href="' + l.tt + '">' + ic('tt') + ' TikTok <span class="ltr">@' + e((st.tiktok || '').replace(/^@/, '')) + '</span></a>' + igBtn(st, l, 'cbtn') + '</div></div></div>' +
    '<div class="copy"><a data-act="terms-view">' + t('terms') + '</a><a href="#/track">' + t('track') + '</a>© ' + new Date().getFullYear() + ' <span class="brand">' + e(st.store_name) + '</span> — ' + t('rights') + '</div></footer>';
}
function shell(inner) {
  app.innerHTML = '<button class="skip" data-act="skip">' + t('skip') + '</button>' + header() + '<main id="main" tabindex="-1">' + inner + '</main>' + footer(); window.scrollTo(0, 0); reveal();
}
let _io = null;
function reveal() {
  const els = document.querySelectorAll('main .sec-card, main .pcard, main .panel, main .sec-head, main h1, .hero, .trust, .chips');
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (_io) _io.disconnect();
  _io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); _io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
  els.forEach((el, i) => { el.classList.add('rv'); el.style.transitionDelay = Math.min((i % 6) * 60, 300) + 'ms'; _io.observe(el); });
}

function heroStage(st, tops) {
  const pics = tops.map(s => s.image).filter(Boolean).slice(0, 3);
  while (pics.length && pics.length < 3) pics.push(pics[pics.length % pics.length]);
  const sp = [[8, 14, 0], [88, 22, 1.2], [14, 82, .6], [80, 76, 1.8], [50, 4, 2.4], [96, 52, 3]].map(p => '<i class="spk" style="inset-inline-start:' + p[0] + '%;top:' + p[1] + '%;animation-delay:' + p[2] + 's"></i>').join('');
  return '<div class="hero-art" aria-hidden="true"><div class="stage" id="stage">' +
    '<svg class="ring r1" viewBox="0 0 400 400"><circle cx="200" cy="200" r="196" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="2 10"/></svg>' +
    '<svg class="ring r2" viewBox="0 0 400 400"><circle cx="200" cy="200" r="168" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="90 40 6 40"/></svg>' +
    pics.map((u, i) => '<div class="orb o' + (i + 1) + '"><div class="orbi"><img src="' + e(u) + '" alt="" loading="lazy" decoding="async"></div></div>').join('') +
    '<div class="tilt"><div class="logo-card"><img src="' + e(st.logo_url) + '" alt="" decoding="async" fetchpriority="high"></div></div>' + sp + '</div></div>';
}
function pageHome() {
  const tops = S.sections.filter(x => !x.parent_id), st = S.settings;
  shell('<section class="hero"><div class="hero-txt"><span class="eyebrow">' + t('eyebrow') + '</span><h1 class="brand">' + e(st.store_name) + '</h1><p>' + e(st['tagline_' + lang] || st.tagline_ar) + '</p>' +
    '<div class="hero-cta"><a class="btn" href="#sections" data-act="scroll-sec">' + t('hero_btn') + '</a><a class="tlink" href="#/track">' + t('track') + '</a></div></div>' +
    heroStage(st, tops) +
    '<ul class="trust"><li>' + ic('wa') + t('t1') + '</li><li>' + SI.mail + t('t2') + '</li><li>' + SI.pin + t('t3') + '</li></ul></section>' +
    '<div class="sec-head"><h2 id="sections">' + t('sections') + '</h2></div><div class="sec-grid">' + tops.map(s => '<a class="sec-card" href="#/s/' + s.slug + '">' + secIc(s) + '<b>' + e(L(s, 'name')) + '</b><small>' +
      e(L(s, 'desc') || '') + '</small></a>').join('') + '</div>');
}
function pageSection(slug) {
  const s = secBySlug(slug); if (!s) return nf();
  const par = s.parent_id ? secById(s.parent_id) : null, top = par || s, kids = S.sections.filter(x => x.parent_id === top.id);
  let body = '', crumb = '<div class="crumb"><a href="#/">' + t('home') + '</a> / ' + (par ? '<a href="#/s/' + par.slug + '">' + e(L(par, 'name')) + '</a> / ' : '') + e(L(s, 'name')) + '</div>';
  const chips = kids.length ? '<div class="chips">' + (par ? '<a class="chip" href="#/s/' + par.slug + '">' + t('all_sections') + '</a>' : '') + kids.map(k => '<a class="chip' + (k.id === s.id ? ' on' : '') + '" href="#/s/' + k.slug + '">' + e(k.icon) + ' ' + e(L(k, 'name')) + '</a>').join('') + '</div>' : '';
  if (!par && kids.length) {
    body = '<div class="sec-grid">' + kids.map(k => '<a class="sec-card" href="#/s/' + k.slug + '">' + secIc(k) + '<b>' + e(L(k, 'name')) + '</b></a>').join('') + '</div>';
  } else if (s.kind === 'custom') {
    body = requestForm(s.slug);
  } else {
    body = (s.slug === 'customer-accounts' ? sellPanel() : '') + grid(S.products.filter(p => p.section_id === s.id));
  }
  shell(crumb + '<h1>' + e(s.icon) + ' ' + e(L(s, 'name')) + '</h1>' + (L(s, 'desc') ? '<p class="muted">' + e(L(s, 'desc')) + '</p>' : '') + (par ? chips : '') + body);
}
function sellPanel() {
  const l = links();
  return '<div class="panel" style="margin-bottom:18px"><h3>' + t('sell_acc') + '</h3><p class="muted">' + t('sell_acc_d') + '</p><div class="contacts"><a class="btn dark sm" target="_blank" rel="noopener" href="' + l.wa + '">WhatsApp</a>' +
    '<a class="btn dark sm" target="_blank" rel="noopener" href="' + l.tg + '">Telegram</a><button class="btn sm" data-act="sell">' + t('sell_btn') + '</button></div></div>';
}
function requestForm(kind, acc) {
  return '<div class="panel" style="max-width:640px"><form data-form="request" data-kind="' + e(kind) + '"><div class="two"><div><label class="f">' + t('your_name') + '</label><input class="i" name="name" maxlength="80"></div>' +
    '<div><label class="f">' + t('your_contact') + '</label><input class="i ltr" name="contact" maxlength="80" placeholder="' + t('contactph') + '"></div></div><label class="f">' + t('your_email') + '</label><input class="i ltr" type="email" name="email" maxlength="120">' +
    '<label class="f">' + (acc ? t('acc_details') : t('req_ph')) + '</label><textarea class="i" name="message" maxlength="2000" required placeholder="' + t('req_ph') + '"></textarea><p class="muted">' + t('need_contact') + '</p>' +
    '<button class="btn block" type="submit">' + t('send') + '</button></form></div>';
}
function pageCart() {
  const T0 = totals();
  if (!T0.ls.length) return shell('<div class="empty"><div class="big gold">' + SI.bag.replace('<svg','<svg width="56" height="56"') + '</div><h2>' + t('empty_cart') + '</h2><a class="btn" href="#/">' + t('shop') + '</a></div>');
  shell('<h1>' + t('cart') + '</h1><div class="cart-wrap"><div class="panel">' + T0.ls.map(l => '<div class="line"><div class="th">' + (l.p.images[0] ? '<img alt="" src="' + e(l.p.images[0]) + '">' : e((secById(l.p.section_id) || {}).icon || '✦')) + '</div><div><b>' + e(L(l.p, 'name')) + '</b><div class="muted">' + e(L(l.o, 'label')) + ' — ' + fmt(unit(l.o), cur === 'KWD' && l.o.derived_kwd) + '</div>' +
    '<div class="qty"><button data-act="dec" data-o="' + l.o.id + '">−</button><span>' + l.q + '</span><button data-act="inc" data-o="' + l.o.id + '">+</button></div></div><div style="text-align:end"><b>' + fmt(unit(l.o) * l.q, cur === 'KWD' && l.o.derived_kwd) + '</b><br><button class="btn ghost sm" data-act="del" data-o="' + l.o.id + '">✕ ' + t('remove') + '</button></div></div>').join('') + '</div>' + summary(T0, true) + '</div>');
}
function summary(T0, withBtn) {
  return '<div class="panel"><div class="coupon"><input class="i ltr" id="cp" placeholder="' + t('coupon') + '" value="' + e(coupon ? coupon.code : '') + '"><button class="btn dark" data-act="coupon">' + t('apply') + '</button></div><div class="sum"><div><span>' + t('subtotal') + '</span><span>' + fmt(T0.sub) + '</span></div>' +
    (T0.dis ? '<div style="color:var(--ok)"><span>' + t('discount') + ' (' + e(coupon.code) + ')</span><span>-' + fmt(T0.dis) + '</span></div>' : '') + '<div class="tot"><span>' + t('total') + '</span><span>' + fmt(T0.tot) + '</span></div></div>' +
    (withBtn ? '<a class="btn block" style="margin-top:12px" href="#/checkout">' + t('checkout') + '</a>' : '') + '</div>';
}
function pageCheckout() {
  const T0 = totals(); if (!T0.ls.length) { location.hash = '#/cart'; return; }
  const last = JSON.parse(LS.get('xs_cust', '{}') || '{}');
  shell('<h1>' + t('checkout') + '</h1><div class="cart-wrap"><div class="panel"><form data-form="order"><div class="two"><div><label class="f">' + t('name') + ' *</label><input class="i" name="name" required maxlength="80" value="' + e(last.name || '') + '"></div>' +
    '<div><label class="f">' + t('contactf') + ' *</label><input class="i ltr" name="contact" required maxlength="80" placeholder="' + t('contactph') + '" value="' + e(last.contact || '') + '"></div></div>' +
    '<label class="f">' + t('email') + ' *</label><input class="i ltr" type="email" name="email" required maxlength="120" value="' + e(last.email || '') + '"><p class="muted">' + t('you_email') + '</p>' +
    '<label class="f">' + t('notes') + '</label><textarea class="i" name="notes" maxlength="500" style="min-height:80px"></textarea><div class="risk" style="margin:12px 0">' + t('pay_note') + '</div><button class="btn block" type="submit">' + t('place') + '</button></form></div>' + summary(T0, false) + '</div>');
}
function pageDone() {
  let d = null; try { d = JSON.parse(sessionStorage.getItem('xs_last')); } catch (x) {}
  if (!d) { location.hash = '#/'; return; }
  const l = links(), msg = encodeURIComponent(t('wa_hi') + ' ' + d.order_no);
  const tot = (d.currency === 'KWD' ? Number(d.total_kwd).toFixed(3).replace(/0$/, '') + (lang === 'ar' ? ' د.ك' : ' KWD') : '$' + d.total_usd);
  shell('<div class="panel done" style="max-width:640px;margin:0 auto"><div style="font-size:54px">✅</div><h2>' + t('done_t') + '</h2><div class="muted">' + t('order_no') + '</div><div class="ono" id="ono">' + e(d.order_no) + '</div>' +
    '<button class="btn ghost sm" data-act="copy" data-v="' + e(d.order_no) + '">' + t('copy') + '</button><p><b>' + t('total') + ': ' + e(tot) + '</b></p><p class="muted">' + (d.email_enabled ? t('inv_mail') : t('inv_manual')) + '</p>' +
    '<div class="risk" style="text-align:start">' + t('pay_note') + '</div><div class="contacts" style="justify-content:center;margin-top:14px"><a class="btn" target="_blank" rel="noopener" href="' + l.wa + '?text=' + msg + '">' + ic('wa') + ' ' + t('pay_wa') + '</a>' +
    '<a class="btn ghost" target="_blank" rel="noopener" href="' + e(d.invoice_url) + '">🧾 ' + t('invoice') + '</a><a class="btn ghost" href="#/track/' + e(d.order_no) + '">' + t('track') + '</a></div></div>');
}
async function pageTrack(no) {
  shell('<h1>' + t('track') + '</h1><div class="panel" style="max-width:640px"><form data-form="track" class="coupon"><input class="i ltr" name="no" placeholder="' + t('track_ph') + '" value="' + e(no || '') + '" required><button class="btn dark" type="submit">' + t('track_btn') + '</button></form><div id="trk"></div></div>');
  if (no) trackRun(no);
}
async function trackRun(no) {
  const box = $('#trk'); if (!box) return; box.innerHTML = '<div class="spin">…</div>';
  try {
    const d = await api('/api/track?order=' + encodeURIComponent(no));
    const order = ['new', 'processing', 'completed'], idx = order.indexOf(d.status);
    const tot = d.currency === 'KWD' ? Number(d.total).toFixed(3).replace(/0$/, '') + (lang === 'ar' ? ' د.ك' : ' KWD') : '$' + d.total;
    box.innerHTML = '<div style="text-align:center"><div class="ono">' + e(d.order_no) + '</div><div class="muted">' + e(d.created_at) + '</div></div>' +
      (d.status === 'cancelled' ? '<div class="cancelled-box">' + t('st_cancelled') + '</div>' : '<div class="steps">' + order.map((s, i) => '<div class="step' + (i <= idx ? ' on' : '') + '"><i>' + (i + 1) + '</i>' + t('st_' + s) + '</div>').join('') + '</div>') +
      '<ul class="feat">' + d.items.map(i => '<li>' + e(L(i, 'name')) + ' — ' + e(L(i, 'label')) + ' × ' + i.qty + '</li>').join('') + '</ul><p><b>' + t('total') + ': ' + e(tot) + '</b></p>';
  } catch (er) { box.innerHTML = '<div class="cancelled-box">' + e(er.message) + '</div>'; }
}
function pageContact() {
  const l = links(), st = S.settings;
  shell('<h1>' + t('contact') + '</h1><div class="panel" style="max-width:640px"><p>' + t('follow') + ':</p><div class="contacts"><a class="btn" target="_blank" rel="noopener" href="' + l.wa + '">' + ic('wa') + ' WhatsApp <span class="ltr">' + e(st.whatsapp) + '</span></a>' +
    '<a class="btn dark" target="_blank" rel="noopener" href="' + l.tg + '">' + ic('tg') + ' Telegram <span class="ltr">@' + e((st.telegram || '').replace(/^@/, '')) + '</span></a>' +
    '<a class="btn ghost" target="_blank" rel="noopener" href="' + l.tt + '">' + ic('tt') + ' TikTok <span class="ltr">@' + e((st.tiktok || '').replace(/^@/, '')) + '</span></a>' + igBtn(st, l, 'btn ghost') + '</div></div>');
}
function effPrice(p) { return Math.min.apply(null, p.options.map(unit)); }
function pageSearch(params) {
  const q = params.get('q') || '', sec = params.get('s') || '', min = params.get('min') || '', max = params.get('max') || '', sort = params.get('sort') || '0';
  const opts = S.sections.map(s => '<option value="' + s.id + '"' + (String(s.id) === sec ? ' selected' : '') + '>' + (s.parent_id ? '— ' : '') + e(L(s, 'name')) + '</option>').join('');
  shell('<h1>' + t('search') + '</h1><div class="filters"><input class="i full" id="fq" placeholder="' + t('search_ph') + '" value="' + e(q) + '"><select class="i" id="fs"><option value="">' + t('all_sections') + '</option>' + opts + '</select>' +
    '<input class="i" id="fmin" type="number" min="0" step="any" placeholder="' + t('min') + '" value="' + e(min) + '"><input class="i" id="fmax" type="number" min="0" step="any" placeholder="' + t('max') + '" value="' + e(max) + '">' +
    '<select class="i" id="fso"><option value="0">' + t('sort0') + '</option><option value="1"' + (sort === '1' ? ' selected' : '') + '>' + t('sort1') + '</option><option value="2"' + (sort === '2' ? ' selected' : '') + '>' + t('sort2') + '</option></select></div><div id="res"></div>');
  searchRun(); const fq = $('#fq'); if (fq && !q) fq.focus();
}
function searchRun() {
  const q = ($('#fq').value || '').trim().toLowerCase(), sec = $('#fs').value, min = parseFloat($('#fmin').value), max = parseFloat($('#fmax').value), so = $('#fso').value;
  const ids = new Set(); if (sec) { ids.add(+sec); S.sections.filter(x => x.parent_id === +sec).forEach(x => ids.add(x.id)); }
  let r = S.products.filter(p => (!sec || ids.has(p.section_id)) && (!q || (p.name_ar + ' ' + p.name_en + ' ' + p.desc_ar + ' ' + p.desc_en).toLowerCase().includes(q)));
  r = r.filter(p => { const v = effPrice(p); return (isNaN(min) || v >= min) && (isNaN(max) || v <= max); });
  if (so === '1') r.sort((a, b) => effPrice(a) - effPrice(b)); else if (so === '2') r.sort((a, b) => effPrice(b) - effPrice(a));
  $('#res').innerHTML = r.length ? grid(r) : '<div class="empty"><div class="big">🔎</div>' + t('no_results') + '</div>';
  const p = new URLSearchParams(); if (q) p.set('q', q); if (sec) p.set('s', sec); if (!isNaN(min)) p.set('min', min); if (!isNaN(max)) p.set('max', max); if (so !== '0') p.set('sort', so);
  history.replaceState(null, '', '#/search' + (p.toString() ? '?' + p : ''));
}
function nf() { shell('<div class="empty"><div class="big">🧭</div><a class="btn" href="#/">' + t('home') + '</a></div>'); }

/* ───────── النوافذ ───────── */
function modal(html, onclose) {
  closeModal(); const ov = document.createElement('div'); ov.className = 'ov'; ov.id = 'modal'; ov.innerHTML = '<div class="modal">' + html + '</div>'; document.body.appendChild(ov); document.body.classList.add('lock');
  ov.addEventListener('click', ev => { if (ev.target === ov && !ov.dataset.locked) closeModal(); }); return ov;
}
function closeModal() { const m = $('#modal'); if (m) m.remove(); if (!termsOpen) document.body.classList.remove('lock'); }
function detailModal(id) {
  const p = prodById(id); if (!p) return; const o = selOpt(p);
  const gal = p.images.length > 1 ? '<div class="gal">' + p.images.map((u, i) => '<img src="' + e(u) + '" class="' + (i ? '' : 'on') + '" data-act="gal" data-src="' + e(u) + '" alt="">').join('') + '</div>' : '';
  modal('<button class="x" data-act="close">✕</button>' + (p.images[0] ? '<img class="bigimg" id="bigimg" alt="" src="' + e(p.images[0]) + '">' : '<div class="bigimg" style="display:flex;align-items:center;justify-content:center">' + phImg(p) + '</div>') + gal +
    '<div class="modal-h"><h2>' + e(L(p, 'name')) + '</h2></div><div class="modal-b">' + descList(L(p, 'desc')) +
    (L(p, 'notice') ? '<div class="risk" style="margin-top:12px"><b>⚠️ ' + t('risk') + '</b>\n' + e(L(p, 'notice')) + '</div>' : '') +
    '<div class="opts" style="margin:14px 0 8px">' + p.options.map(x => '<button class="opt' + (x.id === o.id ? ' on' : '') + '" data-act="mopt" data-p="' + p.id + '" data-o="' + x.id + '"' + (x.in_stock ? '' : ' disabled') + '>' + e(L(x, 'label')) + ' — ' + fmt(unit(x), cur === 'KWD' && x.derived_kwd) + '</button>').join('') + '</div></div>' +
    '<div class="modal-f"><button class="btn" data-act="add" data-o="' + o.id + '" data-close="1"' + (p.soldout ? ' disabled' : '') + '>' + SI.bag + ' ' + t('add') + '</button></div>');
}
function termsModal(viewOnly) {
  const lines = (S.settings['terms_' + lang] || S.settings.terms_ar).split('\n').map(x => x.trim()).filter(Boolean);
  const prev = 4; termsOpen = !viewOnly;
  const render = (full, declined) => {
    const m = $('#modal .modal'); if (!m) return;
    if (declined) { m.innerHTML = '<div class="modal-h"><h2>' + t('terms') + ' — <span class="brand">' + e(S.settings.store_name) + '</span></h2></div><div class="modal-b"><div class="cancelled-box">' + t('blocked') + '</div></div><div class="modal-f"><button class="btn" data-act="t-review">' + t('review') + '</button></div>'; return; }
    m.innerHTML = (viewOnly ? '<button class="x" data-act="close">✕</button>' : '') + '<div class="modal-h"><h2>📜 ' + t('terms') + ' — <span class="brand">' + e(S.settings.store_name) + '</span></h2></div><div class="modal-b"><ol class="terms">' +
      lines.slice(0, full ? lines.length : prev).map(x => '<li>' + e(x) + '</li>').join('') + '</ol>' + (lines.length > prev ? '<button class="btn ghost sm" data-act="t-more" data-full="' + (full ? 0 : 1) + '">' + (full ? t('less') : t('more')) + '</button>' : '') + '</div>' +
      (viewOnly ? '<div class="modal-f"><button class="btn" data-act="close">' + t('close') + '</button></div>' : '<div class="modal-f"><button class="btn" data-act="t-yes">' + t('agree') + '</button><button class="btn ghost" data-act="t-no">' + t('disagree') + '</button></div>');
  };
  const ov = modal(''); if (!viewOnly) ov.dataset.locked = '1'; ov._render = render; render(false);
}

/* ───────── التوجيه ───────── */
async function route() {
  try { await load(); } catch (er) { app.innerHTML = '<div class="spin">' + t('err') + '<br><button class="btn" onclick="location.reload()">↻</button></div>'; return; }
  document.documentElement.lang = lang; document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  const raw = (location.hash || '#/').slice(1), qi = raw.indexOf('?'), path = qi < 0 ? raw : raw.slice(0, qi), params = new URLSearchParams(qi < 0 ? '' : raw.slice(qi + 1));
  const parts = path.split('/').filter(Boolean);
  if (parts[0] === 's' && parts[1]) pageSection(parts[1]);
  else if (parts[0] === 'cart') { await load(true).catch(() => {}); pageCart(); }
  else if (parts[0] === 'checkout') { await load(true).catch(() => {}); pageCheckout(); }
  else if (parts[0] === 'done') pageDone();
  else if (parts[0] === 'track') pageTrack(parts[1]);
  else if (parts[0] === 'search') pageSearch(params);
  else if (parts[0] === 'contact') pageContact();
  else pageHome();
  if (!termsOpen && LS.get('xs_terms', '') !== S.settings.terms_version && !$('#modal')) termsModal(false);
}
function rerender() { route(); }
function updateCard(id) { const p = prodById(id), el = $('#pc-' + id); if (p && el) { const d = document.createElement('div'); d.innerHTML = pcard(p); el.replaceWith(d.firstChild); } }
function updateBadge() { const b = $('.iconbtn[href="#/cart"]'); if (b) b.innerHTML = SI.bag + (cartCount() ? '<span class="badge">' + cartCount() + '</span>' : ''); }
async function revalidateCoupon() {
  if (!coupon) return;
  try { const d = await api('/api/coupon/check', { code: coupon.code, items: cart.map(c => ({ option_id: c.o, qty: c.q })) }); coupon = { code: d.code, discount_usd: d.discount_usd, discount_kwd: d.discount_kwd }; }
  catch (er) { coupon = null; toast(er.message, true); }
}

/* ───────── الأحداث ───────── */
document.addEventListener('click', async ev => {
  const el = ev.target.closest('[data-act]'); if (!el) return; const a = el.dataset.act;
  if (a === 'cur') { cur = el.dataset.v; LS.set('xs_cur', cur); rerender(); }
  else if (a === 'lang') { lang = el.dataset.v; LS.set('xs_lang', lang); rerender(); }
  else if (a === 'opt') { picked[+el.dataset.p] = +el.dataset.o; updateCard(+el.dataset.p); }
  else if (a === 'mopt') { picked[+el.dataset.p] = +el.dataset.o; detailModal(+el.dataset.p); updateCard(+el.dataset.p); }
  else if (a === 'detail') detailModal(+el.dataset.id);
  else if (a === 'gal') { const b = $('#bigimg'); if (b) b.src = el.dataset.src; document.querySelectorAll('.gal img').forEach(i => i.classList.toggle('on', i === el)); }
  else if (a === 'close') closeModal();
  else if (a === 'add') {
    const oid = +el.dataset.o, f = findOpt(oid); if (!f) return; const c = cart.find(x => x.o === oid);
    if (c) { if (c.q < (f.o.max_qty || 1)) c.q++; else return toast(lang === 'ar' ? 'وصلت للحد الأقصى المتاح' : 'Maximum available reached', true); } else cart.push({ o: oid, q: 1 });
    saveCart(); updateBadge(); toast('✓ ' + t('added')); if (el.dataset.close) closeModal(); if (coupon) revalidateCoupon();
  }
  else if (a === 'inc' || a === 'dec' || a === 'del') {
    const oid = +el.dataset.o, c = cart.find(x => x.o === oid), f = findOpt(oid); if (!c) return;
    if (a === 'inc') { if (c.q < (f ? f.o.max_qty : 1)) c.q++; else toast(lang === 'ar' ? 'وصلت للحد الأقصى المتاح' : 'Maximum available reached', true); }
    else if (a === 'dec') c.q = Math.max(1, c.q - 1); else cart = cart.filter(x => x !== c);
    saveCart(); await revalidateCoupon(); rerender();
  }
  else if (a === 'coupon') {
    const code = ($('#cp').value || '').trim(); if (!code) { coupon = null; return rerender(); }
    try { const d = await api('/api/coupon/check', { code, items: cart.map(c => ({ option_id: c.o, qty: c.q })) }); coupon = { code: d.code, discount_usd: d.discount_usd, discount_kwd: d.discount_kwd }; toast('✓ ' + t('discount')); }
    catch (er) { coupon = null; toast(er.message, true); } rerender();
  }
  else if (a === 'copy') { try { await navigator.clipboard.writeText(el.dataset.v); } catch (x) { const r = document.createRange(); r.selectNode($('#ono')); getSelection().removeAllRanges(); getSelection().addRange(r); document.execCommand('copy'); } toast(t('copied')); }
  else if (a === 'sell') { modal('<button class="x" data-act="close">✕</button><div class="modal-h"><h3>' + t('sell_btn') + '</h3></div><div class="modal-b">' + requestForm('account', true) + '</div>'); }
  else if (a === 'terms-view') termsModal(true);
  else if (a === 't-more') { $('#modal')._render(el.dataset.full === '1'); }
  else if (a === 't-yes') { LS.set('xs_terms', S.settings.terms_version); termsOpen = false; closeModal(); }
  else if (a === 't-no') { $('#modal')._render(false, true); }
  else if (a === 't-review') { $('#modal')._render(false); }
  else if (a === 'skip') { const m = $('#main'); if (m) m.focus(); }
  else if (a === 'scroll-sec') { ev.preventDefault(); const s = $('#sections'); if (s) s.scrollIntoView({ behavior: 'smooth' }); }
});
document.addEventListener('submit', async ev => {
  const f = ev.target.closest('form[data-form]'); if (!f) return; ev.preventDefault(); const kind = f.dataset.form, fd = Object.fromEntries(new FormData(f)), btn = f.querySelector('button[type=submit]');
  if (kind === 'track') { const no = (fd.no || '').trim().toUpperCase(); history.replaceState(null, '', '#/track/' + no); return trackRun(no); }
  btn.disabled = true;
  try {
    if (kind === 'request') {
      if (!fd.email && !fd.contact) throw new Error(t('need_contact'));
      await api('/api/custom', { kind: f.dataset.kind, message: fd.message, name: fd.name, email: fd.email, contact: fd.contact });
      f.reset(); closeModal(); toast('✓ ' + t('sent'));
    } else if (kind === 'order') {
      const d = await api('/api/order', { items: cart.map(c => ({ option_id: c.o, qty: c.q })), email: fd.email, name: fd.name, contact: fd.contact, notes: fd.notes, currency: cur, coupon: coupon ? coupon.code : '', lang, accepted_terms: true });
      LS.set('xs_cust', JSON.stringify({ name: fd.name, email: fd.email, contact: fd.contact }));
      sessionStorage.setItem('xs_last', JSON.stringify(d)); cart = []; coupon = null; saveCart(); location.hash = '#/done';
    }
  } catch (er) { toast(er.message, true); }
  btn.disabled = false;
});
document.addEventListener('input', ev => { if (['fq', 'fs', 'fmin', 'fmax', 'fso'].includes(ev.target.id)) searchRun(); });
if (matchMedia('(hover:hover)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.addEventListener('pointermove', ev => {
    const st = document.getElementById('stage'); if (!st) return; const r = st.getBoundingClientRect();
    const x = (ev.clientX - r.left) / r.width - .5, y = (ev.clientY - r.top) / r.height - .5;
    if (Math.abs(x) > 1.2 || Math.abs(y) > 1.2) { st.style.setProperty('--rx', '0deg'); st.style.setProperty('--ry', '0deg'); return; }
    st.style.setProperty('--ry', (x * 18).toFixed(1) + 'deg'); st.style.setProperty('--rx', (-y * 14).toFixed(1) + 'deg');
  }, { passive: true });
}
window.addEventListener('hashchange', () => { if (!$('#modal') || termsOpen) route(); else { closeModal(); route(); } });
route();
})();
