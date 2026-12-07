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
    rights:'جميع الحقوق محفوظة',eyebrow:'متجر المنتجات الرقمية',t1:'الدفع والتسليم عبر واتساب',t2:'الفاتورة تصلك على بريدك',t3:'تتبّع طلبك برقمه في أي وقت',skip:'تخطَّ إلى المحتوى',how_t:'كيف تطلب',h1t:'اختر منتجك',h1d:'تصفّح الأقسام واختر المدة أو النسخة المناسبة لك وأضفها إلى السلة.',h2t:'أكمل الطلب',h2d:'أدخل بياناتك واستلم رقم الطلب والفاتورة على بريدك فوراً.',h3t:'ادفع واستلم',h3d:'تواصل معنا عبر واتساب لإتمام الدفع، ويصلك المنتج بعد تأكيده، وتتابع حالة الطلب من صفحة التتبّع.',back:'رجوع',view_cart:'عرض السلة',need_contact:'أدخل بريدك أو وسيلة تواصل',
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
    rights:'All rights reserved',eyebrow:'Digital products store',t1:'Payment and delivery via WhatsApp',t2:'Invoice sent to your email',t3:'Track your order anytime',skip:'Skip to content',how_t:'How to order',h1t:'Choose your product',h1d:'Browse the sections, pick the duration or version you need and add it to your cart.',h2t:'Place the order',h2d:'Enter your details and get the order number and invoice by email right away.',h3t:'Pay and receive',h3d:'Contact us on WhatsApp to complete payment. You receive the product once it is confirmed, and you can track the order status anytime.',back:'Back',view_cart:'View cart',need_contact:'Enter your email or a contact method',
  }
};

/* ───────── الحالة ───────── */
const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
let S = null;                       // بيانات المتجر
let lang = LS.get('xs_lang', 'ar');
let theme = LS.get('xs_theme', 'dark') === 'light' ? 'light' : 'dark';
function applyTheme() { document.documentElement.setAttribute('data-theme', theme); const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = theme === 'light' ? '#f6f3ec' : '#0e0e12'; const c = document.querySelector('meta[name=color-scheme]'); if (c) c.content = theme; }
applyTheme();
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

function toast(msg, err) { const el = $('#toast'); el.textContent = msg; el.className = 'show' + (err ? ' err' : ''); clearTimeout(toast._t); toast._t = setTimeout(() => el.className = '', String(msg).length > 50 ? 5500 : 2600); }
const _m = n => { const m = document.querySelector('meta[name=' + n + ']'); return m ? m.content : ''; };
const XSK = _m('xs-k'), XSH = _m('xs-h');
/* حماية النسخ: إذا فُتحت هذه الصفحة على نطاق غير نطاق المتجر لا تُعرض أي بيانات */
if (XSK.indexOf('__') === 0) { document.documentElement.innerHTML = '<body style="background:#0e0e12;color:#ece8df;font:16px sans-serif;display:grid;place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center" dir="rtl"><p>هذي الصفحة تشتغل فقط من خلال السيرفر.<br>شغّل server.py وافتح عنوان الموقع بدل فتح الملف مباشرة.</p></body>'; throw new Error('blocked'); }
if (!XSK || (XSH && XSH.indexOf('__') !== 0 && XSH !== location.host.toLowerCase())) { document.documentElement.innerHTML = '<body style="background:#0e0e12"></body>'; throw new Error('blocked'); }
async function api(path, body, method) {
  const r = await fetch(path, { method: method || (body ? 'POST' : 'GET'), headers: Object.assign({ 'X-Requested-With': 'xs', 'X-XS-K': XSK }, body ? { 'Content-Type': 'application/json' } : {}), body: body ? JSON.stringify(body) : undefined });
  let d = {}; try { d = await r.json(); } catch (x) {}
  if (!r.ok) { const er = new Error((lang === 'en' ? d.error_en : d.error_ar) || d.error || t('err')); er.status = r.status; throw er; }
  return d;
}
async function load(force) {
  if (!force && S && Date.now() - loadedAt < 15000) return;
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
SI.gem = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M6 4h12l4 5-10 11L2 9l4-5Z"/><path d="M2 9h20M9 4l3 5 3-5M12 20 9 9m3 11 3-11"/></svg>';
SI.arrow = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5m6-6-6 6 6 6"/></svg>';
SI.check = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m8 12.500 2.700 2.700L16 9.500"/></svg>';
SI.x = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
SI.doc = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h7l4 4v14H7V3Z"/><path d="M14 3v4h4M10 12h5M10 16h5"/></svg>';
const ic = k => '<svg class="bi" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="' + ICON[k] + '"/></svg>';
const links = () => { const s = S.settings, wa = (s.whatsapp || '').replace(/\D/g, ''); return { wa: 'https://wa.me/' + wa, tg: 'https://t.me/' + (s.telegram || '').replace(/^@/, ''), tt: 'https://www.tiktok.com/@' + (s.tiktok || '').replace(/^@/, ''), ig: 'https://www.instagram.com/' + igName(s).toLowerCase() }; };
const igName = s => (s.instagram || '').trim().replace(/^https?:\/\/(www\.)?instagram\.com\//i, '').replace(/^@/, '').replace(/[\/?].*$/, '');
const igBtn = (st, l, cls) => igName(st) ? '<a class="' + cls + '" target="_blank" rel="noopener" href="' + l.ig + '">' + ic('ig') + ' Instagram <span class="ltr">@' + e(igName(st)) + '</span></a>' : '';
function descList(d, lines) {
  const a = String(d || '').split('\n').map(x => x.trim()).filter(Boolean);
  return lines ? a.slice(0, lines).join(' • ') : (a.length > 1 ? '<ul class="feat">' + a.map(x => '<li>' + e(x) + '</li>').join('') + '</ul>' : '<p>' + e(a[0] || '') + '</p>');
}
const phImg = p => { const s = secById(p.section_id) || {}; return '<div class="ph">' + SI.gem + '<small>' + e(p.name_en || p.name_ar) + '</small></div>'; };
const secIc = x => x.image ? '<img class="simg" loading="lazy" decoding="async" alt="" src="' + e(x.image) + '">' : '<span class="simg mono" aria-hidden="true"><span>' + e(((L(x, 'name') || '').trim().charAt(0) || 'X').toUpperCase()) + '</span></span>';
const imgOr = (p, i) => (p.images && p.images[i || 0]) ? '<img loading="lazy" decoding="async" width="600" height="600" alt="' + e(L(p, 'name')) + '" src="' + e(p.images[i || 0]) + '">' : phImg(p);
function priceHtml(o) {
  const old = oldp(o); let h = '<b>' + fmt(unit(o), cur !== 'USD' && o.derived_kwd) + '</b>';
  if (old && old > unit(o)) h += '<s>' + fmt(old, cur !== 'USD' && o.derived_kwd) + '</s>' + (o.percent ? '<span class="pct">-' + Math.round(o.percent) + '%</span>' : '');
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
const grid = ps => ps.length ? '<div class="grid">' + ps.map(pcard).join('') + '</div>' : '<div class="empty"><div class="big gold">' + SI.gem.replace('<svg','<svg width="56" height="56"') + '</div>' + t('empty_sec') + '</div>';

/* ───────── الصفحات ───────── */
function header() {
  const st = S.settings, tops = S.sections.filter(x => !x.parent_id);
  const h = location.hash || '#/';
  return (st['announcement_' + lang] ? '<div class="ann">' + e(st['announcement_' + lang]) + '</div>' : '') +
    '<header class="top"><div class="top-in"><button class="menu-btn" data-act="menu" aria-label="' + xt('menu') + '" aria-haspopup="dialog" aria-expanded="false">' + SX.menu + '</button><a class="logo" href="#/"><span class="brand">' + e(st.store_name) + '</span></a><span class="sp"></span>' +
    '<div class="seg" aria-label="currency"><button data-act="cur" data-v="KWD" class="' + (cur === 'KWD' ? 'on' : '') + '">KWD</button><button data-act="cur" data-v="USD" class="' + (cur === 'USD' ? 'on' : '') + '">USD</button></div>' +
    '<div class="seg"><button data-act="lang" data-v="ar" class="' + (lang === 'ar' ? 'on' : '') + '">عربي</button><button data-act="lang" data-v="en" class="' + (lang === 'en' ? 'on' : '') + '">EN</button></div>' +
    '<button class="iconbtn thm" data-act="theme" aria-label="' + xt('theme') + '">' + (theme === 'light' ? SX.moon : SX.sun) + '</button><a class="iconbtn" href="#/search" aria-label="' + t('search') + '">' + SI.search + '</a>' +
    '<a class="iconbtn" href="#/cart" aria-label="' + t('cart') + '">' + SI.bag + (cartCount() ? '<span class="badge">' + cartCount() + '</span>' : '') + '</a></div>' +
    '<nav class="nav"><div class="nav-in"><a href="#/" class="' + (h === '#/' ? 'on' : '') + '">' + t('home') + '</a>' +
    tops.map(s => { const on = h.indexOf('#/s/' + s.slug) === 0 || (secBySlug(h.split('/')[2]) || {}).parent_id === s.id; return '<a href="#/s/' + s.slug + '" class="' + (on ? 'on' : '') + '">' + e(L(s, 'name')) + '</a>'; }).join('') +
    '<a href="#/auctions" class="' + (h.indexOf('#/auction') === 0 ? 'on' : '') + '">' + xt('auctions') + '</a><a href="#/track" class="' + (h.indexOf('#/track') === 0 ? 'on' : '') + '">' + t('track') + '</a><a href="#/contact" class="' + (h === '#/contact' ? 'on' : '') + '">' + t('contact') + '</a></div></nav></header>';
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
function secCard(s, n) {
  return '<a class="sec-card" href="#/s/' + s.slug + '">' + secIc(s) + '<b>' + e(L(s, 'name')) + '</b>' +
    (L(s, 'desc') ? '<small>' + e(L(s, 'desc')) + '</small>' : '') + '<span class="go">' + SI.arrow + '</span></a>';
}
function marquee(tops) {
  if (!tops.length) return '';
  tops = tops.concat([{ name_ar: xt('auctions'), name_en: xt('auctions') }]);
  let unit = ''; for (let k = 0; k < Math.max(2, Math.ceil(8 / tops.length)); k++) unit += tops.map(s => '<span>' + e(L(s, 'name')) + '</span>').join('');
  return '<div class="marq" aria-hidden="true"><div class="marq-track">' + unit + unit + '</div></div>';
}
function pageHome() {
  const tops = S.sections.filter(x => !x.parent_id), st = S.settings;
  shell('<section class="hero">' + heroStage(st, tops) + '<div class="hero-txt"><span class="eyebrow">' + t('eyebrow') + '</span><h1 class="brand">' + e(st.store_name) + '</h1><p>' + e(st['tagline_' + lang] || st.tagline_ar) + '</p>' +
    '<div class="hero-cta"><a class="btn" href="#sections" data-act="scroll-sec">' + t('hero_btn') + '</a><a class="tlink" href="#/track">' + t('track') + '</a></div></div>' +
    '<ul class="trust"><li>' + ic('wa') + t('t1') + '</li><li>' + SI.mail + t('t2') + '</li><li>' + SI.pin + t('t3') + '</li></ul></section>' + marquee(tops) +
    '<div class="sec-head"><h2 id="sections">' + t('sections') + '</h2></div><div class="sec-grid" id="secgrid">' + tops.map(secCard).join('') + aucCardHome(tops.length) + '</div>' + howSteps());
  xaHomeBanner();
}
function howSteps() {
  const row = (n, k) => '<li class="how-i"><span class="how-n">0' + n + '</span><div><h3>' + t('h' + n + 't') + '</h3><p>' + t('h' + n + 'd') + '</p></div></li>';
  return '<section class="how" aria-labelledby="how-h"><div class="sec-head"><h2 id="how-h">' + t('how_t') + '</h2></div><ol class="how-l">' + row(1) + row(2) + row(3) + '</ol></section>';
}
function secSig() { return JSON.stringify(S.sections.map(x => [x.id, x.slug, x.name_ar, x.name_en, x.image, x.parent_id, x.sort])); }
const ACC = { billiards: '#4fa9c4', codm: '#c4524f', certs: '#5b8bd9', 'customer-accounts': '#c9a24b' };
const ACC_POOL = ['#8d7bd1', '#4fa98b', '#c98a4f', '#c46a9a', '#7da64f'];
function secAccent(slug) {
  for (const k in ACC) if (slug.indexOf(k) === 0) return ACC[k];
  let h = 0; for (const c of slug) h = (h * 31 + c.charCodeAt(0)) >>> 0; return ACC_POOL[h % ACC_POOL.length];
}
function pageSection(slug) {
  const s = secBySlug(slug); if (!s) return nf();
  const par = s.parent_id ? secById(s.parent_id) : null, top = par || s, kids = S.sections.filter(x => x.parent_id === top.id);
  let body = '', crumb = '<div class="crumb"><a href="#/">' + t('home') + '</a> / ' + (par ? '<a href="#/s/' + par.slug + '">' + e(L(par, 'name')) + '</a> / ' : '') + e(L(s, 'name')) + '</div>';
  const chips = kids.length ? '<div class="chips">' + (par ? '<a class="chip" href="#/s/' + par.slug + '">' + t('all_sections') + '</a>' : '') + kids.map(k => '<a class="chip' + (k.id === s.id ? ' on' : '') + '" href="#/s/' + k.slug + '">' + e(L(k, 'name')) + '</a>').join('') + '</div>' : '';
  if (!par && kids.length) {
    body = '<div class="sec-grid">' + kids.map(secCard).join('') + '</div>';
  } else if (s.kind === 'custom') {
    body = requestForm(s.slug);
  } else {
    body = (s.slug === 'customer-accounts' ? sellPanel() : '') + grid(S.products.filter(p => p.section_id === s.id));
  }
  const _acc = secAccent(top.slug);
    shell(crumb + '<h1>' + e(L(s, 'name')) + '</h1>' + (L(s, 'desc') ? '<p class="muted">' + e(L(s, 'desc')) + '</p>' : '') + (par ? chips : '') + body);
  { const m = $('#main'); if (m) m.style.setProperty('--acc', _acc); }
}
function sellPanel() {
  const l = links();
  return '<div class="panel" style="margin-bottom:18px"><h3>' + t('sell_acc') + '</h3><p class="muted">' + t('sell_acc_d') + '</p><div class="contacts"><a class="btn dark sm" target="_blank" rel="noopener" href="' + l.wa + '">WhatsApp</a>' +
    '<a class="btn dark sm" target="_blank" rel="noopener" href="' + l.tg + '">Telegram</a><button class="btn sm" data-act="sell">' + t('sell_btn') + '</button></div></div>';
}
function reqExtra(kind) {
  const sec = (S.sections || []).find(s => s.slug === kind && s.kind === 'custom'); if (!sec) return '';
  let fl = []; try { fl = JSON.parse(sec.fields || '[]'); } catch (er) {}
  const cc = cur === 'USD' ? 'USD' : 'KWD';
  let h = fl.map(f => {
    const lb = e(L(f, 'label')) + (f.required ? ' *' : ''), nm = 'x_' + f.id, rq = f.required ? ' required' : '';
    if (f.type === 'textarea') return '<label class="f">' + lb + '</label><textarea class="i" name="' + nm + '" maxlength="500"' + rq + '></textarea>';
    if (f.type === 'select') return '<label class="f">' + lb + '</label><select class="i" name="' + nm + '"' + rq + '><option value="">' + xt('opt_pick') + '</option>' + (f.options || []).map(o => '<option>' + e(o) + '</option>').join('') + '</select>';
    return '<label class="f">' + lb + '</label><input class="i' + (f.type === 'number' ? ' ltr' : '') + '" name="' + nm + '"' + (f.type === 'number' ? ' inputmode="decimal"' : '') + ' maxlength="500"' + rq + '>';
  }).join('');
  if (sec.budget_on) {
    const hint = [sec.budget_min != null ? xt('bud_min') + ': ' + sec.budget_min + ' ' + xt('kwd') : '', sec.budget_max != null ? xt('bud_max') + ': ' + sec.budget_max + ' ' + xt('kwd') : ''].filter(Boolean).join(' · ');
    h += '<label class="f">' + xt('bud') + ' (' + (cc === 'USD' ? 'USD' : xt('kwd')) + ') *</label><input class="i ltr" name="budget" inputmode="decimal" required placeholder="' + e(xt('bud_ph')) + '">' + (hint ? '<p class="muted" style="margin:6px 0 0">' + e(hint) + '</p>' : '');
  }
  return h;
}
function requestForm(kind, acc) {
  return '<div class="panel" style="max-width:640px"><form data-form="request" data-kind="' + e(kind) + '"><div class="two"><div><label class="f">' + t('your_name') + '</label><input class="i" name="name" maxlength="80"></div>' +
    '<div><label class="f">' + t('your_contact') + '</label><input class="i ltr" name="contact" maxlength="80" placeholder="' + t('contactph') + '"></div></div><label class="f">' + t('your_email') + '</label><input class="i ltr" type="email" name="email" maxlength="120">' +
    reqExtra(kind) + '<label class="f">' + (acc ? t('acc_details') : t('req_ph')) + '</label><textarea class="i" name="message" maxlength="2000" required placeholder="' + t('req_ph') + '"></textarea><p class="muted">' + t('need_contact') + '</p>' +
    '<button class="btn block" type="submit">' + t('send') + '</button></form></div>';
}
function pageCart() {
  const T0 = totals();
  if (!T0.ls.length) return shell('<div class="empty"><div class="big gold">' + SI.bag.replace('<svg','<svg width="56" height="56"') + '</div><h2>' + t('empty_cart') + '</h2><a class="btn" href="#/">' + t('shop') + '</a></div>');
  shell('<h1>' + t('cart') + '</h1><div class="cart-wrap"><div class="panel">' + T0.ls.map(l => '<div class="line"><div class="th">' + (l.p.images[0] ? '<img alt="" src="' + e(l.p.images[0]) + '">' : SI.gem) + '</div><div><b>' + e(L(l.p, 'name')) + '</b><div class="muted">' + e(L(l.o, 'label')) + ' — ' + fmt(unit(l.o), cur !== 'USD' && l.o.derived_kwd) + '</div>' +
    '<div class="qty"><button data-act="dec" data-o="' + l.o.id + '">−</button><span>' + l.q + '</span><button data-act="inc" data-o="' + l.o.id + '">+</button></div></div><div style="text-align:end"><b>' + fmt(unit(l.o) * l.q, cur !== 'USD' && l.o.derived_kwd) + '</b><br><button class="btn ghost sm" data-act="del" data-o="' + l.o.id + '">' + t('remove') + '</button></div></div>').join('') + '</div>' + summary(T0, true) + '</div>');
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
    '<label class="f">' + t('notes') + '</label><textarea class="i" name="notes" maxlength="500" style="min-height:80px"></textarea><h3 style="margin:16px 0 8px">' + xt('pay_m') + '</h3><div id="paybox">' + payBox() + '</div><button class="btn block" type="submit">' + t('place') + '</button></form></div>' + summary(T0, false) + '</div>');
  loadMe(false).then(() => { const b = $('#paybox'); if (b) b.innerHTML = payBox(); }).catch(() => {});
}
function totKwd() { let k = 0; cartLines().forEach(l => { k += l.q * l.o.price_kwd; }); return Math.max(0, k - (coupon ? coupon.discount_kwd : 0)); }
function payBox(sel) {
  const need = totKwd(), bal = ME ? Number(ME.balance) : 0, ok = !!ME && bal + 1e-9 >= need;
  if (!sel) sel = ok ? 'wallet' : 'whatsapp';
  const note = sel === 'wallet' ? (ok ? xt('wal_ok') : (ME ? xt('wal_low') : xt('wal_login'))) : xt('wa_note');
  return '<div class="payopts"><label class="payopt' + (sel === 'wallet' ? ' on' : '') + '"><input type="radio" name="pay" value="wallet"' + (sel === 'wallet' ? ' checked' : '') + '><span><b>' + xt('pay_wallet') + '</b><small>' + (ME ? xt('your_bal') + ': <span class="ltr">' + kwd(bal) + '</span>' : xt('wal_login')) + '</small></span></label>' +
    '<label class="payopt' + (sel === 'whatsapp' ? ' on' : '') + '"><input type="radio" name="pay" value="whatsapp"' + (sel === 'whatsapp' ? ' checked' : '') + '><span><b>' + xt('pay_wa2') + '</b><small>' + t('pay_note') + '</small></span></label></div>' +
    '<div class="risk" id="paynote" style="margin:12px 0">' + note + (sel === 'wallet' && !ok ? ' <a class="tlink" href="#/account' + (ME ? '' : '?next=checkout') + '">' + (ME ? xt('topup_btn') : xt('login')) + '</a>' : '') + '</div>';
}
document.addEventListener('change', ev => { if (ev.target.name === 'pay') { const b = $('#paybox'); if (b) b.innerHTML = payBox(ev.target.value); } });
function pageDone() {
  let d = null; try { d = JSON.parse(sessionStorage.getItem('xs_last')); } catch (x) {}
  if (!d) { location.hash = '#/'; return; }
  const l = links();
  const tot = (d.currency === 'KWD' ? Number(d.total_kwd).toFixed(3).replace(/0$/, '') + (lang === 'ar' ? ' د.ك' : ' KWD') : '$' + d.total_usd);
  const msg = encodeURIComponent(t('wa_hi') + ' ' + d.order_no + ' — ' + tot);
  shell('<div class="panel done" style="max-width:640px;margin:0 auto"><div class="gold" style="margin-bottom:8px">' + SI.check.replace('<svg','<svg width="64" height="64"') + '</div><h2>' + (d.paid ? xt('paid_t') : t('done_t')) + '</h2><div class="muted">' + t('order_no') + '</div><div class="ono" id="ono">' + e(d.order_no) + '</div>' +
    '<button class="btn ghost sm" data-act="copy" data-v="' + e(d.order_no) + '">' + t('copy') + '</button><p><b>' + t('total') + ': ' + e(tot) + '</b></p>' + (d.paid ? '' : '<p class="muted">' + (d.email_enabled ? t('inv_mail') : t('inv_manual')) + '</p>') +
    (d.paid ? '<div class="risk paidok" style="text-align:start">' + xt('paid_ok') + '</div>' : '<div class="risk" style="text-align:start">' + t('pay_note') + '</div>') + '<div class="contacts" style="justify-content:center;margin-top:14px">' + (d.paid ? '' : '<a class="btn" target="_blank" rel="noopener" href="' + l.wa + '?text=' + msg + '">' + ic('wa') + ' ' + t('pay_wa') + '</a>') +
    '<a class="btn ghost" target="_blank" rel="noopener" href="' + e(d.invoice_url) + '">' + SI.doc + ' ' + t('invoice') + '</a><a class="btn ghost" href="#/track/' + e(d.order_no) + '?t=' + encodeURIComponent(d.token || '') + '">' + t('track') + '</a></div></div>');
}
let TRK_T = '';
async function pageTrack(no, tk) {
  TRK_T = tk || '';
  shell('<h1>' + t('track') + '</h1><div class="panel" style="max-width:640px"><form data-form="track" class="coupon"><input class="i ltr" name="no" placeholder="' + t('track_ph') + '" value="' + e(no || '') + '" required><button class="btn dark" type="submit">' + t('track_btn') + '</button></form><div id="trk"></div></div>');
  if (no) trackRun(no);
}
async function trackRun(no) {
  const box = $('#trk'); if (!box) return; box.innerHTML = '<div class="spin">…</div>';
  try {
    const d = await api('/api/track?order=' + encodeURIComponent(no) + (TRK_T ? '&t=' + encodeURIComponent(TRK_T) : ''));
    const dl = d.delivery || ((typeof MEX !== 'undefined' && MEX && MEX.orders ? (MEX.orders.find(o => o.order_no === d.order_no) || {}).delivery : null));
    const order = ['new', 'processing', 'completed'], idx = order.indexOf(d.status);
    const tot = d.currency === 'KWD' ? Number(d.total).toFixed(3).replace(/0$/, '') + (lang === 'ar' ? ' د.ك' : ' KWD') : '$' + d.total;
    box.innerHTML = '<div style="text-align:center"><div class="ono">' + e(d.order_no) + '</div><div class="muted">' + e(d.created_at) + '</div></div>' +
      (d.status === 'cancelled' ? '<div class="cancelled-box">' + t('st_cancelled') + '</div>' : '<div class="steps">' + order.map((s, i) => '<div class="step' + (i <= idx ? ' on' : '') + '"><i>' + (i + 1) + '</i>' + t('st_' + s) + '</div>').join('') + '</div>') +
      '<ul class="feat">' + d.items.map(i => '<li>' + e(L(i, 'name')) + ' — ' + e(L(i, 'label')) + ' × ' + i.qty + '</li>').join('') + '</ul><p><b>' + t('total') + ': ' + e(tot) + '</b></p>' + deliveryBox(dl);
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
  $('#res').innerHTML = r.length ? grid(r) : '<div class="empty"><div class="big gold">' + SI.search.replace('<svg','<svg width="56" height="56"') + '</div>' + t('no_results') + '</div>';
  const p = new URLSearchParams(); if (q) p.set('q', q); if (sec) p.set('s', sec); if (!isNaN(min)) p.set('min', min); if (!isNaN(max)) p.set('max', max); if (so !== '0') p.set('sort', so);
  history.replaceState(null, '', '#/search' + (p.toString() ? '?' + p : ''));
}
function nf() { shell('<div class="empty"><div class="big gold" style="font-size:72px;font-weight:700">404</div><a class="btn" href="#/">' + t('home') + '</a></div>'); }

/* ───────── النوافذ ───────── */
function modal(html, onclose) {
  closeModal(); const ov = document.createElement('div'); ov.className = 'ov'; ov.id = 'modal'; ov.innerHTML = '<div class="modal">' + html + '</div>'; document.body.appendChild(ov); document.body.classList.add('lock');
  ov.addEventListener('click', ev => { if (ev.target === ov && !ov.dataset.locked) closeModal(); }); return ov;
}
function closeModal() { const m = $('#modal'); if (m) m.remove(); if (!termsOpen) document.body.classList.remove('lock'); }
function detailModal(id) {
  const p = prodById(id); if (!p) return; const o = selOpt(p);
  const gal = p.images.length > 1 ? '<div class="gal">' + p.images.map((u, i) => '<img src="' + e(u) + '" class="' + (i ? '' : 'on') + '" data-act="gal" data-src="' + e(u) + '" alt="">').join('') + '</div>' : '';
  modal('<button class="x" data-act="close" aria-label="close">' + SI.x + '</button>' + (p.images[0] ? '<img class="bigimg" id="bigimg" alt="" src="' + e(p.images[0]) + '">' : '<div class="bigimg" style="display:flex;align-items:center;justify-content:center">' + phImg(p) + '</div>') + gal +
    '<div class="modal-h"><h2>' + e(L(p, 'name')) + '</h2></div><div class="modal-b">' + descList(L(p, 'desc')) +
    (L(p, 'notice') ? '<div class="risk" style="margin-top:12px"><b>' + t('risk') + '</b>\n' + e(L(p, 'notice')) + '</div>' : '') +
    '<div class="opts" style="margin:14px 0 8px">' + p.options.map(x => '<button class="opt' + (x.id === o.id ? ' on' : '') + '" data-act="mopt" data-p="' + p.id + '" data-o="' + x.id + '"' + (x.in_stock ? '' : ' disabled') + '>' + e(L(x, 'label')) + ' — ' + fmt(unit(x), cur === 'KWD' && x.derived_kwd) + '</button>').join('') + '</div></div>' +
    '<div class="modal-f"><button class="btn" data-act="add" data-o="' + o.id + '" data-close="1"' + (p.soldout ? ' disabled' : '') + '>' + SI.bag + ' ' + t('add') + '</button></div>');
}
function termsModal(viewOnly) {
  const lines = (S.settings['terms_' + lang] || S.settings.terms_ar).split('\n').map(x => x.trim()).filter(Boolean);
  const prev = 4; termsOpen = !viewOnly;
  const render = (full, declined) => {
    const m = $('#modal .modal'); if (!m) return;
    if (declined) { m.innerHTML = '<div class="modal-h"><h2>' + t('terms') + ' — <span class="brand">' + e(S.settings.store_name) + '</span></h2></div><div class="modal-b"><div class="cancelled-box">' + t('blocked') + '</div></div><div class="modal-f"><button class="btn" data-act="t-review">' + t('review') + '</button></div>'; return; }
    m.innerHTML = (viewOnly ? '<button class="x" data-act="close" aria-label="close">' + SI.x + '</button>' : '') + '<div class="modal-h"><h2>' + t('terms') + ' — <span class="brand">' + e(S.settings.store_name) + '</span></h2></div><div class="modal-b"><ol class="terms">' +
      lines.slice(0, full ? lines.length : prev).map(x => '<li>' + e(x) + '</li>').join('') + '</ol>' + (lines.length > prev ? '<button class="btn ghost sm" data-act="t-more" data-full="' + (full ? 0 : 1) + '">' + (full ? t('less') : t('more')) + '</button>' : '') + '</div>' +
      (viewOnly ? '<div class="modal-f"><button class="btn" data-act="close">' + t('close') + '</button></div>' : '<div class="modal-f"><button class="btn" data-act="t-yes">' + t('agree') + '</button><button class="btn ghost" data-act="t-no">' + t('disagree') + '</button></div>');
  };
  const ov = modal(''); if (!viewOnly) ov.dataset.locked = '1'; ov._render = render; render(false);
}

/* ───────── التوجيه ───────── */
async function route() {
  try { await load(); } catch (er) { app.innerHTML = '<div class="spin">' + t('err') + '<br><button class="btn" onclick="location.reload()">' + (lang === 'en' ? 'Reload' : 'إعادة التحميل') + '</button></div>'; return; }
  document.documentElement.lang = lang; document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  const raw = (location.hash || '#/').slice(1), qi = raw.indexOf('?'), path = qi < 0 ? raw : raw.slice(0, qi), params = new URLSearchParams(qi < 0 ? '' : raw.slice(qi + 1));
  const parts = path.split('/').filter(Boolean);
  xaStop();
  if (parts[0] === 's' && parts[1]) pageSection(parts[1]);
  else if (parts[0] === 'cart') { await load(true).catch(() => {}); pageCart(); }
  else if (parts[0] === 'checkout') { await load(true).catch(() => {}); pageCheckout(); }
  else if (parts[0] === 'done') pageDone();
  else if (parts[0] === 'track') pageTrack(parts[1], params.get('t') || '');
  else if (parts[0] === 'search') pageSearch(params);
  else if (parts[0] === 'contact') pageContact();
  else if (xaRoute(parts, params)) { /* المزاد والحساب */ }
  else pageHome();
  if (!termsOpen && LS.get('xs_terms', '') !== S.settings.terms_version && !$('#modal')) termsModal(false);
}
function slowScroll(el, ms) {
  if (!el) return;
  const to = Math.max(0, el.getBoundingClientRect().top + scrollY - 120), from = scrollY, d = to - from;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { scrollTo(0, to); return; }
  const root = document.documentElement; root.style.scrollBehavior = 'auto';
  const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; let t0 = null;
  const step = ts => { if (t0 === null) t0 = ts; const p = Math.min((ts - t0) / ms, 1); scrollTo(0, from + d * ease(p)); if (p < 1) requestAnimationFrame(step); else root.style.scrollBehavior = ''; };
  requestAnimationFrame(step);
}
/* تحديث تلقائي: أي قسم رئيسي جديد من لوحة المدير يظهر بدون إعادة تحميل */
async function watchStore() {
  if (document.hidden || !S) return;
  const before = secSig();
  try { await load(true); } catch (er) { return; }
  if (secSig() !== before && !$('#modal')) route();
}
setInterval(watchStore, 8000);
document.addEventListener('visibilitychange', () => { if (!document.hidden) watchStore(); });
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
  if (a === 'theme') { theme = el.dataset.v ? el.dataset.v : (theme === 'light' ? 'dark' : 'light'); LS.set('xs_theme', theme); applyTheme(); rerender(); const d = $('#drawer'); if (d) { closeMenu(); } return; }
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
    saveCart(); updateBadge(); toast(t('added')); if (el.dataset.close) closeModal(); if (coupon) revalidateCoupon();
  }
  else if (a === 'inc' || a === 'dec' || a === 'del') {
    const oid = +el.dataset.o, c = cart.find(x => x.o === oid), f = findOpt(oid); if (!c) return;
    if (a === 'inc') { if (c.q < (f ? f.o.max_qty : 1)) c.q++; else toast(lang === 'ar' ? 'وصلت للحد الأقصى المتاح' : 'Maximum available reached', true); }
    else if (a === 'dec') c.q = Math.max(1, c.q - 1); else cart = cart.filter(x => x !== c);
    saveCart(); await revalidateCoupon(); rerender();
  }
  else if (a === 'coupon') {
    const code = ($('#cp').value || '').trim(); if (!code) { coupon = null; return rerender(); }
    try { const d = await api('/api/coupon/check', { code, items: cart.map(c => ({ option_id: c.o, qty: c.q })) }); coupon = { code: d.code, discount_usd: d.discount_usd, discount_kwd: d.discount_kwd }; toast(t('discount')); }
    catch (er) { coupon = null; toast(er.message, true); } rerender();
  }
  else if (a === 'copy') { try { await navigator.clipboard.writeText(el.dataset.v); } catch (x) { const r = document.createRange(); r.selectNode($('#ono')); getSelection().removeAllRanges(); getSelection().addRange(r); document.execCommand('copy'); } toast(t('copied')); }
  else if (a === 'sell') { modal('<button class="x" data-act="close" aria-label="close">' + SI.x + '</button><div class="modal-h"><h3>' + t('sell_btn') + '</h3></div><div class="modal-b">' + requestForm('account', true) + '</div>'); }
  else if (a === 'terms-view') termsModal(true);
  else if (a === 't-more') { $('#modal')._render(el.dataset.full === '1'); }
  else if (a === 't-yes') { LS.set('xs_terms', S.settings.terms_version); termsOpen = false; closeModal(); }
  else if (a === 't-no') { $('#modal')._render(false, true); }
  else if (a === 't-review') { $('#modal')._render(false); }
  else if (a === 'skip') { const m = $('#main'); if (m) m.focus(); }
  else if (a === 'scroll-sec') { ev.preventDefault(); slowScroll($('#sections'), 1900); }
});
document.addEventListener('submit', async ev => {
  const f = ev.target.closest('form[data-form]'); if (!f) return; ev.preventDefault(); const kind = f.dataset.form, fd = Object.fromEntries(new FormData(f)), btn = f.querySelector('button[type=submit]');
  if (kind === 'track') { const no = (fd.no || '').trim().toUpperCase(); history.replaceState(null, '', '#/track/' + no); return trackRun(no); }
  btn.disabled = true;
  try {
    if (kind === 'request') {
      if (!fd.email && !fd.contact) throw new Error(t('need_contact'));
      const extra = {}; Object.keys(fd).forEach(k => { if (k.indexOf('x_') === 0) extra[k.slice(2)] = fd[k]; });
      await api('/api/custom', { kind: f.dataset.kind, message: fd.message, name: fd.name, email: fd.email, contact: fd.contact, extra, budget: fd.budget, budget_cur: cur === 'USD' ? 'USD' : 'KWD' });
      f.reset(); closeModal(); toast(t('sent'));
    } else if (kind === 'order') {
      if (fd.pay === 'wallet' && !ME) { btn.disabled = false; toast(xt('wal_login'), true); location.hash = '#/account?next=checkout'; return; }
      const d = await api('/api/order', { items: cart.map(c => ({ option_id: c.o, qty: c.q })), email: fd.email, name: fd.name, contact: fd.contact, notes: fd.notes, pay: fd.pay === 'wallet' ? 'wallet' : 'whatsapp', currency: cur, coupon: coupon ? coupon.code : '', lang, accepted_terms: true });
      LS.set('xs_cust', JSON.stringify({ name: fd.name, email: fd.email, contact: fd.contact }));
      sessionStorage.setItem('xs_last', JSON.stringify(d)); cart = []; coupon = null; saveCart(); if (d.paid) { try { await loadMe(true); } catch (x) {} } location.hash = '#/done';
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
document.addEventListener('pointermove', ev => {
  const c = ev.target.closest && ev.target.closest('.sec-card,.pcard,.hero,.how-i'); if (!c) return;
  const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (ev.clientX - r.left) + 'px'); c.style.setProperty('--my', (ev.clientY - r.top) + 'px');
}, { passive: true });
/* ═════════ المزاد + حساب العميل + المحفظة + القائمة الجانبية ═════════ */
const XT = {
  ar: { pay_m: 'طريقة الدفع', pay_wallet: 'الدفع من رصيد المحفظة', pay_wa2: 'الدفع عبر واتساب', your_bal: 'رصيدك', wal_login: 'سجّل الدخول للدفع من رصيدك', wal_low: 'رصيدك لا يكفي. اشحنه أو اختر الدفع عبر واتساب.', wal_ok: 'يُخصم المبلغ من رصيدك ويُؤكَّد الدفع فوراً.', wa_note: 'بعد إرسال الطلب تواصل معنا عبر واتساب لإتمام الدفع.', paid_ok: 'تم الدفع من رصيدك', paid_t: 'تم تأكيد الدفع', del_t: 'حذف الحساب', del_d: 'سيُحذف حسابك وبياناتك نهائياً ولا يمكن التراجع. لا يمكن الحذف إذا كان في حسابك رصيد أو طلبات.', del_btn: 'حذف حسابي', del_pw: 'أدخل كلمة المرور للتأكيد', del_go: 'تأكيد الحذف', del_ok: 'تم حذف حسابك', redeem_t: 'شحن الرصيد بكود', redeem_ph: 'XXXX-XXXX-XXXX', redeem_btn: 'إضافة للرصيد', redeem_ok: 'تمت إضافة المبلغ لرصيدك', wa_paid: 'مرحباً، دفعت قيمة الطلب', theme: 'المظهر', dark: 'داكن', light: 'فاتح', auctions: 'المزاد', auc_sub: 'نعرض عناصر مميزة بمزايدة مفتوحة. تابع السعر لحظة بلحظة وزايد بمحفظتك.', live: 'مباشر الآن', upcoming: 'قريباً', ended: 'انتهى', cancelled: 'ملغي',
    opens_at: 'يفتح المزاد', closes_at: 'يُغلق', current: 'السعر الحالي', start_price: 'سعر البداية', bids_n: 'مزايدة', min_bid: 'أقل مزايدة الآن', incr: 'قيمة الزيادة', place_bid: 'زايد الآن',
    your_bid: 'مبلغ مزايدتك', leading: 'أنت صاحب أعلى مزايدة', outbid: 'تم تجاوز مزايدتك', won: 'فزت بالمزاد', lost: 'انتهى بدون فوز', history: 'آخر المزايدات', no_bids: 'لا توجد مزايدات بعد',
    login_to_bid: 'سجّل الدخول للمزايدة', time_left: 'الوقت المتبقي', starts_in: 'يفتح بعد', winner: 'الفائز', leader: 'الأعلى حالياً', account: 'حسابي', wallet: 'المحفظة', balance: 'الرصيد',
    my_bids: 'مزايداتي', my_orders: 'طلباتي', tx: 'حركات المحفظة', login: 'تسجيل الدخول', register: 'إنشاء حساب', logout: 'تسجيل الخروج', pw: 'كلمة المرور', pw_h: '8 أحرف على الأقل', phone: 'رقم الهاتف (اختياري)',
    topup: 'شحن المحفظة', topup_d: 'تواصل معنا على واتساب لشحن رصيدك. بعد تأكيد الدفع يُضاف الرصيد إلى محفظتك ويمكنك المزايدة مباشرة.', topup_btn: 'اشحن عبر واتساب', menu: 'القائمة', all_auc: 'كل المزادات',
    no_auc: 'لا توجد مزادات حالياً. سنعلن عن موعد المزاد القادم هنا.', ok_bid: 'تم تسجيل مزايدتك', rules: 'المزايدة التزام نهائي بالشراء، ولا يحق لأي مشارك المزايدة ثم عدم الشراء. تحدد الإدارة سعر البداية وقيمة الزيادة.',
    empty_tx: 'لا توجد حركات بعد', empty_bids: 'لم تشارك في أي مزاد بعد', empty_orders: 'لا توجد طلبات مرتبطة ببريدك', hello: 'أهلاً', guest: 'زائر', sections_h: 'الأقسام', more_h: 'المزيد',
    kwd: 'د.ك', enter_amt: 'أدخل مبلغاً صحيحاً', welcome_in: 'تم تسجيل الدخول', bye: 'تم تسجيل الخروج', created: 'تم إنشاء حسابك', loading: 'جارٍ التحميل', retry: 'إعادة المحاولة', days: 'ي', hrs: 'س', mins: 'د', secs: 'ث',
    forgot: 'نسيت كلمة المرور؟', forgot_t: 'استعادة كلمة المرور', forgot_d: 'اكتب بريدك وسنرسل لك رمزاً لتعيين كلمة مرور جديدة.', send_code: 'إرسال الرمز', reset_t: 'كلمة مرور جديدة', reset_d: 'أدخل الرمز المرسل إلى', newpw: 'كلمة المرور الجديدة', reset_go: 'تغيير كلمة المرور', reset_ok: 'تم تغيير كلمة المرور', forgot_sent: 'إن كان البريد مسجلاً فقد أرسلنا الرمز', show_pw: 'إظهار كلمة المرور', verify_t: 'تحقق من بريدك', verify_d: 'أرسلنا رمزاً من 6 أرقام إلى', code: 'رمز التحقق', verify_btn: 'تأكيد', resend: 'إعادة إرسال الرمز', resent: 'تم إرسال رمز جديد', mail_fail: 'تعذر إرسال الرمز الآن. تواصل معنا ليتم تفعيل حسابك يدوياً.', back: 'رجوع', st_new: 'قيد المراجعة', st_processing: 'قيد التنفيذ', st_completed: 'مكتمل', st_cancelled: 'ملغي', open_auc: 'افتح المزاد', your_balance: 'رصيد محفظتك', need_topup: 'رصيدك أقل من أقل مزايدة. اشحن محفظتك أولاً.', ends_in: 'ينتهي بعد', soon: 'يبدأ قريباً', bud: 'ميزانيتك', bud_ph: 'المبلغ الذي تريد صرفه', bud_min: 'الحد الأدنى', bud_max: 'الحد الأعلى', opt_pick: 'اختر…',
    lc_btn: 'الدخول برمز يصلك على البريد', lc_t: 'الدخول برمز البريد', lc_d: 'أرسلنا رمزاً من 6 أرقام إلى بريدك لإكمال الدخول.', lc_go: 'تسجيل الدخول', lc_sent: 'تم إرسال الرمز إلى بريدك',
    rank_t: 'رتبتك', rank_path: 'مسار الرتب', rank_bronze: 'برونزي', rank_silver: 'فضي', rank_gold: 'ذهبي', rank_diamond: 'الماسي', rank_legend: 'أسطوري', rank_next: 'تبقّى %s للرتبة التالية', rank_max: 'وصلت لأعلى رتبة 👑', rank_sp: 'مشترياتك', rank_info: 'ترتفع رتبتك كل 50 د.ك من المشتريات',
    dl_t: 'بيانات طلبك', dl_code: 'كود التفعيل', dl_acct: 'بيانات الحساب', dl_email: 'الإيميل', dl_pw: 'كلمة المرور', dl_note: 'ملاحظة', dl_wait: 'طلبك مدفوع ✔ — نجهّز بياناتك وستظهر هنا قريباً.', dl_copy: 'نسخ', dl_copied: 'تم النسخ ✓', dl_open: 'عرض بيانات الطلب',
    cp_t: 'نسخ الرمز', cp_d: 'اضغط الزر لنسخ الرمز ثم الصقه في الموقع.', cp_btn: 'نسخ الرمز', cp_go: 'العودة للموقع', },
  en: { pay_m: 'Payment method', pay_wallet: 'Pay from wallet balance', pay_wa2: 'Pay via WhatsApp', your_bal: 'Your balance', wal_login: 'Log in to pay from your balance', wal_low: 'Your balance is not enough. Top up or choose WhatsApp.', wal_ok: 'The amount is deducted from your balance and the order is paid instantly.', wa_note: 'After placing the order, message us on WhatsApp to complete payment.', paid_ok: 'Paid from your wallet', paid_t: 'Payment confirmed', del_t: 'Delete account', del_d: 'Your account and data will be permanently deleted. This cannot be undone. Not possible if the account has a balance or orders.', del_btn: 'Delete my account', del_pw: 'Enter your password to confirm', del_go: 'Confirm deletion', del_ok: 'Your account was deleted', redeem_t: 'Top up with a code', redeem_ph: 'XXXX-XXXX-XXXX', redeem_btn: 'Add to balance', redeem_ok: 'Added to your balance', wa_paid: 'Hello, I paid for order', theme: 'Appearance', dark: 'Dark', light: 'Light', auctions: 'Auctions', auc_sub: 'Featured items with open bidding. Follow the price live and bid from your wallet.', live: 'Live now', upcoming: 'Upcoming', ended: 'Ended', cancelled: 'Cancelled',
    opens_at: 'Opens', closes_at: 'Closes', current: 'Current price', start_price: 'Starting price', bids_n: 'bids', min_bid: 'Minimum bid now', incr: 'Increment', place_bid: 'Place bid',
    your_bid: 'Your bid', leading: 'You have the highest bid', outbid: 'You have been outbid', won: 'You won this auction', lost: 'Ended without a win', history: 'Latest bids', no_bids: 'No bids yet',
    login_to_bid: 'Log in to bid', time_left: 'Time left', starts_in: 'Opens in', winner: 'Winner', leader: 'Leading', account: 'My account', wallet: 'Wallet', balance: 'Balance',
    my_bids: 'My bids', my_orders: 'My orders', tx: 'Wallet activity', login: 'Log in', register: 'Create account', logout: 'Log out', pw: 'Password', pw_h: 'At least 8 characters', phone: 'Phone (optional)',
    topup: 'Top up wallet', topup_d: 'Message us on WhatsApp to top up. Once payment is confirmed the balance is added to your wallet and you can bid straight away.', topup_btn: 'Top up via WhatsApp', menu: 'Menu', all_auc: 'All auctions',
    no_auc: 'No auctions right now. The next one will be announced here.', ok_bid: 'Your bid was placed', rules: 'A bid is a final commitment to buy. No participant may bid and then refuse to buy. The store sets the starting price and the increment.',
    empty_tx: 'No activity yet', empty_bids: 'You have not joined any auction yet', empty_orders: 'No orders linked to your email', hello: 'Hello', guest: 'Guest', sections_h: 'Sections', more_h: 'More',
    kwd: 'KWD', enter_amt: 'Enter a valid amount', welcome_in: 'Logged in', bye: 'Logged out', created: 'Account created', loading: 'Loading', retry: 'Retry', days: 'd', hrs: 'h', mins: 'm', secs: 's',
    forgot: 'Forgot password?', forgot_t: 'Reset password', forgot_d: 'Enter your email and we will send a code to set a new password.', send_code: 'Send code', reset_t: 'New password', reset_d: 'Enter the code sent to', newpw: 'New password', reset_go: 'Change password', reset_ok: 'Password changed', forgot_sent: 'If the email is registered, we sent the code', show_pw: 'Show password', verify_t: 'Verify your email', verify_d: 'We sent a 6 digit code to', code: 'Verification code', verify_btn: 'Confirm', resend: 'Resend code', resent: 'A new code was sent', mail_fail: 'We could not send the code right now. Contact us to activate your account manually.', back: 'Back', st_new: 'Under review', st_processing: 'Processing', st_completed: 'Completed', st_cancelled: 'Cancelled', open_auc: 'Open auction', your_balance: 'Your wallet', need_topup: 'Your balance is below the minimum bid. Top up first.', ends_in: 'Ends in', soon: 'Opening soon', bud: 'Your budget', bud_ph: 'The amount you want to spend', bud_min: 'Minimum', bud_max: 'Maximum', opt_pick: 'Choose…',
    lc_btn: 'Sign in with an emailed code', lc_t: 'Sign in with email code', lc_d: 'Enter your email and we will send a 6-digit code to sign in without a password.', lc_go: 'Sign in', lc_sent: 'Code sent to your email',
    rank_t: 'Your rank', rank_path: 'Rank path', rank_bronze: 'Bronze', rank_silver: 'Silver', rank_gold: 'Gold', rank_diamond: 'Diamond', rank_legend: 'Legendary', rank_next: '%s left to next rank', rank_max: 'You reached the top rank 👑', rank_sp: 'Your purchases', rank_info: 'Your rank goes up every 50 KWD of purchases',
    dl_t: 'Your order details', dl_code: 'Activation code', dl_acct: 'Account details', dl_email: 'Email', dl_pw: 'Password', dl_note: 'Note', dl_wait: 'Your order is paid ✔ — we are preparing your details, they will appear here soon.', dl_copy: 'Copy', dl_copied: 'Copied ✓', dl_open: 'View order details',
    cp_t: 'Copy code', cp_d: 'Tap the button to copy the code, then paste it on the site.', cp_btn: 'Copy code', cp_go: 'Back to the site', }
};
const xt = k => (XT[lang] && XT[lang][k] != null) ? XT[lang][k] : (XT.ar[k] || k);
const kwd = v => (+v).toLocaleString('en-US', { maximumFractionDigits: 3 }) + ' ' + xt('kwd');
let ME, MEX = null, skew = 0, xTick = null, xPoll = null;
const SX = {
  sun: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  moon: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
  menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
  user: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/></svg>',
  wallet: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18v3"/><rect x="4" y="8" width="16" height="11" rx="2.5"/><path d="M15.5 13.5h4.5"/></svg>',
  hammer: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m14 5 5 5M11.5 7.5l5 5-4 4-5-5 4-4ZM9.5 14.5 4 20M13 20h7"/></svg>',
  home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 11 12 4l8 7v9H4v-9Z"/><path d="M10 20v-6h4v6"/></svg>',
  track: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
  out: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 4H5v16h5M15 8l4 4-4 4M9 12h10"/></svg>'
};
const kwTime = ts => new Intl.DateTimeFormat(lang === 'ar' ? 'ar-KW-u-nu-latn' : 'en-GB', { timeZone: 'Asia/Kuwait', weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', hour12: true }).format(new Date(ts * 1000));
const nowS = () => Math.floor((Date.now() + skew) / 1000);
function cdText(sec) {
  sec = Math.max(0, sec); const d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60, p = n => String(n).padStart(2, '0');
  return (d ? d + xt('days') + ' ' : '') + p(h) + ':' + p(m) + ':' + p(s);
}
function xaStop() { clearInterval(xTick); clearInterval(xPoll); xTick = xPoll = null; }
function startTick() {
  clearInterval(xTick);
  xTick = setInterval(() => {
    let flip = false;
    document.querySelectorAll('[data-cd]').forEach(el => { const left = +el.dataset.ts - nowS(); el.textContent = cdText(left); if (left <= 0 && !el.dataset.done) { el.dataset.done = '1'; flip = true; } });
    if (flip) { const f = xaFlip; if (f) f(); }
  }, 1000);
}
let xaFlip = null;
async function loadMe(force) {
  if (!force && ME !== undefined) return ME;
  try { const d = await api('/api/member/me'); ME = d.member; MEX = d; } catch (er) { ME = null; MEX = null; }
  return ME;
}
const badge = st => '<span class="auc-st st-' + st + '">' + xt(st) + '</span>';
const aimg = a => a.image ? '<img src="' + e(a.image) + '" alt="" loading="lazy" decoding="async">' : '<span class="mono"><span>' + e((L(a, 'title') || 'X').trim().charAt(0).toUpperCase()) + '</span></span>';
function aucCard(a) {
  const t1 = a.state === 'upcoming' ? '<span>' + xt('opens_at') + '</span><b>' + kwTime(a.start_ts) + '</b>' :
    a.state === 'live' ? '<span>' + xt('ends_in') + '</span><b class="ltr" data-cd data-ts="' + a.end_ts + '">' + cdText(a.end_ts - nowS()) + '</b>' : '<span>' + xt(a.state) + '</span><b>' + (a.bids ? kwd(a.current) : '') + '</b>';
  return '<a class="auc-card" href="#/auction/' + a.id + '"><div class="auc-img">' + aimg(a) + badge(a.state) + '</div><div class="auc-b"><h3>' + e(L(a, 'title')) + '</h3>' +
    '<div class="auc-row"><div><small>' + (a.bids ? xt('current') : xt('start_price')) + '</small><b class="ltr">' + kwd(a.current) + '</b></div><div><small>' + xt('bids_n') + '</small><b>' + a.bids + '</b></div></div>' +
    '<div class="auc-time">' + t1 + '</div></div></a>';
}
function setAcc(c) { const m = $('#main'); if (m) m.style.setProperty('--acc', c || '#c98a4f'); }
async function pageAuctions() {
  shell('<div class="crumb"><a href="#/">' + t('home') + '</a> / ' + xt('auctions') + '</div><h1>' + xt('auctions') + '</h1><p class="muted" style="max-width:56ch">' + xt('auc_sub') + '</p>' +
    '<div id="aucs" class="auc-grid"><div class="sk" style="height:320px"></div><div class="sk" style="height:320px"></div><div class="sk" style="height:320px"></div></div><p class="auc-rules">' + xt('rules') + '</p>');
  setAcc();
  const draw = async () => {
    const d = await api('/api/auctions'); skew = d.now * 1000 - Date.now();
    const box = $('#aucs'); if (!box) return;
    box.innerHTML = d.auctions.length ? d.auctions.map(aucCard).join('') : '<div class="empty" style="grid-column:1/-1">' + xt('no_auc') + '</div>';
  };
  try { await draw(); } catch (er) { const b = $('#aucs'); if (b) b.innerHTML = '<div class="empty" style="grid-column:1/-1">' + e(er.message) + '</div>'; }
  startTick(); xaFlip = draw; clearInterval(xPoll); xPoll = setInterval(() => { if (!document.hidden) draw().catch(() => {}); }, 6000);
}
function aucStats(v) {
  const live = v.state === 'live', up = v.state === 'upcoming';
  let top = '';
  if (up) top = '<div class="auc-big"><small>' + xt('opens_at') + '</small><b>' + kwTime(v.start_ts) + '</b><div class="auc-cd"><small>' + xt('starts_in') + '</small><span class="ltr" data-cd data-ts="' + v.start_ts + '">' + cdText(v.start_ts - nowS()) + '</span></div></div>';
  else if (live) top = '<div class="auc-big"><small>' + xt('closes_at') + ' ' + kwTime(v.end_ts) + '</small><div class="auc-cd"><small>' + xt('time_left') + '</small><span class="ltr" data-cd data-ts="' + v.end_ts + '">' + cdText(v.end_ts - nowS()) + '</span></div></div>';
  else top = '<div class="auc-big"><small>' + xt(v.state) + '</small>' + (v.bids && v.state === 'ended' ? '<b>' + xt('winner') + ': ' + e(v.leader) + '</b>' : '') + '</div>';
  return top + '<div class="auc-kpis"><div><small>' + (v.bids ? xt('current') : xt('start_price')) + '</small><b class="ltr">' + kwd(v.current) + '</b></div><div><small>' + xt('bids_n') + '</small><b>' + v.bids + '</b></div><div><small>' + xt('incr') + '</small><b class="ltr">' + kwd(v.increment) + '</b></div></div>';
}
function bidBox(v) {
  if (v.state !== 'live') return '';
  if (!ME) return '<div class="auc-bid"><a class="btn block" href="#/account?next=' + encodeURIComponent('auction/' + v.id) + '">' + xt('login_to_bid') + '</a></div>';
  const step = v.increment, chips = [v.min_next, v.min_next + step * 2, v.min_next + step * 5].map(n => +n.toFixed(3));
  const status = v.mine != null ? '<div class="auc-me ' + (v.leading ? 'ok' : 'bad') + '">' + (v.leading ? xt('leading') : xt('outbid')) + ' — ' + kwd(v.mine) + '</div>' : '';
  return '<form class="auc-bid" data-xaform="bid" data-id="' + v.id + '">' + status +
    '<div class="auc-wal"><span>' + xt('your_balance') + '</span><b class="ltr">' + kwd(ME.balance) + '</b></div>' +
    '<label class="f" for="bidamt">' + xt('min_bid') + ': <b class="ltr">' + kwd(v.min_next) + '</b></label>' +
    '<div class="auc-in"><input class="i ltr" id="bidamt" name="amount" type="number" inputmode="decimal" step="any" min="' + v.min_next + '" value="' + v.min_next + '" required><button class="btn" type="submit">' + xt('place_bid') + '</button></div>' +
    '<div class="auc-chips">' + chips.map(n => '<button type="button" class="chip" data-xa="chip" data-v="' + n + '">' + kwd(n) + '</button>').join('') + '</div>' +
    (ME.balance + 1e-9 < v.min_next ? '<p class="auc-warn">' + xt('need_topup') + ' <a class="tlink" href="#/account">' + xt('topup') + '</a></p>' : '') + '</form>';
}
function histBox(v) {
  const h = v.history || [];
  return '<div class="auc-hist"><h3>' + xt('history') + '</h3>' + (h.length ? '<ol>' + h.map((r, i) => '<li class="' + (i === 0 ? 'top' : '') + '"><span>' + e(r.name) + '</span><b class="ltr">' + kwd(r.amount) + '</b></li>').join('') + '</ol>' : '<p class="muted">' + xt('no_bids') + '</p>') + '</div>';
}
async function pageAuction(id) {
  shell('<div class="crumb"><a href="#/">' + t('home') + '</a> / <a href="#/auctions">' + xt('auctions') + '</a></div><div id="adet"><div class="sk" style="height:420px"></div></div>');
  setAcc();
  await loadMe();
  let cur0 = null;
  const draw = async (soft) => {
    const v = await api('/api/auctions/' + id); skew = v.now * 1000 - Date.now(); const box = $('#adet'); if (!box) return;
    if (ME === undefined || (soft && cur0 && cur0.state === v.state)) {
      const st = $('#astats'); if (st) st.innerHTML = aucStats(v); const hh = $('#ahist'); if (hh) hh.innerHTML = histBox(v);
      const bb = $('#abid'); const inp = $('#bidamt');
      if (bb && !(inp && document.activeElement === inp) && (!cur0 || cur0.mine !== v.mine || cur0.min_next !== v.min_next || cur0.leading !== v.leading)) bb.innerHTML = bidBox(v);
      cur0 = v; return;
    }
    cur0 = v;
    box.innerHTML = '<div class="auc-det"><div class="auc-pic">' + aimg(v) + badge(v.state) + '</div><div class="auc-info"><h1>' + e(L(v, 'title')) + '</h1>' +
      (L(v, 'desc') ? '<p class="auc-desc">' + e(L(v, 'desc')) + '</p>' : '') + '<div id="astats">' + aucStats(v) + '</div><div id="abid">' + bidBox(v) + '</div><p class="auc-rules">' + xt('rules') + ' <a class="tlink" data-act="terms-view">' + t('terms') + '</a></p></div></div><div id="ahist">' + histBox(v) + '</div>';
  };
  try { await draw(false); } catch (er) { const b = $('#adet'); if (b) b.innerHTML = '<div class="empty">' + e(er.message) + '<br><a class="btn" href="#/auctions">' + xt('all_auc') + '</a></div>'; return; }
  startTick(); xaFlip = () => draw(false).catch(() => {});
  clearInterval(xPoll); xPoll = setInterval(() => { if (!document.hidden) draw(true).catch(() => {}); }, 4000);
}
const stName = s => xt('st_' + s);
async function pageAccount(params) {
  shell('<h1>' + xt('account') + '</h1><div id="acc"><div class="sk" style="height:300px"></div></div>'); setAcc('#c9a24b');
  await loadMe(true);
  const box = $('#acc'); if (!box) return;
  if (!ME && params && params.get('rc') && params.get('re')) {
    const re = params.get('re'), rc = params.get('rc'); history.replaceState(null, '', '#/account'); showReset(re);
    setTimeout(() => { const f = document.querySelector('.otp-i'); if (!f) return; const dt = new DataTransfer(); dt.setData('text', rc); f.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); const p = document.querySelector('input[name=password]'); if (p) p.focus(); }, 700);
    return;
  }
  if (!ME && params && params.get('lc') && params.get('le')) {
    const le = params.get('le'), lc = params.get('lc'); history.replaceState(null, '', '#/account'); showLoginVerify(le);
    setTimeout(() => { const f = document.querySelector('.otp-i'); if (!f) return; const dt = new DataTransfer(); dt.setData('text', lc); f.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }, 900);
    return;
  }
  if (!ME && params && params.get('vc') && params.get('ve')) {
    const ve = params.get('ve'), vc = params.get('vc'); history.replaceState(null, '', '#/account'); showVerify(ve, 'sent');
    setTimeout(() => { const f = document.querySelector('.otp-i'); if (!f) return; const dt = new DataTransfer(); dt.setData('text', vc); f.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }, 900);
    return;
  }
  if (!ME) {
    const next = params && params.get('next') ? '<input type="hidden" name="next" value="' + e(params.get('next')) + '">' : '';
    box.innerHTML = '<div class="acc-auth panel"><div class="seg2"><button data-xa="tab" data-v="login" class="on">' + xt('login') + '</button><button data-xa="tab" data-v="register">' + xt('register') + '</button></div>' +
      '<form data-xaform="login" id="f-login">' + next + '<label class="f">' + t('email') + '</label><input class="i ltr" name="email" type="email" autocomplete="email" required><label class="f">' + xt('pw') + '</label><input class="i ltr" name="password" type="password" autocomplete="current-password" required><br><br><button class="btn block" type="submit">' + xt('login') + '</button><p style="margin:14px 0 0;text-align:center"><button type="button" class="tlink" style="background:none;border-width:0 0 1px" data-xa="forgot">' + xt('forgot') + '</button></p></form>' +
      '<form data-xaform="register" id="f-register" hidden>' + next + '<label class="f">' + t('name') + '</label><input class="i" name="name" autocomplete="name" required minlength="2"><label class="f">' + t('email') + '</label><input class="i ltr" name="email" type="email" autocomplete="email" required><label class="f">' + xt('phone') + '</label><input class="i ltr" name="phone" type="tel" autocomplete="tel"><label class="f">' + xt('pw') + '</label><input class="i ltr" name="password" type="password" autocomplete="new-password" minlength="8" required><p class="muted">' + xt('pw_h') + '</p><button class="btn block" type="submit">' + xt('register') + '</button></form></div>';
    return;
  }
  const x = MEX, wa = links().wa;
  const res = r => ({ leading: ['ok', 'leading'], outbid: ['bad', 'outbid'], won: ['ok', 'won'], lost: ['mut', 'lost'], cancelled: ['mut', 'cancelled'] }[r] || ['mut', r]);
  box.innerHTML = '<div class="acc-top"><div class="acc-id"><b>' + e(ME.name) + '</b><span class="muted ltr">' + e(ME.email) + '</span></div><button class="btn ghost sm" data-xa="logout">' + SI.arrowOut + xt('logout') + '</button></div>' +
    rankCard(x.rank) +
    '<div class="acc-grid"><section class="panel wal"><small>' + xt('wallet') + ' — ' + xt('balance') + '</small><div class="wal-n ltr">' + kwd(ME.balance) + '</div><p class="muted">' + xt('topup_d') + '</p><a class="btn" target="_blank" rel="noopener" href="' + wa + '">' + xt('topup_btn') + '</a>' +
      '<form class="redeem" data-xaform="redeem"><label class="f" for="rcode">' + xt('redeem_t') + '</label><div class="coupon"><input class="i ltr code-in" id="rcode" name="code" placeholder="' + xt('redeem_ph') + '" autocomplete="off" autocapitalize="characters" maxlength="20" required><button class="btn dark" type="submit">' + xt('redeem_btn') + '</button></div></form></section>' +
    '<section class="panel"><h3>' + xt('my_bids') + '</h3>' + (x.bids.length ? '<ul class="acc-l">' + x.bids.map(b => { const r = res(b.result); return '<li><a href="#/auction/' + b.auction_id + '"><span>' + e(L(b, 'title')) + '</span><span class="ltr">' + kwd(b.mine) + '</span><em class="pill ' + r[0] + '">' + xt(r[1]) + '</em></a></li>'; }).join('') + '</ul>' : '<p class="muted">' + xt('empty_bids') + '</p>') + '</section>' +
    '<section class="panel"><h3>' + xt('tx') + '</h3>' + (x.tx.length ? '<ul class="acc-l">' + x.tx.map(r => '<li><span class="ltr muted">' + e(r.at) + '</span><span>' + e(r.note || '') + '</span><b class="ltr ' + (r.amount < 0 ? 'neg' : 'pos') + '">' + (r.amount > 0 ? '+' : '') + kwd(r.amount) + '</b></li>').join('') + '</ul>' : '<p class="muted">' + xt('empty_tx') + '</p>') + '</section>' +
    '<section class="panel"><h3>' + xt('my_orders') + '</h3>' + (x.orders.length ? '<ul class="acc-l">' + x.orders.map(o => '<li><a href="#/track/' + e(o.order_no) + '"><span class="ltr">' + e(o.order_no) + '</span><span class="ltr">' + e(o.at) + '</span><em class="pill mut">' + e(stName(o.status)) + '</em></a></li>').join('') + '</ul>' : '<p class="muted">' + xt('empty_orders') + '</p>') + x.orders.filter(o => o.delivery).map(o => '<div class="dl-ord"><b class="ltr">' + e(o.order_no) + '</b>' + deliveryBox(o.delivery) + '</div>').join('') + '</section></div>' +
    '<section class="panel danger"><h3>' + xt('del_t') + '</h3><p class="muted">' + xt('del_d') + '</p><button class="btn ghost sm red" data-xa="delopen" type="button">' + xt('del_btn') + '</button>' +
    '<form data-xaform="delete" hidden><label class="f" for="delpw">' + xt('del_pw') + '</label><input class="i ltr" id="delpw" name="password" type="password" autocomplete="current-password" required><button class="btn red block" type="submit" style="margin-top:12px">' + xt('del_go') + '</button></form></section>';
}
SI.arrowOut = SX.out;
const otpHtml = noauto => '<div class="otp" dir="ltr" id="otp"' + (noauto ? ' data-noauto="1"' : '') + '>' + [0,1,2,3,4,5].map(n => '<input class="otp-i" inputmode="numeric" pattern="[0-9]*" autocomplete="' + (n ? 'off' : 'one-time-code') + '" aria-label="' + (n + 1) + '">').join('') + '</div>';
function showLoginCode(email) {
  const box = $('#acc'); if (!box) return;
  box.innerHTML = '<div class="acc-auth panel vf"><h3>' + xt('lc_t') + '</h3><p class="muted">' + xt('lc_d') + '</p>' +
    '<form data-xaform="lcode"><label class="f">' + t('email') + '</label><input class="i ltr" name="email" type="email" autocomplete="email" required value="' + e(email || '') + '"><br><br><button class="btn block" type="submit">' + xt('send_code') + '</button></form>' +
    '<p style="margin-top:16px"><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="authback">' + xt('back') + '</button></p></div>';
  const i = box.querySelector('input'); if (i) i.focus();
}
function showLoginVerify(email) {
  const box = $('#acc'); if (!box) return;
  box.innerHTML = '<div class="acc-auth panel vf"><h3>' + xt('lc_t') + '</h3><p class="muted">' + xt('lc_sent') + ' <b class="ltr">' + e(email) + '</b></p>' +
    '<form data-xaform="lverify"><input type="hidden" name="email" value="' + e(email) + '"><input type="hidden" name="code" id="vcode">' + otpHtml(false) + '</form>' +
    '<p style="margin-top:16px;display:flex;gap:16px;flex-wrap:wrap"><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="lcode" data-email="' + e(email) + '">' + xt('resend') + '</button><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="authback">' + xt('back') + '</button></p></div>';
  const i = box.querySelector('.otp-i'); if (i) i.focus();
}
const RK = ['bronze', 'silver', 'gold', 'diamond', 'legend'];
function rankCard(r) {
  if (!r) return '';
  const lv = r.level, frac = r.next_at ? Math.max(0, Math.min(1, (r.spent - lv * r.step) / r.step)) : 1, p = Math.min(1, (lv + frac) / 4);
  const left = r.next_at ? kwd(Math.max(0, r.next_at - r.spent)) : '';
  return '<section class="panel rp" style="--p:' + (p * 100).toFixed(2) + '%"><div class="rp-head"><div><small>' + xt('rank_path') + '</small><b class="rp-cur">' + e(xt('rank_' + RK[lv])) + '</b></div><div class="rp-lv ltr">' + (lv + 1) + '/5</div></div>' +
    '<div class="rp-track"><div class="rp-line"><i class="rp-base"></i><i class="rp-fill"><u class="rp-dot"></u></i></div>' +
    '<ol class="rp-nodes">' + RK.map((k, i) => '<li class="rp-n ' + (i < lv ? 'done' : i === lv ? 'now' : 'next') + '" style="--i:' + i + '"><img src="/static/rank-' + (i + 1) + '.webp" alt="' + e(xt('rank_' + k)) + '" width="64" height="64" decoding="async"><span>' + e(xt('rank_' + k)) + '</span><em class="ltr">' + (i * 50) + '</em></li>').join('') + '</ol></div>' +
    '<div class="rk-sub"><span>' + xt('rank_sp') + ': <b class="ltr">' + kwd(r.spent) + '</b></span><span>' + (r.next_at ? xt('rank_next').replace('%s', left) : xt('rank_max')) + '</span></div>' +
    '<p class="muted" style="margin:10px 0 0">' + xt('rank_info') + '</p></section>';
}
(function () {
  const go = el => { let n = 0; try { n = +sessionStorage.getItem('xs_rp') || 0; sessionStorage.setItem('xs_rp', n + 1); } catch (x) {} el.classList.add(n ? 'lite' : 'full', 'go'); };
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { io.unobserve(en.target); go(en.target); } }), { threshold: .3 }) : null;
  const scan = () => document.querySelectorAll('.rp:not([data-ob])').forEach(el => { el.dataset.ob = 1; io ? io.observe(el) : go(el); });
  new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true }); scan();
})();
function copyBtn(val) { return '<button type="button" class="btn ghost sm" data-xa="cpy" data-v="' + e(val) + '">' + xt('dl_copy') + '</button>'; }
function deliveryBox(d) {
  if (!d) return '';
  let h = '<section class="panel dlv"><h3>' + xt('dl_t') + '</h3>';
  if (d.need_code) h += d.code ? '<div class="dl-row"><small>' + xt('dl_code') + '</small><div class="dl-v"><b class="ltr dl-code">' + e(d.code) + '</b>' + copyBtn(d.code) + '</div></div>' : '';
  (d.accounts || []).forEach(a => {
    h += '<div class="dl-acc"><small>' + xt('dl_acct') + ' — ' + e(L(a, 'product')) + '</small>' +
      '<div class="dl-row"><small>' + xt('dl_email') + '</small><div class="dl-v"><b class="ltr">' + e(a.email) + '</b>' + copyBtn(a.email) + '</div></div>' +
      '<div class="dl-row"><small>' + xt('dl_pw') + '</small><div class="dl-v"><b class="ltr">' + e(a.password) + '</b>' + copyBtn(a.password) + '</div></div>' +
      (a.note ? '<div class="dl-note"><small>' + xt('dl_note') + '</small><p>' + e(a.note).replace(/\n/g, '<br>') + '</p></div>' : '') + '</div>';
  });
  if (d.pending) h += '<p class="muted dl-wait">' + xt('dl_wait') + '</p>';
  return h + '</section>';
}
function pageCopy(params) {
  const c = (params && params.get('c') || '').replace(/\D/g, '').slice(0, 6);
  shell('<div class="panel" style="max-width:480px;margin:0 auto;text-align:center"><h1>' + xt('cp_t') + '</h1><p class="muted">' + xt('cp_d') + '</p><div class="dl-code cp-code ltr">' + e(c.split('').join(' ')) + '</div>' +
    '<button class="btn block" data-xa="cpy" data-v="' + e(c) + '">' + xt('cp_btn') + '</button><p style="margin-top:14px"><a class="tlink" href="#/account">' + xt('cp_go') + '</a></p></div>');
}
function showForgot(email) {
  const box = $('#acc'); if (!box) return;
  box.innerHTML = '<div class="acc-auth panel vf"><h3>' + xt('forgot_t') + '</h3><p class="muted">' + xt('forgot_d') + '</p>' +
    '<form data-xaform="forgot"><label class="f">' + t('email') + '</label><input class="i ltr" name="email" type="email" autocomplete="email" required value="' + e(email || '') + '"><br><br><button class="btn block" type="submit">' + xt('send_code') + '</button></form>' +
    '<p style="margin-top:16px"><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="authback">' + xt('back') + '</button></p></div>';
  const i = box.querySelector('input'); if (i) i.focus();
}
function showReset(email) {
  const box = $('#acc'); if (!box) return;
  box.innerHTML = '<div class="acc-auth panel vf"><h3>' + xt('reset_t') + '</h3><p class="muted">' + xt('reset_d') + ' <b class="ltr">' + e(email) + '</b></p>' +
    '<form data-xaform="reset"><input type="hidden" name="email" value="' + e(email) + '"><input type="hidden" name="code" id="vcode"><div class="otp" dir="ltr" id="otp" data-noauto="1">' + [0,1,2,3,4,5].map(n => '<input class="otp-i" inputmode="numeric" pattern="[0-9]*" autocomplete="' + (n ? 'off' : 'one-time-code') + '" aria-label="' + (n + 1) + '">').join('') + '</div>' +
    '<label class="f">' + xt('newpw') + '</label><input class="i ltr" name="password" type="password" autocomplete="new-password" minlength="8" required><p class="muted">' + xt('pw_h') + '</p>' +
    '<button class="btn block" type="submit">' + xt('reset_go') + '</button></form>' +
    '<p style="margin-top:16px;display:flex;gap:16px;flex-wrap:wrap"><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="forgot" data-email="' + e(email) + '">' + xt('resend') + '</button><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="authback">' + xt('back') + '</button></p></div>';
  const i = box.querySelector('.otp-i'); if (i) i.focus();
}
function showVerify(email, mail) {
  const box = $('#acc'); if (!box) return;
  box.innerHTML = '<div class="acc-auth panel vf">' + '<div class="vf-ico" aria-hidden="true"><svg viewBox="0 0 120 120" width="112" height="112" fill="none" stroke-linecap="round" stroke-linejoin="round"><circle class="vf-pulse" cx="60" cy="60" r="44"/><circle class="vf-pulse p2" cx="60" cy="60" r="44"/><rect class="vf-env" x="26" y="38" width="68" height="46" rx="10"/><path class="vf-flap" d="M28 43l32 24 32-24"/><g class="vf-badge"><circle cx="90" cy="82" r="14"/><path d="M83 82l5 5 9-10"/></g></svg>' + [1,2,3,4,5,6].map(n => '<i class="vf-sp s' + n + '"></i>').join('') + '</div>' + '<h3>' + xt('verify_t') + '</h3><p class="muted">' + xt('verify_d') + ' <b class="ltr">' + e(email) + '</b></p>' + (mail && mail !== 'sent' ? '<p class="auc-warn">' + xt('mail_fail') + ' <a class="tlink" target="_blank" rel="noopener" href="' + links().wa + '">WhatsApp</a></p>' : '') +
    '<form data-xaform="verify"><input type="hidden" name="email" value="' + e(email) + '"><label class="f" for="vcode">' + xt('code') + '</label><input type="hidden" name="code" id="vcode"><div class="otp" dir="ltr" id="otp">' + [0,1,2,3,4,5].map(n => '<input class="otp-i" inputmode="numeric" pattern="[0-9]*" autocomplete="' + (n ? 'off' : 'one-time-code') + '" aria-label="' + (n + 1) + '">').join('') + '</div><br>' +
    '<button class="btn block" type="submit">' + xt('verify_btn') + '</button></form><p style="margin-top:16px;display:flex;gap:16px;flex-wrap:wrap"><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="resend" data-email="' + e(email) + '">' + xt('resend') + '</button><button class="tlink" style="background:none;border-width:0 0 1px" data-xa="authback">' + xt('back') + '</button></p></div>';
  const i = document.querySelector('.otp-i'); if (i) i.focus();
}
/* القائمة الجانبية (الثلاث شرطات) */
async function openMenu() {
  let d = $('#drawer'); if (d) return;
  d = document.createElement('div'); d.id = 'drawer'; document.body.appendChild(d); document.body.classList.add('lock');
  await loadMe();
  const tops = S.sections.filter(x => !x.parent_id), st = S.settings, wa = links().wa, h = location.hash || '#/';
  const it = (href, ico, label, on) => '<a href="' + href + '" class="dr-i' + (on ? ' on' : '') + '">' + ico + '<span>' + label + '</span></a>';
  d.innerHTML = '<div class="dr-ov" data-xa="close"></div><aside class="dr-p" role="dialog" aria-modal="true" aria-label="' + xt('menu') + '"><div class="dr-h"><span class="brand">' + e(st.store_name) + '</span><button class="iconbtn" data-xa="close" aria-label="close">' + SI.x + '</button></div>' +
    '<a class="dr-user" href="#/account">' + SX.user + '<div><b>' + (ME ? e(ME.name) : xt('login')) + '</b><small>' + (ME ? xt('wallet') + ': <span class="ltr">' + kwd(ME.balance) + '</span>' : xt('register')) + '</small></div></a>' +
    '<nav class="dr-n">' + it('#/', SX.home, t('home'), h === '#/') + it('#/account', SX.wallet, xt('wallet') + ' / ' + xt('account'), h.indexOf('#/account') === 0) + it('#/track', SX.track, t('track'), h.indexOf('#/track') === 0) +
    '<div class="dr-sep">' + xt('theme') + '</div><div class="seg dr-seg"><button data-act="theme" data-v="dark" class="' + (theme === 'dark' ? 'on' : '') + '">' + xt('dark') + '</button><button data-act="theme" data-v="light" class="' + (theme === 'light' ? 'on' : '') + '">' + xt('light') + '</button></div>' + '<div class="dr-sep">' + xt('sections_h') + '</div>' + tops.map(s => '<a class="dr-i sub" href="#/s/' + s.slug + '"><span>' + e(L(s, 'name')) + '</span></a>').join('') +
    '<div class="dr-sep">' + xt('more_h') + '</div><a class="dr-i sub" href="#/contact"><span>' + t('contact') + '</span></a><a class="dr-i sub" data-act="terms-view"><span>' + t('terms') + '</span></a>' + (ME ? '<a class="dr-i sub" data-xa="logout"><span>' + xt('logout') + '</span></a>' : '') + '</nav>' +
    '<a class="btn dr-wa" target="_blank" rel="noopener" href="' + wa + '">WhatsApp</a></aside>';
  requestAnimationFrame(() => requestAnimationFrame(() => d.classList.add('open')));
  const b = $('.menu-btn'); if (b) b.setAttribute('aria-expanded', 'true');
}
function closeMenu() {
  const d = $('#drawer'); if (!d) return; d.classList.remove('open'); const b = $('.menu-btn'); if (b) b.setAttribute('aria-expanded', 'false');
  setTimeout(() => { d.remove(); if (!$('#modal')) document.body.classList.remove('lock'); }, 450);
}
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') closeMenu(); });
document.addEventListener('click', async ev => {
  const mb = ev.target.closest('[data-act="menu"]'); if (mb) { ev.preventDefault(); return openMenu(); }
  if (ev.target.closest('#drawer a[href], #drawer [data-act="terms-view"]')) { setTimeout(closeMenu, 0); }
  const el = ev.target.closest('[data-xa]'); if (!el) return; const a = el.dataset.xa;
  if (a === 'close') closeMenu();
  else if (a === 'chip') { const i = $('#bidamt'); if (i) i.value = el.dataset.v; }
  else if (a === 'tab') { document.querySelectorAll('.seg2 button').forEach(b => b.classList.toggle('on', b === el)); $('#f-login').hidden = el.dataset.v !== 'login'; $('#f-register').hidden = el.dataset.v !== 'register'; }
  else if (a === 'resend') { try { await api('/api/member/resend', { email: el.dataset.email, lang }); toast(xt('resent')); } catch (er) { toast(er.message, true); } }
  else if (a === 'forgot') { showForgot(el.dataset.email || ''); }
  else if (a === 'lcode') { const em = el.dataset.email || (document.querySelector('#f-login input[name=email]') || {}).value || ''; if (el.dataset.email) { try { await api('/api/member/login-code', { email: em, lang }); toast(xt('lc_sent')); } catch (er) { toast(er.message, true); } } else showLoginCode(em); }
  else if (a === 'cpy') { const val = el.dataset.v || ''; let ok = false; try { await navigator.clipboard.writeText(val); ok = true; } catch (er) { try { const ta = document.createElement('textarea'); ta.value = val; ta.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(ta); ta.select(); ok = document.execCommand('copy'); ta.remove(); } catch (e2) {} } toast(ok ? xt('dl_copied') : val); if (ok) { const o = el.textContent; el.textContent = xt('dl_copied'); setTimeout(() => { el.textContent = o; }, 1500); } }
  else if (a === 'authback') { route(); }
  else if (a === 'delopen') { const f = el.parentNode.querySelector('form[data-xaform=delete]'); if (f) { f.hidden = !f.hidden; if (!f.hidden) f.querySelector('input').focus(); } }
  else if (a === 'logout') {
    try { await api('/api/member/logout', {}); } catch (er) {} ME = null; MEX = null; closeMenu(); toast(xt('bye')); if ((location.hash || '').indexOf('#/account') === 0) route(); else rerender();
  }
});
document.addEventListener('submit', async ev => {
  const f = ev.target.closest('form[data-xaform]'); if (!f) return; ev.preventDefault(); ev.stopImmediatePropagation();
  const kind = f.dataset.xaform, fd = Object.fromEntries(new FormData(f)), btn = f.querySelector('button[type=submit]'); if (btn) btn.disabled = true;
  try {
    if (kind === 'bid') {
      const amount = parseFloat(fd.amount); if (!(amount > 0)) throw new Error(xt('enter_amt'));
      await api('/api/auction/bid', { auction_id: +f.dataset.id, amount }); toast(xt('ok_bid')); await loadMe(true); route();
    } else if (kind === 'login' || kind === 'register') {
      fd.lang = lang; const d = await api('/api/member/' + kind, fd);
      if (d.verify) { LS.set('xs_next', fd.next || ''); showVerify(d.email, d.mail); return; }
      if (d.need_code) { LS.set('xs_next', fd.next || ''); showLoginVerify(d.email); toast(xt('lc_sent')); return; }
      await loadMe(true); toast(xt('welcome_in')); if (fd.next) location.hash = '#/' + fd.next; else route();
    } else if (kind === 'lcode') {
      await api('/api/member/login-code', { email: fd.email, lang }); toast(xt('lc_sent')); showLoginVerify(fd.email); return;
    } else if (kind === 'lverify') {
      await api('/api/member/login-verify', { email: fd.email, code: fd.code }); { const ot = $('#otp'); if (ot) { ot.classList.remove('busy'); ot.style.width = ot.offsetWidth + 'px'; void ot.offsetWidth; ot.classList.add('ok'); await new Promise(r => setTimeout(r, 1000)); } } await loadMe(true); toast(xt('welcome_in')); { const nx = LS.get('xs_next'); LS.set('xs_next', ''); if (nx) { location.hash = '#/' + nx; return; } } route(); return;
    } else if (kind === 'forgot') {
      await api('/api/member/forgot', { email: fd.email, lang }); toast(xt('forgot_sent')); showReset(fd.email); return;
    } else if (kind === 'reset') {
      const code = [...document.querySelectorAll('.otp-i')].map(x => x.value).join('');
      if (code.length !== 6) { toast(xt('code'), true); if (btn) btn.disabled = false; return; }
      await api('/api/member/reset', { email: fd.email, code, password: fd.password }); await loadMe(true); toast(xt('reset_ok')); route(); return;
    } else if (kind === 'delete') {
      await api('/api/member/delete', { password: fd.password }); ME = null; MEX = null; toast(xt('del_ok')); location.hash = '#/'; route(); return;
    } else if (kind === 'redeem') {
      const d = await api('/api/member/redeem', { code: fd.code }); await loadMe(true); toast(xt('redeem_ok') + ': ' + kwd(d.added)); route(); return;
    } else if (kind === 'verify') {
      await api('/api/member/verify', fd); { const ot = $('#otp'); if (ot) { ot.classList.remove('busy'); ot.style.width = ot.offsetWidth + 'px'; void ot.offsetWidth; ot.classList.add('ok'); const vf = ot.closest('.vf'); if (vf) vf.classList.add('vf-done'); await new Promise(r => setTimeout(r, 1300)); } } await loadMe(true); toast(xt('created')); const nx = LS.get('xs_next', ''); LS.set('xs_next', ''); if (nx) location.hash = '#/' + nx; else route();
    }
  } catch (er) { toast(er.message, true); if (btn) btn.disabled = false; const ot = $('#otp'); if (ot) { ot.classList.remove('busy'); ot.classList.add('bad'); setTimeout(() => { ot.classList.remove('bad'); ot.querySelectorAll('.otp-i').forEach(x => { x.value = ''; }); const f0 = ot.querySelector('.otp-i'); if (f0) f0.focus(); }, 500); } }
}, true);
function xaRoute(parts, params) {
  if (parts[0] === 'auctions') { pageAuctions(); return true; }
  if (parts[0] === 'auction' && /^\d+$/.test(parts[1] || '')) { pageAuction(+parts[1]); return true; }
  if (parts[0] === 'account') { pageAccount(params); return true; }
  if (parts[0] === 'copy') { pageCopy(params); return true; }
  return false;
}
const aucCardHome = n => '<a class="sec-card auc-sec" href="#/auctions"><span class="simg mono" aria-hidden="true"><span>' + SX.hammer.replace('<svg', '<svg width="64" height="64"') + '</span></span><b>' + xt('auctions') + '</b><small>' + xt('auc_sub') + '</small><span class="go">' + SI.arrow + '</span></a>';
async function xaHomeBanner() {
  try {
    const d = await api('/api/auctions'); skew = d.now * 1000 - Date.now(); const a = d.auctions.find(x => x.state === 'live') || d.auctions.find(x => x.state === 'upcoming'); const sh = $('.sec-head'); if (!a || !sh || !$('#main')) return;
    const sc = $('.auc-sec .simg'); if (sc && a.image) { sc.outerHTML = '<img class="simg" alt="" loading="lazy" decoding="async" src="' + e(a.image) + '">'; }
    const w = document.createElement('a'); w.className = 'auc-banner'; w.href = '#/auction/' + a.id;
    w.innerHTML = '<div class="ab-pic">' + aimg(a) + '</div><div class="ab-t"><span class="kick">' + xt('auctions') + '</span><h3>' + e(L(a, 'title')) + '</h3><p>' + (a.state === 'live' ? badge('live') + ' <span class="ltr">' + kwd(a.current) + '</span> · <span class="ltr" data-cd data-ts="' + a.end_ts + '">' + cdText(a.end_ts - nowS()) + '</span>' : badge('upcoming') + ' ' + xt('opens_at') + ' ' + kwTime(a.start_ts)) + '</p></div><span class="go">' + SI.arrow + '</span>';
    $('#main').insertBefore(w, sh); startTick();
  } catch (er) {}
}

window.addEventListener('hashchange', () => { if (!$('#modal') || termsOpen) route(); else { closeModal(); route(); } });
route();
})();

/* رمز التحقق: ست خانات تنتقل تلقائياً وتتحقق عند الاكتمال */
(function () {
  const boxes = el => [...el.closest('.otp').querySelectorAll('.otp-i')];
  const fill = (el, str, from) => {
    const bs = boxes(el), ds = str.replace(/\D/g, '').slice(0, bs.length - from);
    if (!ds) return;
    if (ds.length >= bs.length) from = 0;
    bs.forEach((b, k) => { if (k >= from && ds[k - from]) b.value = ds[k - from]; });
    const last = bs[Math.min(from + ds.length, bs.length - 1)]; if (last) last.focus();
    done(el);
  };
  const done = el => {
    const bs = boxes(el), code = bs.map(b => b.value).join(''), o = el.closest('.otp');
    bs.forEach(b => b.classList.toggle('f', !!b.value));
    if (code.length === bs.length && /^\d+$/.test(code) && !o.classList.contains('busy') && !o.dataset.noauto) {
      const f = o.closest('form'); f.querySelector('[name=code]').value = code; o.classList.add('busy');
      bs.forEach(b => b.blur()); setTimeout(() => f.requestSubmit(), 650);
    }
  };
  document.addEventListener('paste', ev => {
    const el = ev.target; if (!el.classList || !el.classList.contains('otp-i')) return;
    ev.preventDefault(); const txt = (ev.clipboardData || window.clipboardData).getData('text') || '';
    boxes(el).forEach(b => { b.value = ''; }); fill(el, txt, 0);
  });
  document.addEventListener('input', ev => {
    const el = ev.target; if (!el.classList || !el.classList.contains('otp-i')) return;
    const bs = boxes(el), i = bs.indexOf(el), all = el.value.replace(/\D/g, '');
    const d = ev.data ? ev.data.replace(/\D/g, '') : all;
    if (d.length > 1) { el.value = ''; return fill(el, d, d.length >= bs.length ? 0 : i); }
    el.value = d.slice(-1);
    if (el.value && bs[i + 1]) bs[i + 1].focus(); done(el);
  });
  document.addEventListener('keydown', ev => {
    const el = ev.target; if (!el.classList || !el.classList.contains('otp-i')) return;
    const bs = boxes(el), i = bs.indexOf(el);
    if (ev.key === 'Backspace' && !el.value && bs[i - 1]) { bs[i - 1].value = ''; bs[i - 1].classList.remove('f'); bs[i - 1].focus(); ev.preventDefault(); }
    else if (ev.key === 'ArrowLeft' && bs[i + 1]) bs[i + 1].focus();
    else if (ev.key === 'ArrowRight' && bs[i - 1]) bs[i - 1].focus();
  });
  document.addEventListener('focusin', ev => { const el = ev.target; if (el.classList && el.classList.contains('otp-i')) el.select(); });
})();

/* اللصق النظيف: في خانة البريد يؤخذ البريد فقط، وفي الهاتف الأرقام فقط */
document.addEventListener('paste', ev => {
  const el = ev.target; if (!el || el.tagName !== 'INPUT' || (el.classList && el.classList.contains('otp-i'))) return;
  const nm = (el.name || '').toLowerCase(), isMail = el.type === 'email' || nm === 'email', isTel = el.type === 'tel' || nm === 'phone' || nm === 'contact';
  if (!isMail && !isTel) return;
  const txt = ((ev.clipboardData || window.clipboardData).getData('text') || '');
  let out = '';
  if (isMail) { const m = txt.match(/[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+/); out = m ? m[0] : txt.split(/\s+/)[0] || ''; }
  else { const m = txt.match(/\+?[\d][\d\s\-]{5,}/); out = (m ? m[0] : txt).replace(/[^\d+]/g, ''); }
  ev.preventDefault();
  const a = el.selectionStart == null ? el.value.length : el.selectionStart, b = el.selectionEnd == null ? a : el.selectionEnd;
  el.value = isMail ? out : el.value.slice(0, a) + out + el.value.slice(b);
  el.dispatchEvent(new Event('input', { bubbles: true }));
});

/* زر إظهار/إخفاء كلمة المرور (العين على اليمين) */
(function () {
  const EYE = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  const OFF = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.9 17.9A10.1 10.1 0 0 1 12 19C5.6 19 2 12 2 12a18 18 0 0 1 4.1-5M9.9 5.2A9.7 9.7 0 0 1 12 5c6.4 0 10 7 10 7a18 18 0 0 1-2.2 3.2M1 1l22 22M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>';
  const wrap = inp => {
    if (inp.dataset.eye || inp.type !== 'password') return;
    inp.dataset.eye = '1';
    const w = document.createElement('div'); w.className = 'pw-wrap';
    inp.parentNode.insertBefore(w, inp); w.appendChild(inp);
    const b = document.createElement('button'); b.type = 'button'; b.className = 'pw-eye'; b.innerHTML = EYE; b.setAttribute('aria-label', 'show password'); b.tabIndex = -1;
    b.addEventListener('click', () => { const show = inp.type === 'password'; inp.type = show ? 'text' : 'password'; b.innerHTML = show ? OFF : EYE; inp.focus(); });
    w.appendChild(b);
  };
  const scan = root => (root.querySelectorAll ? root : document).querySelectorAll('input[type=password]').forEach(wrap);
  new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) if (n.nodeType === 1) { if (n.matches && n.matches('input[type=password]')) wrap(n); else if (n.querySelector) scan(n); } }).observe(document.documentElement, { childList: true, subtree: true });
  scan(document);
})();
