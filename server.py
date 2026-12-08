#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Xsto.r8 — متجر إلكتروني كامل (خادم + قاعدة بيانات SQLite دائمة + لوحة تحكم).
لا يحتاج أي مكتبات خارجية — Python 3.9+ فقط.

التشغيل:   python3 server.py
"""
import os, sys, json, sqlite3, secrets, hashlib, hmac, time, re, base64, threading, html, mimetypes
import gzip, smtplib, ssl, shutil, csv, io, zipfile, traceback, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from urllib.parse import urlparse, parse_qs, unquote
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import formataddr

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("DATA_DIR") or os.path.join(BASE, "data")
STATIC = os.path.join(BASE, "static")
UPLOADS = os.path.join(DATA, "uploads")
BACKUPS = os.path.join(DATA, "backups")
DB_PATH = os.path.join(DATA, "xstor8.db")
for _d in (DATA, UPLOADS, BACKUPS):
    os.makedirs(_d, exist_ok=True)

PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("HOST", "0.0.0.0")
TRUST_PROXY = os.environ.get("TRUST_PROXY") == "1"
ALLOWED_HOSTS = {x.strip().lower() for x in os.environ.get("ALLOWED_HOSTS", "").split(",") if x.strip()}
FORCE_SECURE = os.environ.get("FORCE_SECURE_COOKIE") == "1"
KW = timezone(timedelta(hours=3))  # توقيت الكويت
STATUSES = ("new", "processing", "completed", "cancelled")
STATUS_AR = {"new": "جديد", "processing": "قيد التنفيذ", "completed": "مكتمل", "cancelled": "ملغي"}
STATUS_EN = {"new": "New", "processing": "Processing", "completed": "Completed", "cancelled": "Cancelled"}


# ───────────────────────── أدوات عامة ─────────────────────────
class ApiError(Exception):
    def __init__(self, status, ar, en=None):
        self.status, self.ar, self.en = status, ar, en or ar


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def now_local():
    return datetime.now(KW).strftime("%Y-%m-%dT%H:%M")


def norm_dt(s):
    if not s:
        return None
    s = str(s).strip().replace(" ", "T")[:16]
    return s if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", s) else None


def utc_to_kw(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(KW)
    except Exception:
        return datetime.now(KW)


def r2(x):
    return round(float(x) + 1e-9, 2)


def r3(x):
    return round(float(x) + 1e-9, 3)


def num(v, field="", mn=0.0, mx=1e7):
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    try:
        x = float(v)
    except Exception:
        raise ApiError(400, "قيمة رقمية غير صحيحة: %s" % field)
    if x != x or x < mn or x > mx:
        raise ApiError(400, "قيمة خارج المدى المسموح: %s" % field)
    return x


def txt(v, n=200):
    return str(v or "").strip()[:n]


def flag(v):
    return 1 if v in (1, True, "1", "true", "on") else 0


EMAIL_RE = re.compile(r"^[^@\s<>\"',;]+@[^@\s<>\"',;]+\.[^@\s<>\"',;]{2,}$")


def db():
    c = sqlite3.connect(DB_PATH, timeout=15)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA busy_timeout=15000")
    c.execute("PRAGMA synchronous=NORMAL")
    return c


_rl = {}
_rl_lock = threading.Lock()


def rate_ok(key, limit, window):
    now = time.time()
    with _rl_lock:
        arr = [t for t in _rl.get(key, []) if now - t < window]
        if len(arr) >= limit:
            _rl[key] = arr
            return False
        arr.append(now)
        _rl[key] = arr
        if len(_rl) > 5000:
            for k in list(_rl)[:2500]:
                _rl.pop(k, None)
    return True


def rate_peek(key, limit, window):
    now = time.time()
    with _rl_lock:
        return len([t for t in _rl.get(key, []) if now - t < window]) < limit


_ban = {}
ADMIN_ALLOW = {x.strip() for x in os.environ.get("ADMIN_ALLOW_IPS", "").split(",") if x.strip()}
SCAN_RE = re.compile(r"(wp-admin|wp-login|wp-content|wp-includes|xmlrpc|/\.git|/\.svn|/\.env|\.ds_store|\.htaccess|\.htpasswd|phpmyadmin|phpinfo|\.php|\.asp|\.jsp|\.cgi|cgi-bin|/etc/passwd|/proc/|boot\.ini|\.\./|%2e%2e|actuator)", re.I)


def strike(ip, n=1):
    """سجل مخالفة؛ عند تكرارها يُحظر العنوان مؤقتاً (حماية من الفحص الآلي والتخمين)."""
    try:
        import ipaddress
        a_ = ipaddress.ip_address(ip)
        if (a_.is_private or a_.is_loopback) and not TRUST_PROXY:
            return  # خلف وسيط بلا TRUST_PROXY: العنوان مشترك، لا نحظر الجميع
    except ValueError:
        return
    for _ in range(n):
        rate_hit("strike:" + ip)
    now = time.time()
    with _rl_lock:
        c = len([t for t in _rl.get("strike:" + ip, []) if now - t < 600])
        if c >= 12:
            _ban[ip] = now + 1800
            if len(_ban) > 2000:
                for k in [k for k, t in _ban.items() if t < now][:1000]:
                    _ban.pop(k, None)


def is_banned(ip):
    t = _ban.get(ip)
    if not t:
        return False
    if t < time.time():
        _ban.pop(ip, None)
        return False
    return True


def rate_hit(key):
    with _rl_lock:
        _rl.setdefault(key, []).append(time.time())


# ───────────────────────── الإعدادات الافتراضية ─────────────────────────
TERMS_AR = """يجب دفع قيمة المنتج قبل تنفيذ الطلب.
يتم تسليم المنتجات الرقمية بعد تأكيد الدفع.
لا يوجد استرجاع للأموال كسياسة عامة.
في حال وجود مشكلة مثبتة، يتم استبدال المنتج بمنتج آخر.
يجب التأكد من مواصفات المنتج قبل الشراء.
تختلف مدة الضمان حسب المنتج.
لا يتحمل المتجر مسؤولية المشاكل الناتجة عن سوء الاستخدام.
يحق للمتجر تعديل الأسعار والعروض.
يمكن التواصل مع الدعم الفني بخصوص الطلبات.
يحافظ المتجر على خصوصية بيانات العملاء.
إتمام الشراء يعني الموافقة على الشروط، دون الإخلال بحقوق المستهلك القانونية."""
TERMS_EN = """The product price must be paid before the order is processed.
Digital products are delivered after payment is confirmed.
There are no cash refunds as a general policy.
If a verified problem occurs, the product is replaced with another product.
Please verify the product specifications before purchasing.
Warranty duration varies by product.
The store is not responsible for problems caused by misuse.
The store may modify prices and offers.
You can contact technical support regarding your orders.
The store protects the privacy of customer data.
Completing a purchase means agreeing to these terms, without affecting your statutory consumer rights."""

DEFAULTS = {
    "store_name": "Xsto.r8",
    "tagline_ar": "منتجات رقمية وخدمات ألعاب بمعايير فاخرة",
    "tagline_en": "Digital products & gaming services, refined.",
    "whatsapp": "+96599816152", "telegram": "Xstor8", "tiktok": "xsto.r8", "instagram": "XSTO.R8",
    "kwd_per_usd": "0.307", "default_currency": "KWD",
    "logo_url": "/static/logo.png", "watermark": "1",
    "announcement_ar": "", "announcement_en": "",
    "auction_require_wallet": "1", "terms_ar": TERMS_AR, "terms_en": TERMS_EN, "terms_version": "1",
    "smtp_host": "", "smtp_port": "587", "smtp_security": "starttls",
    "smtp_user": "", "smtp_pass": "", "resend_api_key": "", "mail_from": "", "notify_email": "",
}
PRIVATE_KEYS = {"smtp_host", "smtp_port", "smtp_security", "smtp_user", "smtp_pass", "resend_api_key", "mail_from", "notify_email"}
MASK = "********"


def get_settings(c):
    s = dict(DEFAULTS)
    for r in c.execute("SELECT key,value FROM settings"):
        s[r["key"]] = r["value"]
    return s


def get_rate(s):
    try:
        v = float(s.get("kwd_per_usd") or 0.307)
        return v if 0.05 < v < 2 else 0.307
    except Exception:
        return 0.307


# ───────────────────────── قاعدة البيانات ─────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY, username TEXT UNIQUE, pw_hash TEXT, salt TEXT, must_change INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, admin_id INTEGER, expires INTEGER, created TEXT);
CREATE TABLE IF NOT EXISTS sections(
  id INTEGER PRIMARY KEY, slug TEXT UNIQUE, parent_id INTEGER, kind TEXT DEFAULT 'products',
  name_ar TEXT, name_en TEXT, desc_ar TEXT DEFAULT '', desc_en TEXT DEFAULT '', icon TEXT DEFAULT '',
  sort INTEGER DEFAULT 0, visible INTEGER DEFAULT 1, image TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS products(
  id INTEGER PRIMARY KEY, section_id INTEGER, name_ar TEXT, name_en TEXT DEFAULT '',
  desc_ar TEXT DEFAULT '', desc_en TEXT DEFAULT '', notice_ar TEXT DEFAULT '', notice_en TEXT DEFAULT '',
  images TEXT DEFAULT '[]', badge TEXT DEFAULT '', status TEXT DEFAULT 'available',
  visible INTEGER DEFAULT 1, sort INTEGER DEFAULT 0, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS options(
  id INTEGER PRIMARY KEY, product_id INTEGER, label_ar TEXT, label_en TEXT DEFAULT '',
  price_usd REAL, price_kwd REAL, old_price_usd REAL, old_price_kwd REAL, cost_usd REAL,
  stock INTEGER, sale_percent REAL, sale_start TEXT, sale_end TEXT, visible INTEGER DEFAULT 1, sort INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS coupons(
  id INTEGER PRIMARY KEY, code TEXT UNIQUE COLLATE NOCASE, type TEXT DEFAULT 'percent', value REAL DEFAULT 0, value_kwd REAL,
  min_total_usd REAL DEFAULT 0, max_uses INTEGER, used INTEGER DEFAULT 0, start_at TEXT, end_at TEXT,
  active INTEGER DEFAULT 1, note TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS customers(
  id INTEGER PRIMARY KEY, email TEXT UNIQUE COLLATE NOCASE, name TEXT, phone TEXT, contact TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS orders(
  id INTEGER PRIMARY KEY, order_no TEXT UNIQUE, token TEXT, customer_id INTEGER, email TEXT, name TEXT, phone TEXT,
  contact TEXT, notes TEXT, currency TEXT, subtotal_usd REAL, subtotal_kwd REAL, discount_usd REAL DEFAULT 0,
  discount_kwd REAL DEFAULT 0, total_usd REAL, total_kwd REAL, coupon_code TEXT, status TEXT DEFAULT 'new',
  admin_notes TEXT DEFAULT '', lang TEXT DEFAULT 'ar', email_status TEXT DEFAULT '', stock_restored INTEGER DEFAULT 0,
  created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS order_items(
  id INTEGER PRIMARY KEY, order_id INTEGER, option_id INTEGER, product_id INTEGER, name_ar TEXT, name_en TEXT,
  label_ar TEXT, label_en TEXT, image TEXT, qty INTEGER, unit_usd REAL, unit_kwd REAL, unit_cost_usd REAL);
CREATE TABLE IF NOT EXISTS custom_requests(
  id INTEGER PRIMARY KEY, kind TEXT, message TEXT, name TEXT, email TEXT, contact TEXT,
  status TEXT DEFAULT 'new', admin_notes TEXT DEFAULT '', created_at TEXT);
CREATE TABLE IF NOT EXISTS outbox(
  id INTEGER PRIMARY KEY, order_id INTEGER, to_email TEXT, subject TEXT, status TEXT, error TEXT, created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_orders_created ON orders(created_at);
CREATE INDEX IF NOT EXISTS ix_orders_email ON orders(email);
CREATE INDEX IF NOT EXISTS ix_items_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS ix_products_section ON products(section_id);
CREATE INDEX IF NOT EXISTS ix_options_product ON options(product_id);
"""

NOTICE_AR = "تنبيه: استخدام برامج الغش مخالف لشروط اللعبة وقد يعرّض الحساب للحظر الدائم. أي نسبة أمان مذكورة هي معلومة من المورد وليست ضماناً. الاستخدام على مسؤوليتك."
NOTICE_EN = "Notice: using cheat software violates the game's terms and may lead to a permanent account ban. Any safety rating shown is the supplier's claim, not a guarantee. Use at your own risk."

SECTIONS = [
    # slug, parent, kind, name_ar, name_en, icon, sort
    ("billiards", None, "products", "البلياردو", "Billiards", "🎱", 1),
    ("billiards-accounts", "billiards", "products", "الحسابات", "Accounts", "👤", 1),
    ("billiards-hacks", "billiards", "products", "الهاكات", "Hacks", "⚙️", 2),
    ("billiards-custom", "billiards", "custom", "الطلب الخاص", "Custom request", "✉️", 3),
    ("codm", None, "products", "Call of Duty Mobile", "Call of Duty Mobile", "🎯", 2),
    ("codm-ios", "codm", "products", "هاك iPhone / iOS", "iPhone / iOS hacks", "📱", 1),
    ("codm-android", "codm", "products", "هاك Android", "Android hacks", "🤖", 2),
    ("codm-custom", "codm", "custom", "طلب خاص", "Custom request", "✉️", 3),
    ("certs", None, "products", "شهادات الآيفون", "iPhone certificates", "📜", 3),
    ("customer-accounts", None, "products", "حسابات الزبائن", "Customer accounts", "🗂️", 4),
]

SECTION_IMAGES = {
    "billiards": "/static/pool.png",
    "billiards-accounts": "/static/pool.png",
    "billiards-hacks": "/static/pool.png",
    "billiards-custom": "/static/pool.png",
    "codm": "/static/codm.png",
    "codm-ios": "/static/codm.png",
    "codm-android": "/static/codm.png",
    "codm-custom": "/static/codm.png",
    "certs": "/static/esign.png",
}

IOS_DESC_AR = "أجهزة iPhone وiPad\nبدون جيلبريك\nيدعم iOS 17.1 وما فوق\nيحتاج اشتراك تطبيقات بلس\nيتضمن الرادار والتصويب ومزايا العرض\nدعم فني طوال مدة الاشتراك\nمجموعة للمشتركين والشروحات"
IOS_DESC_EN = "iPhone & iPad devices\nNo jailbreak\nSupports iOS 17.1 and above\nRequires an Apps Plus subscription\nIncludes radar, aiming and display features\nTechnical support during the subscription\nSubscribers group & tutorials"
LEONA_AR = "لأجهزة iPhone وiPad\nبدون جيلبريك\nيدعم iOS 17 وما فوق\nيحتاج شهادة ESIGN\nمزايا عرض وتصويب قابلة للتخصيص\nدعم فني طوال مدة الاشتراك\nمجموعة للمشتركين والشروحات"
LEONA_EN = "iPhone & iPad devices\nNo jailbreak\nSupports iOS 17 and above\nRequires an ESIGN certificate\nCustomizable display and aiming features\nTechnical support during the subscription\nSubscribers group & tutorials"
AND_DESC_AR = "لأجهزة Android\nلا يحتاج إلى Root\nيتضمن راداراً ومزايا تصويب وعرض\nدعم فني طوال مدة الاشتراك\nمجموعة للمشتركين"
AND_DESC_EN = "Android devices\nNo root required\nIncludes radar, aiming and display features\nTechnical support during the subscription\nSubscribers group"
NINJA_DESC_AR = "يتطلب جهازاً بصلاحيات Root\nيدعم إصدارات محددة من النواة (Kernel)\nيدعم COD Mobile وWarzone\nيتضمن ميزات الرادار والتصويب\nدعم فني طوال مدة الاشتراك"
NINJA_DESC_EN = "Requires a rooted device\nSupports specific kernel versions\nSupports COD Mobile and Warzone\nIncludes radar and aiming features\nTechnical support during the subscription"
POOL_NOTICE_AR = "تنبيه: استخدام الأدوات المساعدة مخالف لشروط اللعبة وقد يعرّض الحساب للحظر. لا يوجد ضمان لعدم الحظر. الاستخدام على مسؤوليتك."
POOL_NOTICE_EN = "Notice: using assist tools violates the game's terms and may get your account banned. There is no anti-ban guarantee. Use at your own risk."

# (section, name_ar, name_en, desc_ar, desc_en, notice?, options[(label_ar,label_en,usd,kwd)] )
PRODUCTS = [
    ("billiards-accounts", "حساب مليار", "1 Billion Account", "حساب بلياردو برصيد مليار.\nيتم التسليم بعد تأكيد الدفع.", "Billiards account with 1 billion balance.\nDelivered after payment is confirmed.", False, [("حساب", "Account", 12, None)]),
    ("billiards-accounts", "حساب نصف مليار", "500 Million Account", "حساب بلياردو برصيد نصف مليار.\nيتم التسليم بعد تأكيد الدفع.", "Billiards account with 500 million balance.\nDelivered after payment is confirmed.", False, [("حساب", "Account", 8, None)]),
    ("billiards-hacks", "Fluorite iOS", "Fluorite iOS", "اشتراك Fluorite لأجهزة iOS.\nاختر مدة الاشتراك المناسبة.", "Fluorite subscription for iOS devices.\nChoose your subscription duration.", True, [("يوم", "1 day", 5, None), ("أسبوع", "1 week", 12, None), ("شهر", "1 month", 30, None)]),
    ("billiards-hacks", "Snake Engine", "Snake Engine", "اشتراك Snake Engine.\nاختر مدة الاشتراك المناسبة.", "Snake Engine subscription.\nChoose your subscription duration.", True, [("3 أيام", "3 days", 5, None), ("10 أيام", "10 days", 12, None), ("شهر", "1 month", 25, None)]),
    ("billiards-hacks", "Bolt Engine", "Bolt Engine", "اشتراك Bolt Engine.\nاختر مدة الاشتراك المناسبة.", "Bolt Engine subscription.\nChoose your subscription duration.", True, [("يوم", "1 day", 4, None), ("3 أيام", "3 days", 6, None), ("أسبوع", "1 week", 10, None)]),
    ("billiards-hacks", "Aim King AQ", "Aim King AQ", "اشتراك Aim King AQ.\nاختر مدة الاشتراك المناسبة.", "Aim King AQ subscription.\nChoose your subscription duration.", True, [("3 أيام", "3 days", 8, None), ("أسبوع", "1 week", 15, None), ("شهر", "1 month", 28.5, None)]),
    ("billiards-hacks", "Aim King Normal", "Aim King Normal", "اشتراك Aim King Normal.\nاختر مدة الاشتراك المناسبة.", "Aim King Normal subscription.\nChoose your subscription duration.", True, [("3 أيام", "3 days", 8.5, None), ("أسبوع", "1 week", 14.5, None), ("شهر", "1 month", 32, None)]),
    ("billiards-hacks", "Ninja Engine", "Ninja Engine", "يدعم iOS وAndroid.\nاختر مدة الاشتراك المناسبة.", "Supports iOS and Android.\nChoose your subscription duration.", True, [("3 أيام", "3 days", 6, None), ("أسبوع", "1 week", 12, None), ("شهر", "1 month", 19, None)]),
    ("certs", "شهادات الآيفون (الأقوى)", "iPhone Certificates (Premium)", "شهادة آيفون بأعلى مستوى من الثبات.\nمدة الاشتراك: شهر.", "Premium iPhone certificate, highest stability tier.\nSubscription: 1 month.", False, [("شهر", "1 month", 11, None)]),
    ("certs", "شهادات الآيفون (العادية)", "iPhone Certificates (Standard)", "شهادة آيفون عادية.\nمدة الاشتراك: شهر.", "Standard iPhone certificate.\nSubscription: 1 month.", False, [("شهر", "1 month", 6, None)]),
    ("codm-ios", "هاك كلاود (Cloud)", "Cloud Hack", IOS_DESC_AR, IOS_DESC_EN, "cloud", [("شهر", "1 month", 50, 15), ("أسبوع", "1 week", 26, 8)]),
    ("codm-ios", "هاك ليونا (Leona)", "Leona Hack", LEONA_AR, LEONA_EN, True, [("شهر", "1 month", 115, 35), ("أسبوع", "1 week", None, None)]),
    ("codm-android", "هاك Android بدون روت", "Android Hack (No Root)", AND_DESC_AR, AND_DESC_EN, True, [("شهر", "1 month", 50, 15), ("أسبوع", "1 week", 28, 8.5)]),
    ("codm-android", "Ninja Android Root", "Ninja Android Root", NINJA_DESC_AR, NINJA_DESC_EN, True, [("شهر", "1 month", 50, 15), ("أسبوع", "1 week", 28, 8.5)]),
]


def seed(c):
    if c.execute("SELECT COUNT(*) FROM sections").fetchone()[0]:
        return
    ids = {}
    for slug, parent, kind, nar, nen, icon, srt in SECTIONS:
        cur = c.execute("INSERT INTO sections(slug,parent_id,kind,name_ar,name_en,icon,sort) VALUES(?,?,?,?,?,?,?)",
                        (slug, ids.get(parent), kind, nar, nen, icon, srt))
        ids[slug] = cur.lastrowid
    t = now_utc()
    for i, (sec, nar, nen, dar, den, notice, opts) in enumerate(PRODUCTS):
        if notice == "cloud":
            n_ar = NOTICE_AR + "\nمستوى الأمان المذكور من المورد: 70% (معلومة من المورد وليست ضماناً)."
            n_en = NOTICE_EN + "\nSupplier-stated security level: 70% (supplier's claim, not a guarantee)."
        elif notice is True:
            n_ar, n_en = (POOL_NOTICE_AR, POOL_NOTICE_EN) if sec.startswith("billiards") else (NOTICE_AR, NOTICE_EN)
        else:
            n_ar = n_en = ""
        pid = c.execute("INSERT INTO products(section_id,name_ar,name_en,desc_ar,desc_en,notice_ar,notice_en,sort,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (ids[sec], nar, nen, dar, den, n_ar, n_en, i, t, t)).lastrowid
        for j, (lar, len_, usd, kwd) in enumerate(opts):
            c.execute("INSERT INTO options(product_id,label_ar,label_en,price_usd,price_kwd,visible,sort) VALUES(?,?,?,?,?,?,?)",
                      (pid, lar, len_, usd, kwd, 0 if usd is None and kwd is None else 1, j))


def ensure_cert_images(c):
    for slug, img in (("certs", "/static/esign.png"), ("codm-ios", "/static/codm.png"), ("codm-android", "/static/codm.png"), ("billiards-accounts", "/static/pool.png"), ("billiards-hacks", "/static/pool.png")):
        for r in c.execute("SELECT p.id, p.images FROM products p JOIN sections s ON s.id=p.section_id WHERE s.slug=?", (slug,)).fetchall():
            if not json.loads(r["images"] or "[]"):
                c.execute("UPDATE products SET images=? WHERE id=?", (json.dumps([img]), r["id"]))


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 240000).hex(), salt


def init_db():
    c = db()
    c.executescript(SCHEMA)
    c.executescript(AUC_SCHEMA)
    mcols = [r[1] for r in c.execute("PRAGMA table_info(members)")]
    if "verified" not in mcols:
        for ddl in ("ALTER TABLE members ADD COLUMN verified INTEGER DEFAULT 0", "ALTER TABLE members ADD COLUMN code_hash TEXT DEFAULT ''",
                    "ALTER TABLE members ADD COLUMN code_exp INTEGER DEFAULT 0", "ALTER TABLE members ADD COLUMN code_tries INTEGER DEFAULT 0",
                    "ALTER TABLE members ADD COLUMN code_sent INTEGER DEFAULT 0"):
            c.execute(ddl)
        c.execute("UPDATE members SET verified=1")
        c.commit()
    ocols = [r[1] for r in c.execute("PRAGMA table_info(orders)")]
    for col, ddl in (("pay_method", "TEXT DEFAULT 'whatsapp'"), ("paid", "INTEGER DEFAULT 0"),
                     ("member_id", "INTEGER DEFAULT 0"), ("refunded", "INTEGER DEFAULT 0")):
        if col not in ocols:
            c.execute("ALTER TABLE orders ADD COLUMN %s %s" % (col, ddl))
    ccols = [r[1] for r in c.execute("PRAGMA table_info(custom_requests)")]
    for col, ddl in (("sale", "REAL"), ("cost", "REAL"), ("cur", "TEXT DEFAULT 'KWD'"), ("done_at", "TEXT")):
        if col not in ccols:
            c.execute("ALTER TABLE custom_requests ADD COLUMN %s %s" % (col, ddl))
    if "pw_ok_until" not in [r[1] for r in c.execute("PRAGMA table_info(members)")]:
        c.execute("ALTER TABLE members ADD COLUMN pw_ok_until INTEGER DEFAULT 0")
    scols = [r[1] for r in c.execute("PRAGMA table_info(sections)")]
    for col, ddl in (("fields", "TEXT DEFAULT '[]'"), ("budget_on", "INTEGER DEFAULT 0"), ("budget_min", "REAL"), ("budget_max", "REAL")):
        if col not in scols:
            c.execute("ALTER TABLE sections ADD COLUMN %s %s" % (col, ddl))
    for col, ddl in (("extra", "TEXT DEFAULT ''"), ("budget", "REAL"), ("budget_cur", "TEXT DEFAULT ''")):
        if col not in [r[1] for r in c.execute("PRAGMA table_info(custom_requests)")]:
            c.execute("ALTER TABLE custom_requests ADD COLUMN %s %s" % (col, ddl))
    if "delivery_text" not in ocols:
        c.execute("ALTER TABLE orders ADD COLUMN delivery_text TEXT DEFAULT ''")
    for col_ in ("delivery_note", "delivery_dur"):
        if col_ not in ocols:
            c.execute("ALTER TABLE orders ADD COLUMN %s TEXT DEFAULT ''" % col_)
    if "delivery" not in [r[1] for r in c.execute("PRAGMA table_info(products)")]:
        c.execute("ALTER TABLE products ADD COLUMN delivery TEXT DEFAULT 'none'")
    c.execute("""CREATE TABLE IF NOT EXISTS acct_stock(
        id INTEGER PRIMARY KEY, product_id INTEGER, email TEXT, password TEXT, note TEXT DEFAULT '',
        order_id INTEGER DEFAULT 0, created_at TEXT, sold_at TEXT)""")
    if "dur" not in [r[1] for r in c.execute("PRAGMA table_info(acct_stock)")]:
        c.execute("ALTER TABLE acct_stock ADD COLUMN dur TEXT DEFAULT ''")
    c.execute("CREATE INDEX IF NOT EXISTS ix_stock_prod ON acct_stock(product_id, order_id)")
    c.commit()
    if "image" not in [r[1] for r in c.execute("PRAGMA table_info(sections)")]:
        c.execute("ALTER TABLE sections ADD COLUMN image TEXT DEFAULT ''")
    seed(c)
    ensure_terms_auction(c)
    # الصور الافتراضية تُطبَّق مرة واحدة فقط، حتى لا يعيدها التشغيل بعد أن تحذفها من لوحة المدير
    if not c.execute("SELECT 1 FROM settings WHERE key='default_imgs_v1'").fetchone():
        for slug, img in SECTION_IMAGES.items():
            c.execute("UPDATE sections SET image=? WHERE slug=? AND (image IS NULL OR image='')", (img, slug))
        ensure_cert_images(c)
        c.execute("INSERT INTO settings(key,value) VALUES('default_imgs_v1','1')")
        c.commit()
    # قراءة بيانات المدير من متغيرات البيئة في Railway وتحديثها إذا تغيرت
    env_user = os.environ.get("ADMIN_USER")
    env_pass = os.environ.get("ADMIN_PASS")
    adm = c.execute("SELECT id, username FROM admins LIMIT 1").fetchone()
    if not adm:
        user = env_user or "admin"
        pw = env_pass or secrets.token_urlsafe(9)
        h, salt = hash_pw(pw)
        c.execute("INSERT INTO admins(username,pw_hash,salt,must_change) VALUES(?,?,?,?)", (user, h, salt, 0 if env_pass else 1))
        if not env_pass:
            p = os.path.join(DATA, "FIRST_ADMIN_LOGIN.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write("Xsto.r8 admin first login\nusername: %s\npassword: %s\n(You will be asked to change it. Delete this file afterwards.)\n" % (user, pw))
            try:
                os.chmod(p, 0o600)
            except Exception:
                pass
            print("=" * 60 + "\n ADMIN LOGIN (first run)\n username: %s\n password: %s\n saved in: %s\n" % (user, pw, p) + "=" * 60, flush=True)
    elif env_pass:
        user = env_user or adm["username"]
        h, salt = hash_pw(env_pass)
        c.execute("UPDATE admins SET username=?, pw_hash=?, salt=?, must_change=0 WHERE id=?", (user, h, salt, adm["id"]))

    # مزامنة إعدادات البريد الإلكتروني من متغيرات البيئة إن وُجدت
    for env_k, set_k in (
        ("SMTP_HOST", "smtp_host"),
        ("SMTP_PORT", "smtp_port"),
        ("SMTP_SECURITY", "smtp_security"),
        ("SMTP_USER", "smtp_user"),
        ("SMTP_PASS", "smtp_pass"),
        ("RESEND_API_KEY", "resend_api_key"),
        ("MAIL_FROM", "mail_from"),
        ("NOTIFY_EMAIL", "notify_email"),
    ):
        val = os.environ.get(env_k)
        if val is not None and val.strip() != "":
            c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (set_k, val.strip()))

    c.commit()
    c.execute("DELETE FROM sessions WHERE expires<?", (int(time.time()),))
    c.commit()
    c.close()


# ───────────────────────── الأسعار والسلة ─────────────────────────
def price_info(o, rate, nowl):
    pu, pk = o["price_usd"], o["price_kwd"]
    if pu is None and pk is None:
        return None
    base_u = pu if pu is not None else r2(pk / rate)
    derived = pk is None
    base_k = pk if pk is not None else r3(pu * rate)
    sp = o["sale_percent"]
    ss, se = o["sale_start"], o["sale_end"]
    if sp and sp > 0 and (not ss or ss <= nowl) and (not se or nowl <= se):
        f = 1 - sp / 100.0
        return dict(price_usd=r2(base_u * f), price_kwd=r3(base_k * f), old_usd=r2(base_u), old_kwd=r3(base_k),
                    derived_kwd=derived, on_sale=True, sale_end=se, percent=sp)
    ou, ok = o["old_price_usd"], o["old_price_kwd"]
    if ou and not ok:
        ok = r3(ou * rate)
    if ok and not ou:
        ou = r2(ok / rate)
    return dict(price_usd=r2(base_u), price_kwd=r3(base_k), old_usd=ou, old_kwd=ok, derived_kwd=derived,
                on_sale=False, sale_end=None, percent=None)


def store_payload(c):
    s = get_settings(c)
    rate, nowl = get_rate(s), now_local()
    secs = [dict(r) for r in c.execute("SELECT * FROM sections WHERE visible=1 ORDER BY sort,id")]
    top_ids = {x["id"] for x in secs if not x["parent_id"]}
    secs = [x for x in secs if not x["parent_id"] or x["parent_id"] in top_ids]
    for x in secs:
        x["image"] = x.get("image") or ""
    sec_ids = {x["id"] for x in secs}
    opts = {}
    for o in c.execute("SELECT * FROM options WHERE visible=1 ORDER BY sort,id"):
        pi = price_info(o, rate, nowl)
        if not pi:
            continue
        stock = o["stock"]
        d = dict(id=o["id"], label_ar=o["label_ar"], label_en=o["label_en"], in_stock=(stock is None or stock > 0),
                 max_qty=(10 if stock is None else max(0, min(stock, 10))))
        d.update(pi)
        opts.setdefault(o["product_id"], []).append(d)
    prods = []
    for p in c.execute("SELECT * FROM products WHERE visible=1 ORDER BY sort,id"):
        if p["section_id"] not in sec_ids:
            continue
        ol = opts.get(p["id"], [])
        if not ol:
            continue
        d = {k: p[k] for k in ("id", "section_id", "name_ar", "name_en", "desc_ar", "desc_en", "notice_ar", "notice_en", "badge", "status")}
        d["images"] = json.loads(p["images"] or "[]")
        d["options"] = ol
        d["soldout"] = p["status"] == "sold" or not any(x["in_stock"] for x in ol)
        prods.append(d)
    pub = {k: v for k, v in s.items() if k not in PRIVATE_KEYS}
    return {"settings": pub, "rate": rate, "sections": secs, "products": prods, "server_time": nowl}


def price_cart(c, items, rate, nowl):
    if not isinstance(items, list) or not items or len(items) > 40:
        raise ApiError(400, "السلة فارغة", "Your cart is empty")
    merged = {}
    for it in items:
        try:
            oid, q = int(it.get("option_id")), int(it.get("qty", 1))
        except Exception:
            raise ApiError(400, "عنصر غير صالح", "Invalid item")
        if q < 1 or q > 20:
            raise ApiError(400, "الكمية غير صالحة", "Invalid quantity")
        merged[oid] = merged.get(oid, 0) + q
    lines = []
    for oid, q in merged.items():
        r = c.execute("""SELECT o.*, p.name_ar pn_ar, p.name_en pn_en, p.images pimages, p.visible pvis, p.status pstatus,
                         p.id pid, s.visible svis FROM options o JOIN products p ON p.id=o.product_id
                         JOIN sections s ON s.id=p.section_id WHERE o.id=?""", (oid,)).fetchone()
        if not r or not r["pvis"] or not r["svis"] or not r["visible"]:
            raise ApiError(409, "أحد المنتجات لم يعد متوفراً", "A product in your cart is no longer available")
        nm = r["pn_ar"]
        if r["pstatus"] == "sold":
            raise ApiError(409, "المنتج مباع: " + nm, "Sold: " + (r["pn_en"] or nm))
        pi = price_info(r, rate, nowl)
        if not pi:
            raise ApiError(409, "المنتج غير متاح: " + nm, "Unavailable: " + (r["pn_en"] or nm))
        if r["stock"] is not None and r["stock"] < q:
            raise ApiError(409, "الكمية المطلوبة غير متوفرة: " + nm, "Requested quantity not available: " + (r["pn_en"] or nm))
        imgs = json.loads(r["pimages"] or "[]")
        lines.append(dict(option_id=oid, product_id=r["pid"], name_ar=r["pn_ar"], name_en=r["pn_en"] or r["pn_ar"],
                          label_ar=r["label_ar"], label_en=r["label_en"] or r["label_ar"], image=(imgs[0] if imgs else ""),
                          qty=q, unit_usd=pi["price_usd"], unit_kwd=pi["price_kwd"], cost=r["cost_usd"], stock=r["stock"]))
    sub_u = r2(sum(l["qty"] * l["unit_usd"] for l in lines))
    sub_k = r3(sum(l["qty"] * l["unit_kwd"] for l in lines))
    return lines, sub_u, sub_k


def apply_coupon(c, code, sub_u, sub_k, rate, nowl):
    code = txt(code, 40)
    if not code:
        return 0.0, 0.0, None
    cp = c.execute("SELECT * FROM coupons WHERE code=?", (code,)).fetchone()
    bad = ApiError(400, "كوبون الخصم غير صالح", "Invalid coupon code")
    if not cp or not cp["active"]:
        raise bad
    if cp["start_at"] and cp["start_at"] > nowl:
        raise ApiError(400, "الكوبون لم يبدأ بعد", "This coupon is not active yet")
    if cp["end_at"] and cp["end_at"] < nowl:
        raise ApiError(400, "انتهت صلاحية الكوبون", "This coupon has expired")
    if cp["max_uses"] is not None and cp["used"] >= cp["max_uses"]:
        raise ApiError(400, "تم استنفاد استخدامات الكوبون", "This coupon has reached its usage limit")
    if cp["min_total_usd"] and sub_u < cp["min_total_usd"]:
        raise ApiError(400, "الحد الأدنى للطلب لهذا الكوبون %s$" % cp["min_total_usd"], "Minimum order for this coupon is $%s" % cp["min_total_usd"])
    if cp["type"] == "percent":
        du, dk = r2(sub_u * cp["value"] / 100), r3(sub_k * cp["value"] / 100)
    else:
        du = r2(min(cp["value"], sub_u))
        dk = r3(min(cp["value_kwd"] if cp["value_kwd"] is not None else cp["value"] * rate, sub_k))
    return du, dk, cp


# ───────────────────────── الفاتورة والبريد ─────────────────────────
def ov(o, kind, cur):
    """مبلغ الطلب بعملته: kind = subtotal | discount | total"""
    if cur == "KWD":
        return o[kind + "_kwd"]
    return o[kind + "_usd"]


def money(v, cur):
    v = float(v or 0)
    if cur == "KWD":
        s = "%.3f" % v
        if s.endswith("0"):
            s = s[:-1]
        return s + " د.ك"
    return "$%s" % (("%.2f" % v).rstrip("0").rstrip(".") if abs(v - round(v)) < 1e-9 else "%.2f" % v)


def invoice_html(o, items, s, lang="ar", standalone=True):
    ar = lang != "en"
    E = html.escape
    cur = o["currency"]
    L = (lambda a, e: a if ar else e)
    al, ar_ = ("right", "left") if ar else ("left", "right")   # بداية / نهاية السطر
    FONT = "'Segoe UI',Tahoma,'SF Arabic',Arial,sans-serif"
    GOLD, INK, IVORY, LINE, MUTE = "#c9a24b", "#0e0e12", "#faf7f0", "#e7dfcb", "#7a7468"
    rows = ""
    for it in items:
        unit = it["unit_kwd"] if cur == "KWD" else it["unit_usd"]
        nm = (it["name_ar"] if ar else it["name_en"]) or it["name_ar"]
        lb = (it["label_ar"] if ar else it["label_en"]) or it["label_ar"]
        rows += ("<tr><td style='padding:16px 0;border-bottom:1px solid %s;text-align:%s'><div style='font-size:15px;font-weight:700;color:%s'>%s</div>"
                 "<div style='font-size:12px;color:%s;margin-top:2px'>%s</div></td>"
                 "<td style='padding:16px 8px;border-bottom:1px solid %s;text-align:center;font-size:14px;color:%s'>%d</td>"
                 "<td style='padding:16px 0;border-bottom:1px solid %s;text-align:%s;font-size:14px;font-weight:700;color:%s;white-space:nowrap'>%s</td></tr>") % (
            LINE, al, INK, E(nm), MUTE, E(lb), LINE, MUTE, it["qty"], LINE, ar_, INK, money(unit * it["qty"], cur))
    sub = ov(o, "subtotal", cur)
    dis = ov(o, "discount", cur)
    tot = ov(o, "total", cur)
    d = utc_to_kw(o["created_at"]).strftime("%Y-%m-%d  %H:%M")
    wa = re.sub(r"\D", "", s.get("whatsapp", ""))
    store = E(s.get("store_name", "Xsto.r8"))
    disc_row = ""
    if dis:
        disc_row = ("<tr><td colspan='2' style='padding:6px 0;text-align:%s;font-size:14px;color:#4f7d5c'>%s %s</td>"
                    "<td style='padding:6px 0;text-align:%s;font-size:14px;color:#4f7d5c;white-space:nowrap'>-%s</td></tr>") % (
            al, L("الخصم", "Discount"), ("(%s)" % E(o["coupon_code"]) if o["coupon_code"] else ""), ar_, money(dis, cur))
    meta = lambda k, v: ("<td style='padding:0 0 4px;text-align:%s;vertical-align:top'><div style='font-size:11px;letter-spacing:1px;color:%s'>%s</div>"
                         "<div style='font-size:15px;font-weight:700;color:%s;margin-top:2px'>%s</div></td>") % (al, MUTE, k, INK, v)
    body = f"""<div dir="{'rtl' if ar else 'ltr'}" style="background:{IVORY};max-width:640px;margin:0 auto;font-family:{FONT};color:{INK};border:1px solid {LINE};border-radius:16px;overflow:hidden">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{INK}" bgcolor="{INK}"><tr><td style="padding:32px 32px 28px;text-align:{al}">
<div style="font-size:12px;letter-spacing:3px;color:{GOLD};direction:ltr;text-align:{al}">{L('INVOICE · فاتورة', 'INVOICE')}</div>
<div style="font-size:32px;font-weight:700;color:#f3ead2;direction:ltr;text-align:{al};margin-top:6px;letter-spacing:.5px">{store}</div>
<div style="height:2px;width:56px;background:{GOLD};margin-top:16px"></div>
</td></tr></table>
<div style="padding:28px 32px 8px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{meta(L('رقم الطلب','ORDER NO'), '<span dir="ltr">'+E(o["order_no"])+'</span>')}{meta(L('التاريخ','DATE'), '<span dir="ltr">'+d+'</span>')}</tr>
<tr><td colspan="2" style="height:12px"></td></tr>
<tr>{meta(L('العميل','CUSTOMER'), E(o["name"] or o["email"]))}{meta(L('العملة','CURRENCY'), cur)}</tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:24px;border-collapse:collapse">
<thead><tr><th style="padding:0 0 10px;border-bottom:2px solid {INK};text-align:{al};font-size:11px;letter-spacing:1px;color:{MUTE};font-weight:600">{L('المنتج','PRODUCT')}</th>
<th style="padding:0 8px 10px;border-bottom:2px solid {INK};text-align:center;font-size:11px;letter-spacing:1px;color:{MUTE};font-weight:600">{L('الكمية','QTY')}</th>
<th style="padding:0 0 10px;border-bottom:2px solid {INK};text-align:{ar_};font-size:11px;letter-spacing:1px;color:{MUTE};font-weight:600">{L('الإجمالي','TOTAL')}</th></tr></thead>
<tbody>{rows}</tbody>
<tfoot><tr><td colspan="2" style="padding:16px 0 6px;text-align:{al};font-size:14px;color:{MUTE}">{L('المجموع الفرعي','Subtotal')}</td><td style="padding:16px 0 6px;text-align:{ar_};font-size:14px;white-space:nowrap">{money(sub, cur)}</td></tr>{disc_row}</tfoot></table>
</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:12px"><tr><td style="padding:0 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{INK};border-radius:12px" bgcolor="{INK}"><tr>
<td style="padding:18px 20px;text-align:{al};font-size:13px;letter-spacing:1px;color:#cfc6ae">{L('الإجمالي المستحق','TOTAL DUE')}</td>
<td style="padding:18px 20px;text-align:{ar_};font-size:24px;font-weight:700;color:{GOLD};white-space:nowrap">{money(tot, cur)}</td></tr></table></td></tr></table>
<div style="padding:24px 32px 32px">
<p style="margin:0 0 14px;font-size:13px;line-height:1.9;color:{MUTE}">{L('يجب دفع قيمة الطلب قبل التنفيذ، ويتم تسليم المنتجات الرقمية بعد تأكيد الدفع. للدفع والمتابعة تواصل معنا.','Payment is required before the order is processed; digital products are delivered after payment is confirmed. Contact us to pay and follow up.')}</p>
<a href="https://wa.me/{wa}" style="display:inline-block;background:{GOLD};color:{INK};text-decoration:none;font-weight:700;font-size:14px;padding:12px 22px;border-radius:12px">{L('تواصل عبر واتساب','Chat on WhatsApp')} · <span dir="ltr">{E(s.get('whatsapp',''))}</span></a>
</div>
<div style="border-top:1px solid {LINE};padding:16px 32px;text-align:center;font-size:12px;color:{MUTE};direction:ltr">{store}</div>
</div>"""
    if not standalone:
        return body
    return """<!doctype html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="robots" content="noindex"><title>%s — %s</title>
<style>@media print{.noprint{display:none!important}body{padding:0!important;background:#fff!important}}</style></head><body style="margin:0;padding:24px 12px;background:#e9e4d6">%s
<p class="noprint" style="text-align:center;margin-top:20px"><button onclick="window.print()" style="padding:12px 26px;background:#0e0e12;color:#c9a24b;border:0;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer">%s</button></p></body></html>""" % (
        lang, "rtl" if ar else "ltr", E(o["order_no"]), E(s.get("store_name", "")), body, L("طباعة / حفظ PDF", "Print / Save PDF"))


def mail_configured(s):
    smtp_pass = (s.get("smtp_pass") or "").strip()
    return bool(
        (os.environ.get("RESEND_API_KEY") or "").strip()
        or (s.get("resend_api_key") or "").strip()
        or smtp_pass.startswith("re_")
        or (s.get("smtp_host") or "").strip()
    )


def notify_admin_mail(s, subject, text_body):
    to = (s.get("notify_email") or "").strip()
    if not to or not mail_configured(s):
        return
    html_body = "<pre dir='rtl' style='font-family:Tahoma,Arial,sans-serif;font-size:14px;line-height:1.8'>%s</pre>" % html.escape(text_body)
    st, err = send_mail(s, to, subject, html_body, text_body)
    if st == "failed":
        print("[admin-notify]", subject, err)


def send_mail_resend(api_key, frm, to, subject, html_body, text_body):
    payload = json.dumps({
        "from": frm,
        "to": [to] if isinstance(to, str) else list(to),
        "subject": subject,
        "html": html_body,
        "text": text_body,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": "Bearer " + api_key.strip(),
            "Content-Type": "application/json",
            "User-Agent": "Xstor8-Mailer/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            if 200 <= resp.status < 300:
                return "sent", None
            return "failed", "HTTP %s" % resp.status
    except urllib.error.HTTPError as e:
        try:
            detail = e.read().decode("utf-8", errors="replace")[:240]
        except Exception:
            detail = str(e)
        return "failed", ("Resend %s: %s" % (e.code, detail))[:300]
    except Exception as e:
        return "failed", str(e)[:300]


def send_mail(s, to, subject, html_body, text_body):
    smtp_pass = (s.get("smtp_pass") or "").strip()
    resend_key = (
        os.environ.get("RESEND_API_KEY")
        or s.get("resend_api_key")
        or (smtp_pass if smtp_pass.startswith("re_") else "")
    ).strip()
    host = (s.get("smtp_host") or "").strip()
    if not host and not resend_key:
        return "not_configured", None
    frm_raw = (s.get("mail_from") or s.get("smtp_user") or (host and ("no-reply@" + host)) or "store@xstor8.store").strip()
    frm = formataddr((s.get("store_name", "Xsto.r8"), frm_raw)) if "<" not in frm_raw else frm_raw
    if resend_key:
        return send_mail_resend(resend_key, frm, to, subject, html_body, text_body)
    try:
        msg = EmailMessage()
        msg["From"] = frm
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(text_body)
        msg.add_alternative(html_body, subtype="html")
        port = int(s.get("smtp_port") or 587)
        sec = s.get("smtp_security") or "starttls"
        ctx = ssl.create_default_context()
        if sec == "ssl":
            srv = smtplib.SMTP_SSL(host, port, timeout=8, context=ctx)
        else:
            srv = smtplib.SMTP(host, port, timeout=8)
            if sec == "starttls":
                srv.starttls(context=ctx)
        with srv:
            if s.get("smtp_user"):
                srv.login(s["smtp_user"], smtp_pass)
            srv.send_message(msg)
        return "sent", None
    except Exception as e:
        return "failed", str(e)[:300]


def deliver_invoice(order_id, notify_admin=False):
    c = db()
    try:
        o = c.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not o:
            return
        items = [dict(r) for r in c.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,))]
        s = get_settings(c)
        lang = o["lang"] if o["lang"] in ("ar", "en") else "ar"
        subj = ("فاتورة طلبك %s — %s" if lang == "ar" else "Your invoice %s — %s") % (o["order_no"], s["store_name"])
        st, err = send_mail(s, o["email"], subj, invoice_html(o, items, s, lang, False),
                            "Order %s — total %s" % (o["order_no"], money(ov(o, "total", o["currency"]), o["currency"])))
        c.execute("UPDATE orders SET email_status=? WHERE id=?", (st, order_id))
        c.execute("INSERT INTO outbox(order_id,to_email,subject,status,error,created_at) VALUES(?,?,?,?,?,?)",
                  (order_id, o["email"], subj, st, err, now_utc()))
        if notify_admin:
            tot = money(ov(o, "total", o["currency"]), o["currency"])
            paid_note = ("\nتم الدفع من رصيد المحفظة ✔" if o["paid"] else "\nطريقة الدفع: واتساب (بانتظار التحويل)")
            body = "طلب جديد %s\nالعميل: %s <%s>\nالتواصل: %s\nالإجمالي: %s%s" % (o["order_no"], o["name"], o["email"], o["contact"], tot, paid_note)
            notify_admin_mail(s, ("طلب مدفوع بالرصيد %s — %s" if o["paid"] else "طلب جديد %s — %s") % (o["order_no"], s.get("store_name", "Xsto.r8")), body)
        c.commit()
    except Exception:
        traceback.print_exc()
    finally:
        c.close()


# ───────────────────────── النسخ الاحتياطي ─────────────────────────
def create_backup(prefix="manual"):
    ts = datetime.now(KW).strftime("%Y%m%d-%H%M%S")
    snap = os.path.join(BACKUPS, ".snap-%s.db" % ts)
    src = db()
    dst = sqlite3.connect(snap)
    src.backup(dst)
    dst.close()
    src.close()
    name = "%s-%s.zip" % (prefix, ts)
    with zipfile.ZipFile(os.path.join(BACKUPS, name), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(snap, "xstor8.db")
        for f in os.listdir(UPLOADS):
            z.write(os.path.join(UPLOADS, f), "uploads/" + f)
    os.remove(snap)
    return name


def list_backups():
    out = []
    for f in sorted(os.listdir(BACKUPS), reverse=True):
        if re.fullmatch(r"[a-z]+-\d{8}-\d{6}\.zip", f):
            p = os.path.join(BACKUPS, f)
            out.append({"name": f, "size": os.path.getsize(p), "time": datetime.fromtimestamp(os.path.getmtime(p), KW).strftime("%Y-%m-%d %H:%M")})
    return out


def backup_loop():
    while True:
        try:
            autos = [b for b in list_backups() if b["name"].startswith("auto-")]
            if not autos or time.time() - os.path.getmtime(os.path.join(BACKUPS, autos[0]["name"])) > 86400:
                create_backup("auto")
            autos = [b for b in list_backups() if b["name"].startswith("auto-")]
            for b in autos[14:]:
                os.remove(os.path.join(BACKUPS, b["name"]))
        except Exception:
            traceback.print_exc()
        time.sleep(3600)


# ───────────────────────── الإحصائيات ─────────────────────────
def compute_stats(c, include):
    s = get_settings(c)
    rate = get_rate(s)
    sts = ("completed",) if include == "completed" else ("new", "processing", "completed")
    q = ",".join("?" * len(sts))
    rows = c.execute("""SELECT o.id,o.total_usd,o.total_kwd,o.created_at,
      (SELECT COALESCE(SUM(oi.qty*COALESCE(oi.unit_cost_usd,op.cost_usd,0)),0) FROM order_items oi LEFT JOIN options op ON op.id=oi.option_id WHERE oi.order_id=o.id) cost,
      (SELECT COUNT(*) FROM order_items oi LEFT JOIN options op ON op.id=oi.option_id WHERE oi.order_id=o.id AND oi.unit_cost_usd IS NULL AND op.cost_usd IS NULL) missing
      FROM orders o WHERE o.status IN (%s)""" % q, sts).fetchall()
    daily, monthly = {}, {}
    tot = dict(sales_usd=0, sales_kwd=0, cost_usd=0, orders=0, missing=0)
    for r in rows:
        dt = utc_to_kw(r["created_at"])
        for bucket, key in ((daily, dt.strftime("%Y-%m-%d")), (monthly, dt.strftime("%Y-%m"))):
            b = bucket.setdefault(key, dict(sales_usd=0, sales_kwd=0, cost_usd=0, orders=0))
            b["sales_usd"] += r["total_usd"]; b["sales_kwd"] += r["total_kwd"]; b["cost_usd"] += r["cost"]; b["orders"] += 1
        tot["sales_usd"] += r["total_usd"]; tot["sales_kwd"] += r["total_kwd"]; tot["cost_usd"] += r["cost"]
        tot["orders"] += 1; tot["missing"] += r["missing"]

    # الطلبات الخاصة المكتملة (سعر البيع والتكلفة يدخلهما المدير)
    for r in c.execute("SELECT sale,cost,cur,done_at,created_at FROM custom_requests WHERE status='completed' AND sale IS NOT NULL").fetchall():
        sale, cost = float(r["sale"] or 0), float(r["cost"] or 0)
        if (r["cur"] or "KWD") == "USD":
            su, sk, cu = sale, sale * rate, cost
        else:
            su, sk, cu = sale / rate, sale, cost / rate
        dt = utc_to_kw(r["done_at"] or r["created_at"])
        for bucket, key in ((daily, dt.strftime("%Y-%m-%d")), (monthly, dt.strftime("%Y-%m"))):
            b = bucket.setdefault(key, dict(sales_usd=0, sales_kwd=0, cost_usd=0, orders=0))
            b["sales_usd"] += su; b["sales_kwd"] += sk; b["cost_usd"] += cu; b["orders"] += 1
        tot["sales_usd"] += su; tot["sales_kwd"] += sk; tot["cost_usd"] += cu; tot["orders"] += 1

    def fin(b):
        b["profit_usd"] = r2(b["sales_usd"] - b["cost_usd"])
        b["profit_kwd"] = r3(b["sales_kwd"] - b["cost_usd"] * rate)
        b["cost_kwd"] = r3(b["cost_usd"] * rate)
        for k in ("sales_usd", "cost_usd"):
            b[k] = r2(b[k])
        b["sales_kwd"] = r3(b["sales_kwd"])
        return b
    today = datetime.now(KW)
    days = []
    for i in range(29, -1, -1):
        k = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        days.append(dict(fin(dict(daily.get(k, dict(sales_usd=0, sales_kwd=0, cost_usd=0, orders=0)))), key=k))
    months = []
    y, m = today.year, today.month
    for i in range(11, -1, -1):
        yy, mm = y, m - i
        while mm <= 0:
            mm += 12; yy -= 1
        k = "%04d-%02d" % (yy, mm)
        months.append(dict(fin(dict(monthly.get(k, dict(sales_usd=0, sales_kwd=0, cost_usd=0, orders=0)))), key=k))
    by = {r[0]: r[1] for r in c.execute("SELECT status,COUNT(*) FROM orders GROUP BY status")}
    pend = c.execute("SELECT COALESCE(SUM(total_usd),0) u, COALESCE(SUM(total_kwd),0) k FROM orders WHERE status IN ('new','processing')").fetchone()
    top = [dict(r) for r in c.execute("""SELECT oi.name_ar name, SUM(oi.qty) qty, ROUND(SUM(oi.qty*oi.unit_usd),2) usd FROM order_items oi
         JOIN orders o ON o.id=oi.order_id WHERE o.status IN (%s) GROUP BY oi.product_id ORDER BY qty DESC LIMIT 6""" % q, sts)]
    return dict(include=include, rate=rate, total=fin(tot), today=days[-1], month=months[-1], days=days, months=months,
                orders_by_status=by, customers=c.execute("SELECT COUNT(*) FROM customers").fetchone()[0],
                pending_usd=r2(pend["u"]), pending_kwd=r3(pend["k"]), top=top,
                new_requests=c.execute("SELECT COUNT(*) FROM custom_requests WHERE status='new'").fetchone()[0])


# ───────────────────────── الصور ─────────────────────────
def sniff_image(raw):
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if raw[:3] == b"\xff\xd8\xff":
        return "jpg"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "webp"
    if raw[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    return None


def save_upload(b):
    data = str(b.get("data") or "")
    if "," in data[:120]:
        data = data.split(",", 1)[1]
    try:
        raw = base64.b64decode(data)
    except Exception:
        raise ApiError(400, "ملف غير صالح")
    if len(raw) > 7 * 1024 * 1024:
        raise ApiError(413, "حجم الصورة كبير جداً")
    ext = sniff_image(raw)
    if not ext:
        raise ApiError(400, "يُسمح بصور PNG أو JPG أو WEBP أو GIF فقط")
    name = secrets.token_hex(10) + "." + ext
    with open(os.path.join(UPLOADS, name), "wb") as f:
        f.write(raw)
    return "/uploads/" + name


IMG_RE = re.compile(r"^/uploads/[0-9a-f]{20}\.(png|jpg|webp|gif)$")
def clean_img(v):
    v = str(v or "").strip()
    if not v:
        return ""
    if IMG_RE.match(v) or v in KNOWN_STATIC_IMGS:
        return v
    raise ApiError(400, "صورة غير صالحة")


KNOWN_STATIC_IMGS = {
    "/static/esign.png", "/static/codm.png", "/static/pool.png",
    "/static/logo.png", "/static/logo.svg", "/static/wm-logo.png", "/static/wm-pattern.jpg",
    "/esign.png", "/codm.png", "/pool.png",
    "/logo.png", "/logo.svg", "/wm-logo.png", "/wm-pattern.jpg",
}


# ───────────────────────── حماية ضد النسخ والسحب ─────────────────────────
def _load_secret():
    fp = os.path.join(DATA, ".xs_secret")
    try:
        with open(fp, "rb") as f:
            v = f.read()
            if len(v) >= 32:
                return v
    except Exception:
        pass
    v = secrets.token_bytes(48)
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(fp, "wb") as f:
            f.write(v)
        os.chmod(fp, 0o600)
    except Exception:
        pass
    return v


APP_SECRET = _load_secret()
KEY_TTL = 12 * 3600
BAD_UA = re.compile(r"httrack|webcopier|webzip|teleport|offline ?explorer|sitesucker|sitecopy|wget|scrapy|python-requests|python-urllib|aiohttp|go-http-client|libwww|java/|okhttp|node-fetch|axios|headlesschrome|phantomjs|curl/", re.I)


def make_key():
    ts = str(int(time.time()))
    return ts + "." + hmac.new(APP_SECRET, ts.encode(), hashlib.sha256).hexdigest()[:32]


def key_ok(k):
    try:
        ts, sig = (k or "").split(".", 1)
        if not hmac.compare_digest(sig, hmac.new(APP_SECRET, ts.encode(), hashlib.sha256).hexdigest()[:32]):
            return False
        return 0 <= time.time() - int(ts) <= KEY_TTL
    except Exception:
        return False


# ───────────────────────── الخادم ─────────────────────────
# ───────────────────────── المزادات والحسابات والمحفظة ─────────────────────────
AUC_SCHEMA = """
CREATE TABLE IF NOT EXISTS members(
  id INTEGER PRIMARY KEY, email TEXT UNIQUE COLLATE NOCASE, name TEXT, phone TEXT, pw_hash TEXT, salt TEXT,
  balance_kwd REAL DEFAULT 0, banned INTEGER DEFAULT 0, created_at TEXT);
CREATE TABLE IF NOT EXISTS member_sessions(token_hash TEXT PRIMARY KEY, member_id INTEGER, expires INTEGER);
CREATE TABLE IF NOT EXISTS auctions(
  id INTEGER PRIMARY KEY, title_ar TEXT, title_en TEXT DEFAULT '', desc_ar TEXT DEFAULT '', desc_en TEXT DEFAULT '',
  image TEXT DEFAULT '', start_at TEXT, end_at TEXT, start_price_kwd REAL DEFAULT 0, increment_kwd REAL DEFAULT 1,
  status TEXT DEFAULT 'active', visible INTEGER DEFAULT 1, created_at TEXT);
CREATE TABLE IF NOT EXISTS bids(
  id INTEGER PRIMARY KEY, auction_id INTEGER, member_id INTEGER, amount_kwd REAL, created_at TEXT);
CREATE TABLE IF NOT EXISTS wallet_tx(
  id INTEGER PRIMARY KEY, member_id INTEGER, amount_kwd REAL, note TEXT DEFAULT '', created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_bids_auction ON bids(auction_id, amount_kwd);
CREATE INDEX IF NOT EXISTS ix_bids_member ON bids(member_id);
CREATE INDEX IF NOT EXISTS ix_wtx_member ON wallet_tx(member_id);
CREATE TABLE IF NOT EXISTS redeem_codes(
  id INTEGER PRIMARY KEY, code TEXT UNIQUE, amount_kwd REAL, note TEXT DEFAULT '', created_at TEXT,
  used_by INTEGER DEFAULT 0, used_at TEXT DEFAULT '');
"""

AUCTION_TERMS_AR = "المزادات: أي مزايدة تقدّمها هي التزام نهائي بالشراء، ولا يحق لأي مشارك أن يضع سعراً في المزاد ثم لا يشتري إذا فاز به. تحدّد الإدارة سعر البداية والحد الأدنى للزيادة في كل مزاد، ويحق لها إلغاء المزايدات المخالفة وإيقاف الحساب ومنعه من المشاركة مستقبلاً."
AUCTION_TERMS_EN = "Auctions: every bid is a binding commitment to buy. No participant may place a bid and then refuse to buy if they win. The store sets the starting price and the minimum increment for each auction, and may cancel violating bids, suspend the account and bar it from future auctions."


def local_to_ts(s):
    """'YYYY-MM-DDTHH:MM' بتوقيت الكويت ← طابع زمني (ثواني)."""
    s = norm_dt(s)
    if not s:
        return None
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=KW).timestamp())


def ts_to_local(ts):
    return datetime.fromtimestamp(int(ts), KW).strftime("%Y-%m-%dT%H:%M") if ts else ""


def mask_name(n):
    n = (n or "").strip()
    return (n[:1] + "•••") if n else "•••"


def auction_view(c, a, now=None, full=False):
    now = now or int(time.time())
    st, en = int(a["start_at"] or 0), int(a["end_at"] or 0)
    top = c.execute("""SELECT b.amount_kwd,b.member_id,b.created_at,m.name,m.email,m.phone FROM bids b JOIN members m ON m.id=b.member_id
                       WHERE b.auction_id=? ORDER BY b.amount_kwd DESC, b.id ASC LIMIT 1""", (a["id"],)).fetchone()
    cnt = c.execute("SELECT COUNT(*) FROM bids WHERE auction_id=?", (a["id"],)).fetchone()[0]
    if a["status"] == "cancelled":
        state = "cancelled"
    elif now < st:
        state = "upcoming"
    elif now < en:
        state = "live"
    else:
        state = "ended"
    sp, inc = float(a["start_price_kwd"] or 0), float(a["increment_kwd"] or 1)
    cur = float(top["amount_kwd"]) if top else sp
    d = dict(id=a["id"], title_ar=a["title_ar"], title_en=a["title_en"], desc_ar=a["desc_ar"], desc_en=a["desc_en"],
             image=a["image"] or "", start_ts=st, end_ts=en, state=state, start_price=sp, increment=inc,
             current=r3(cur), bids=cnt, min_next=r3(sp if not top else cur + inc), leader=mask_name(top["name"]) if top else "",
             now=now)
    if full:
        d["leader_id"] = top["member_id"] if top else None
        d["leader_name"] = top["name"] if top else ""
        d["leader_email"] = top["email"] if top else ""
        d["leader_phone"] = top["phone"] if top else ""
        d["visible"] = a["visible"]
        d["status"] = a["status"]
    return d


def ensure_terms_auction(c):
    if c.execute("SELECT 1 FROM settings WHERE key='terms_auction_v1'").fetchone():
        return
    s = get_settings(c)
    changed = False
    for k, add in (("terms_ar", AUCTION_TERMS_AR), ("terms_en", AUCTION_TERMS_EN)):
        cur = s.get(k, "")
        if add[:12] not in cur:
            c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                      (k, (cur.rstrip() + "\n" + add).strip()))
            changed = True
    if changed:
        try:
            v = str(int(s.get("terms_version", "1")) + 1)
        except Exception:
            v = "2"
        c.execute("INSERT INTO settings(key,value) VALUES('terms_version',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (v,))
    c.execute("INSERT INTO settings(key,value) VALUES('terms_auction_v1','1')")
    c.commit()


def site_url(s=None):
    u = (os.environ.get("SITE_URL") or "").strip().rstrip("/")
    if not u and ALLOWED_HOSTS:
        u = "https://" + sorted(ALLOWED_HOSTS)[0]
    if not u and s:
        d = ((s.get("mail_from") or s.get("smtp_user") or "").split("@") + [""])[-1].strip(" >")
        if "." in d and d not in ("resend.dev", "gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "icloud.com"):
            u = "https://" + d
    return u or "https://xstor8.store"


def code_mail(lang, code, store, link="", reset=False, purpose=None, copy_link=""):
    ar = lang != "en"
    login = purpose == "login"
    G, INK = "#c9a24b", "#0e0e12"
    store = html.escape(store)
    t1 = "رمز التحقق من بريدك" if ar else "Your verification code"
    t2 = "أدخل هذا الرمز في الموقع لتفعيل حسابك. صالح لمدة 15 دقيقة." if ar else "Enter this code on the site to activate your account. Valid for 15 minutes."
    t3 = "إذا لم تطلب هذا الرمز فتجاهل الرسالة، ولا تشاركه مع أحد." if ar else "If you did not request this, ignore this email and never share the code."
    if reset:
        t1 = "رمز استعادة كلمة المرور" if ar else "Your password reset code"
        t2 = "أدخل هذا الرمز في الموقع مع كلمة المرور الجديدة. صالح لمدة 15 دقيقة." if ar else "Enter this code on the site with your new password. Valid for 15 minutes."
    if login:
        t1 = "رمز الدخول إلى حسابك" if ar else "Your sign-in code"
        t2 = "أدخل هذا الرمز في الموقع لتسجيل الدخول. صالح لمدة 15 دقيقة." if ar else "Enter this code on the site to sign in. Valid for 15 minutes."
    btn = ""
    if link:
        btn = ('<div style="text-align:center;margin:0 0 6px"><a href="%s" style="display:inline-block;background:%s;color:%s;text-decoration:none;font-weight:700;font-size:15px;padding:13px 26px;border-radius:12px">%s</a>'
               '<div style="font-size:12px;color:#9a9486;margin-top:10px">%s</div></div>') % (
            html.escape(link, quote=True), G, INK, ("تغيير كلمة المرور" if ar else "Reset my password") if reset else (("الدخول بنقرة واحدة" if ar else "Sign in with one tap") if login else "تفعيل الحساب بنقرة واحدة" if ar else "Activate in one tap"),
            "اضغط على الرمز مطولاً لتحديده ونسخه" if ar else "Press and hold the code to select and copy it")
    if btn and copy_link:
        btn = btn.replace('<div style="font-size:12px;color:#9a9486;margin-top:10px">',
                          '<div style="margin-top:12px"><a href="%s" style="display:inline-block;border:1px solid %s;color:#7a5f1c;text-decoration:none;font-weight:700;font-size:14px;padding:10px 22px;border-radius:12px">%s</a></div><div style="font-size:12px;color:#9a9486;margin-top:10px">'
                          % (html.escape(copy_link, quote=True), G, "📋 نسخ الرمز" if ar else "📋 Copy code"), 1)
    return ('<div dir="%s" style="background:#faf7f0;max-width:520px;margin:0 auto;font-family:\'Segoe UI\',Tahoma,Arial,sans-serif;border:1px solid #e7dfcb;border-radius:16px;overflow:hidden">'
            '<div style="background:%s;padding:28px 32px"><div style="font-size:12px;letter-spacing:3px;color:%s;direction:ltr;text-align:%s">VERIFICATION</div>'
            '<div style="font-size:28px;font-weight:700;color:#f3ead2;direction:ltr;text-align:%s;margin-top:6px">%s</div><div style="height:2px;width:56px;background:%s;margin-top:14px"></div></div>'
            '<div style="padding:28px 32px;text-align:%s"><div style="font-size:15px;font-weight:700;color:%s">%s</div>'
            '<div style="margin:18px 0;background:%s;border-radius:12px;padding:20px;text-align:center;font-size:36px;font-weight:700;letter-spacing:12px;color:%s;direction:ltr;-webkit-user-select:all;user-select:all">%s</div>%s'
            '<p style="font-size:13px;line-height:1.9;color:#7a7468;margin:0 0 8px">%s</p><p style="font-size:12px;line-height:1.8;color:#9a9486;margin:0">%s</p></div></div>') % (
        "rtl" if ar else "ltr", INK, G, "right" if ar else "left", "right" if ar else "left", store, G,
        "right" if ar else "left", INK, t1, INK, G, code, btn, t2, t3)


FIELD_TYPES = ("text", "textarea", "number", "select")


def clean_fields(raw):
    """يتحقق من حقول النموذج الإضافية التي يضيفها المدير للقسم."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw or "[]")
        except ValueError:
            raw = []
    out = []
    for i, f in enumerate((raw or [])[:12]):
        if not isinstance(f, dict):
            continue
        la = txt(f.get("label_ar"), 80)
        if not la:
            continue
        ty = f.get("type") if f.get("type") in FIELD_TYPES else "text"
        opts = [txt(x, 60) for x in (f.get("options") or []) if txt(x, 60)][:20] if ty == "select" else []
        if ty == "select" and not opts:
            ty = "text"
        out.append({"id": "f%d" % i, "label_ar": la, "label_en": txt(f.get("label_en"), 80), "type": ty,
                    "required": 1 if f.get("required") in (1, True, "1", "true", "on") else 0, "options": opts})
    return out


def opt_money(v):
    s = str(v if v is not None else "").replace(",", ".").strip()
    if not s:
        return None
    try:
        n = float(s)
    except ValueError:
        raise ApiError(400, "قيمة الميزانية غير صحيحة")
    if n < 0 or n > 10_000_000:
        raise ApiError(400, "قيمة الميزانية غير صحيحة")
    return round(n, 3)


RANKS = ("bronze", "silver", "gold", "diamond", "legend")
RANK_STEP = 50.0


def member_spent(c, me):
    r = c.execute("""SELECT COALESCE(SUM(total_kwd),0) FROM orders WHERE (member_id=? OR lower(email)=lower(?))
                     AND status!='cancelled' AND (paid=1 OR status='completed')""", (me["id"], me["email"])).fetchone()
    return round(float(r[0] or 0), 3)


def rank_info(spent):
    lv = min(len(RANKS) - 1, int(spent // RANK_STEP))
    last = lv >= len(RANKS) - 1
    return {"level": lv, "key": RANKS[lv], "spent": spent, "step": RANK_STEP,
            "next_at": None if last else (lv + 1) * RANK_STEP}


def assign_accounts(c, oid):
    """يسحب حسابات من المخزون للطلب (بحسب الكمية) دون تجاوز المتوفر."""
    n = 0
    rows = c.execute("""SELECT oi.product_id pid, SUM(oi.qty) q FROM order_items oi JOIN products p ON p.id=oi.product_id
                        WHERE oi.order_id=? AND p.delivery IN ('account','code') GROUP BY oi.product_id""", (oid,)).fetchall()
    for it in rows:
        have = c.execute("SELECT COUNT(*) FROM acct_stock WHERE order_id=? AND product_id=?", (oid, it["pid"])).fetchone()[0]
        want = int(it["q"] or 0) - have
        if want <= 0:
            continue
        for r in c.execute("SELECT id FROM acct_stock WHERE product_id=? AND order_id=0 ORDER BY id LIMIT ?", (it["pid"], want)).fetchall():
            n += c.execute("UPDATE acct_stock SET order_id=?, sold_at=? WHERE id=? AND order_id=0", (oid, now_utc(), r["id"])).rowcount
    return n


CODE_DURS = ("day", "3days", "week", "month")


def delivery_payload(c, o):
    """بيانات التسليم (كود تفعيل / حسابات) — تُعرض فقط للطلب المدفوع وغير الملغي."""
    if not o["paid"] or o["status"] == "cancelled":
        return None
    rows = c.execute("""SELECT oi.product_id pid, SUM(oi.qty) q, COALESCE(p.delivery,'none') d FROM order_items oi
                        LEFT JOIN products p ON p.id=oi.product_id WHERE oi.order_id=? GROUP BY oi.product_id""", (o["id"],)).fetchall()
    need_code = any(r["d"] == "code" for r in rows)
    need_acc = sum(int(r["q"] or 0) for r in rows if r["d"] == "account")
    need_codes = sum(int(r["q"] or 0) for r in rows if r["d"] == "code")
    if not need_code and not need_acc:
        return None
    accts, codes = [], []
    for r in c.execute("""SELECT s.email, s.password, s.note, s.dur, p.name_ar, p.name_en, COALESCE(p.delivery,'none') d FROM acct_stock s
                          LEFT JOIN products p ON p.id=s.product_id WHERE s.order_id=? ORDER BY s.id""", (o["id"],)):
        if r["d"] == "code":
            codes.append(dict(product_ar=r["name_ar"] or "", product_en=r["name_en"] or "", code=r["email"], note=r["note"] or "",
                              dur=r["dur"] if r["dur"] in CODE_DURS else ""))
        else:
            accts.append(dict(product_ar=r["name_ar"] or "", product_en=r["name_en"] or "", email=r["email"], password=r["password"], note=r["note"] or ""))
    code = (o["delivery_text"] or "").strip()
    manual = bool(code)
    pending = (need_code and not manual and len(codes) < need_codes) or len(accts) < need_acc
    return {"need_code": need_code, "code": code, "code_note": (o["delivery_note"] or "").strip(),
            "code_dur": o["delivery_dur"] if o["delivery_dur"] in CODE_DURS else "", "codes": codes, "accounts": accts,
            "pending": bool(pending)}


def send_member_code(c, mid, lang="ar", reset=False, purpose=None):
    """يولّد رمزاً من 6 أرقام ويرسله للبريد. يعيد حالة الإرسال."""
    r = c.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
    if not r:
        return "missing"
    purpose = purpose or ("reset" if reset else "verify")
    reset = purpose == "reset"
    code = "%06d" % secrets.randbelow(1000000)
    salt_ = {"reset": ":reset:", "login": ":login:"}.get(purpose, ":")
    h = hmac.new(APP_SECRET, (r["email"] + salt_ + code).encode(), hashlib.sha256).hexdigest()
    c.execute("UPDATE members SET code_hash=?, code_exp=?, code_tries=0, code_sent=? WHERE id=?", (h, int(time.time()) + 900, int(time.time()), mid))
    c.commit()
    s = get_settings(c)
    ar = lang != "en"
    nm = s.get("store_name", "Xsto.r8")
    subj = {"reset": ("رمز استعادة كلمة المرور — %s" if ar else "Password reset code — %s"),
            "login": ("رمز الدخول — %s" if ar else "Sign-in code — %s")}.get(purpose, "رمز التحقق — %s" if ar else "Verification code — %s") % nm
    if os.environ.get("XS_DEV") == "1":
        print("[dev] " + {"verify": "verification"}.get(purpose, purpose) + " code for", r["email"], code)
    base = site_url(s)
    pre, key_ = {"reset": ("rc", "re"), "login": ("lc", "le")}.get(purpose, ("vc", "ve"))
    em_q = urllib.parse.quote(r["email"])
    link = "%s/#/account?%s=%s&%s=%s" % (base, pre, code, key_, em_q) if base else ""
    copy_link = ""
    st, err = send_mail(s, r["email"], subj, code_mail(lang, code, nm, link, reset, purpose, copy_link),
                        "%s: %s (valid 15 minutes)" % ({"reset": "Reset code", "login": "Sign-in code"}.get(purpose, "Verification code"), code))
    if st != "sent":
        print("[verify-mail]", r["email"], st, err)
    return st



class MemberMixin:
    def member(self, required=True, csrf=True):
        ck = SimpleCookie(self.headers.get("Cookie", ""))
        tok = ck["xs_member"].value if "xs_member" in ck else ""
        r = None
        if tok:
            c = db()
            try:
                r = c.execute("""SELECT m.* FROM member_sessions s JOIN members m ON m.id=s.member_id
                                 WHERE s.token_hash=? AND s.expires>? AND m.banned=0 AND m.verified=1""",
                              (hashlib.sha256(tok.encode()).hexdigest(), int(time.time()))).fetchone()
            finally:
                c.close()
        if not r:
            if required:
                raise ApiError(401, "سجّل الدخول أولاً", "Please log in first")
            return None
        if csrf and self.command != "GET" and self.headers.get("X-Requested-With") != "xs":
            raise ApiError(403, "طلب مرفوض", "Request refused")
        return r

    def api_member_auction(self, path, q):
        m, ip = self.command, self.ip()
        # ----- مزادات (عام) -----
        if path == "/api/auctions" and m == "GET":
            c = db()
            try:
                now = int(time.time())
                rows = c.execute("SELECT * FROM auctions WHERE visible=1 ORDER BY start_at DESC, id DESC LIMIT 60").fetchall()
                return self.json({"now": now, "auctions": [auction_view(c, a, now) for a in rows]})
            finally:
                c.close()
        mm = re.fullmatch(r"/api/auctions/(\d+)", path)
        if mm and m == "GET":
            c = db()
            try:
                a = c.execute("SELECT * FROM auctions WHERE id=? AND visible=1", (int(mm.group(1)),)).fetchone()
                if not a:
                    raise ApiError(404, "المزاد غير موجود", "Auction not found")
                d = auction_view(c, a)
                d["history"] = [dict(name=mask_name(r["name"]), amount=r["amount_kwd"], at=r["created_at"]) for r in c.execute(
                    """SELECT b.amount_kwd,b.created_at,m.name FROM bids b JOIN members m ON m.id=b.member_id
                       WHERE b.auction_id=? ORDER BY b.amount_kwd DESC, b.id ASC LIMIT 15""", (a["id"],))]
                me = self.member(required=False)
                d["mine"] = None
                if me:
                    t = c.execute("SELECT MAX(amount_kwd) FROM bids WHERE auction_id=? AND member_id=?", (a["id"], me["id"])).fetchone()[0]
                    d["mine"] = t
                    d["leading"] = bool(d["bids"]) and t is not None and float(t) >= d["current"] - 1e-9
                return self.json(d)
            finally:
                c.close()
        # ----- مزايدة -----
        if path == "/api/auction/bid" and m == "POST":
            me = self.member()
            if not rate_ok("bid:%s" % me["id"], 30, 300):
                raise ApiError(429, "محاولات كثيرة، حاول بعد قليل", "Too many attempts")
            b = self.jbody()
            amt = num(b.get("amount"), "المبلغ", 0.001, 1e6)
            if amt is None:
                raise ApiError(400, "أدخل مبلغ المزايدة", "Enter your bid")
            amt = r3(amt)
            c = db()
            try:
                c.execute("BEGIN IMMEDIATE")
                a = c.execute("SELECT * FROM auctions WHERE id=? AND visible=1", (int(b.get("auction_id") or 0),)).fetchone()
                if not a:
                    raise ApiError(404, "المزاد غير موجود", "Auction not found")
                v = auction_view(c, a)
                if v["state"] != "live":
                    raise ApiError(400, "المزاد غير مفتوح حالياً", "This auction is not open right now")
                if v["bids"] and c.execute("SELECT member_id FROM bids WHERE auction_id=? ORDER BY amount_kwd DESC, id ASC LIMIT 1", (a["id"],)).fetchone()[0] == me["id"]:
                    raise ApiError(400, "أنت صاحب أعلى مزايدة حالياً", "You already have the highest bid")
                if amt + 1e-9 < v["min_next"]:
                    raise ApiError(400, "أقل مزايدة مسموحة الآن %s د.ك" % ("%g" % v["min_next"]), "Minimum bid is %s KWD" % ("%g" % v["min_next"]))
                if get_settings(c).get("auction_require_wallet", "1") == "1":
                    held = c.execute("""SELECT COALESCE(SUM(mx),0) FROM (SELECT MAX(b.amount_kwd) AS mx FROM bids b JOIN auctions x ON x.id=b.auction_id
                                        WHERE b.member_id=? AND x.id<>? AND x.status<>'cancelled' AND x.end_at>? GROUP BY x.id)""",
                                     (me["id"], a["id"], int(time.time()))).fetchone()[0]
                    bal = float(c.execute("SELECT balance_kwd FROM members WHERE id=?", (me["id"],)).fetchone()[0] or 0)
                    if bal + 1e-9 < amt + float(held):
                        raise ApiError(400, "رصيد محفظتك لا يغطي هذه المزايدة. اشحن المحفظة أولاً", "Your wallet balance does not cover this bid. Please top up first")
                c.execute("INSERT INTO bids(auction_id,member_id,amount_kwd,created_at) VALUES(?,?,?,?)", (a["id"], me["id"], amt, now_utc()))
                s_bid = get_settings(c)
                c.commit()
                bid_body = "مزايدة جديدة على: %s\nالمشارك: %s <%s>\nالمبلغ: %s د.ك" % (a["title_ar"], me["name"], me["email"], "%g" % amt)
                threading.Thread(
                    target=notify_admin_mail,
                    args=(dict(s_bid), "مزايدة جديدة (%s د.ك) — %s" % ("%g" % amt, a["title_ar"]), bid_body),
                    daemon=True,
                ).start()
                return self.json({"ok": True, "amount": amt})
            except Exception:
                try:
                    c.rollback()
                except Exception:
                    pass
                raise
            finally:
                c.close()
        # ----- حسابات -----
        if path == "/api/member/register" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            if not rate_ok("reg:" + ip, 6, 3600):
                raise ApiError(429, "محاولات كثيرة، حاول لاحقاً", "Too many attempts")
            b = self.jbody()
            name, email, phone, pw = txt(b.get("name"), 60), txt(b.get("email"), 120).lower(), txt(b.get("phone"), 30), str(b.get("password") or "")
            if len(name) < 2:
                raise ApiError(400, "اكتب اسمك", "Enter your name")
            if not EMAIL_RE.match(email):
                raise ApiError(400, "البريد الإلكتروني غير صحيح", "Invalid email")
            if len(pw) < 8:
                raise ApiError(400, "كلمة المرور يجب ألا تقل عن 8 أحرف", "Password must be at least 8 characters")
            c = db()
            try:
                ex = c.execute("SELECT id,verified FROM members WHERE email=?", (email,)).fetchone()
                if ex and ex["verified"]:
                    raise ApiError(400, "هذا البريد مسجّل مسبقاً، سجّل الدخول", "This email is already registered")
                if ex:
                    c.execute("DELETE FROM members WHERE id=?", (ex["id"],))
                h, salt = hash_pw(pw)
                cur = c.execute("INSERT INTO members(email,name,phone,pw_hash,salt,created_at,verified) VALUES(?,?,?,?,?,?,0)", (email, name, phone, h, salt, now_utc()))
                c.commit()
                st = send_member_code(c, cur.lastrowid, "en" if b.get("lang") == "en" else "ar")
                return self.json({"ok": True, "verify": True, "email": email, "mail": st})
            finally:
                c.close()
        if path == "/api/member/login" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email = txt(b.get("email"), 120).lower()
            key = "mlogin:%s:%s" % (ip, email)
            if not rate_peek(key, 8, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), a["salt"] if a else "00" * 16)
                if not a or not hmac.compare_digest(h, a["pw_hash"]):
                    rate_hit(key)
                    raise ApiError(401, "البريد أو كلمة المرور غير صحيحة", "Wrong email or password")
                if a["banned"]:
                    raise ApiError(403, "هذا الحساب موقوف، تواصل مع الإدارة", "This account is suspended")
                if not a["verified"]:
                    if time.time() - int(a["code_sent"] or 0) > 60:
                        send_member_code(c, a["id"], "en" if b.get("lang") == "en" else "ar")
                    return self.json({"ok": True, "verify": True, "email": email})
                if mail_configured(get_settings(c)):
                    # خطوة ثانية: رمز يصل للبريد بعد نجاح كلمة المرور
                    c.execute("UPDATE members SET pw_ok_until=? WHERE id=?", (int(time.time()) + 900, a["id"]))
                    c.commit()
                    if time.time() - int(a["code_sent"] or 0) > 45 or not a["code_hash"]:
                        send_member_code(c, a["id"], "en" if b.get("lang") == "en" else "ar", purpose="login")
                    return self.json({"ok": True, "need_code": True, "email": email})
                return self.member_login_ok(c, a["id"])
            finally:
                c.close()
        if path == "/api/member/verify" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email, code = txt(b.get("email"), 120).lower(), re.sub(r"\D", "", str(b.get("code") or ""))
            key = "vfy:%s:%s" % (ip, email)
            if not rate_peek(key, 10, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                bad = ApiError(400, "الرمز غير صحيح أو منتهي", "The code is wrong or expired")
                if not a or a["verified"] or not a["code_hash"] or int(a["code_exp"] or 0) < time.time() or int(a["code_tries"] or 0) >= 5:
                    rate_hit(key)
                    raise bad
                h = hmac.new(APP_SECRET, (email + ":" + code).encode(), hashlib.sha256).hexdigest()
                if len(code) != 6 or not hmac.compare_digest(h, a["code_hash"]):
                    c.execute("UPDATE members SET code_tries=code_tries+1 WHERE id=?", (a["id"],))
                    c.commit()
                    rate_hit(key)
                    raise bad
                c.execute("UPDATE members SET verified=1, code_hash='', code_exp=0 WHERE id=?", (a["id"],))
                c.commit()
                return self.member_login_ok(c, a["id"])
            finally:
                c.close()
        if path == "/api/member/login-code" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email = txt(b.get("email"), 120).lower()
            if not rate_ok("lcip:" + ip, 10, 900) or not rate_ok("lc:%s:%s" % (ip, email), 3, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                if a and not a["banned"] and int(a["pw_ok_until"] or 0) > time.time() and time.time() - int(a["code_sent"] or 0) > 45:
                    send_member_code(c, a["id"], "en" if b.get("lang") == "en" else "ar", purpose="login")
            finally:
                c.close()
            return self.json({"ok": True})
        if path == "/api/member/login-verify" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email, code = txt(b.get("email"), 120).lower(), re.sub(r"\D", "", str(b.get("code") or ""))
            key = "lcv:%s:%s" % (ip, email)
            if not rate_peek(key, 10, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                bad = ApiError(400, "الرمز غير صحيح أو منتهي", "The code is wrong or expired")
                if (not a or a["banned"] or not a["code_hash"] or int(a["code_exp"] or 0) < time.time() or int(a["code_tries"] or 0) >= 5
                        or int(a["pw_ok_until"] or 0) < time.time()):
                    rate_hit(key)
                    raise bad
                h = hmac.new(APP_SECRET, (email + ":login:" + code).encode(), hashlib.sha256).hexdigest()
                if len(code) != 6 or not hmac.compare_digest(h, a["code_hash"]):
                    c.execute("UPDATE members SET code_tries=code_tries+1 WHERE id=?", (a["id"],))
                    c.commit()
                    rate_hit(key)
                    raise bad
                c.execute("UPDATE members SET verified=1, code_hash='', code_exp=0, code_tries=0, pw_ok_until=0 WHERE id=?", (a["id"],))
                c.commit()
                return self.member_login_ok(c, a["id"])
            finally:
                c.close()
        if path == "/api/member/forgot" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email = txt(b.get("email"), 120).lower()
            key = "fgt:%s:%s" % (ip, email)
            if not rate_ok("fgtip:" + ip, 10, 900) or not rate_ok(key, 3, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                if a and not a["banned"] and time.time() - int(a["code_sent"] or 0) > 45:
                    send_member_code(c, a["id"], "en" if b.get("lang") == "en" else "ar", reset=True)
            finally:
                c.close()
            return self.json({"ok": True})
        if path == "/api/member/reset" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email, code = txt(b.get("email"), 120).lower(), re.sub(r"\D", "", str(b.get("code") or ""))
            pw = str(b.get("password") or "")
            key = "rst:%s:%s" % (ip, email)
            if not rate_peek(key, 10, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            if len(pw) < 8 or len(pw) > 200:
                raise ApiError(400, "كلمة المرور يجب ألا تقل عن 8 أحرف", "Password must be at least 8 characters")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                bad = ApiError(400, "الرمز غير صحيح أو منتهي", "The code is wrong or expired")
                if not a or a["banned"] or not a["code_hash"] or int(a["code_exp"] or 0) < time.time() or int(a["code_tries"] or 0) >= 5:
                    rate_hit(key)
                    raise bad
                h = hmac.new(APP_SECRET, (email + ":reset:" + code).encode(), hashlib.sha256).hexdigest()
                if len(code) != 6 or not hmac.compare_digest(h, a["code_hash"]):
                    c.execute("UPDATE members SET code_tries=code_tries+1 WHERE id=?", (a["id"],))
                    c.commit()
                    rate_hit(key)
                    raise bad
                ph, salt = hash_pw(pw)
                c.execute("UPDATE members SET pw_hash=?, salt=?, verified=1, code_hash='', code_exp=0, code_tries=0 WHERE id=?", (ph, salt, a["id"]))
                c.execute("DELETE FROM member_sessions WHERE member_id=?", (a["id"],))
                c.commit()
                return self.member_login_ok(c, a["id"])
            finally:
                c.close()
        if path == "/api/member/resend" and m == "POST":
            if self.headers.get("X-Requested-With") != "xs":
                raise ApiError(403, "طلب مرفوض", "Request refused")
            b = self.jbody()
            email = txt(b.get("email"), 120).lower()
            if not rate_ok("rsd:%s:%s" % (ip, email), 3, 600):
                raise ApiError(429, "محاولات كثيرة، حاول بعد قليل", "Too many attempts")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=? AND verified=0 AND banned=0", (email,)).fetchone()
                st = "sent"
                if a:
                    if time.time() - int(a["code_sent"] or 0) < 45:
                        raise ApiError(429, "انتظر قليلاً قبل إعادة الإرسال", "Please wait a moment before resending")
                    st = send_member_code(c, a["id"], "en" if b.get("lang") == "en" else "ar")
                return self.json({"ok": True, "mail": st})
            finally:
                c.close()
        if path == "/api/member/redeem" and m == "POST":
            me = self.member(required=True)
            if not rate_peek("rd:%s" % me["id"], 8, 900) or not rate_peek("rdip:" + ip, 20, 900):
                raise ApiError(429, "محاولات كثيرة، حاول بعد قليل", "Too many attempts, try again shortly")
            raw = txt(self.jbody().get("code"), 40).upper()
            code = re.sub(r"[^A-Z0-9]", "", raw)
            c = db()
            try:
                c.execute("BEGIN IMMEDIATE")
                row = c.execute("SELECT * FROM redeem_codes WHERE REPLACE(code,'-','')=?", (code,)).fetchone() if len(code) >= 8 else None
                if not row or row["used_by"]:
                    c.rollback()
                    rate_hit("rd:%s" % me["id"]); rate_hit("rdip:" + ip)
                    raise ApiError(400, "الكود غير صحيح أو مستخدم مسبقاً", "Invalid code or already used")
                amt = r3(row["amount_kwd"])
                c.execute("UPDATE redeem_codes SET used_by=?,used_at=? WHERE id=? AND used_by=0", (me["id"], now_utc(), row["id"]))
                c.execute("UPDATE members SET balance_kwd=ROUND(COALESCE(balance_kwd,0)+?,3) WHERE id=?", (amt, me["id"]))
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (me["id"], amt, "شحن بكود " + row["code"][:4] + "••••", now_utc()))
                c.commit()
                bal = c.execute("SELECT balance_kwd FROM members WHERE id=?", (me["id"],)).fetchone()[0]
                return self.json({"ok": True, "added": amt, "balance": r3(bal)})
            except ApiError:
                raise
            except Exception:
                try:
                    c.rollback()
                except Exception:
                    pass
                raise
            finally:
                c.close()
        if path == "/api/member/delete" and m == "POST":
            me = self.member(required=True)
            b = self.jbody()
            key = "mdel:%s" % me["id"]
            if not rate_peek(key, 5, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE id=?", (me["id"],)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), a["salt"])
                if not hmac.compare_digest(h, a["pw_hash"]):
                    rate_hit(key)
                    raise ApiError(401, "كلمة المرور غير صحيحة", "Wrong password")
                reason = None
                n_orders = c.execute("SELECT COUNT(*) FROM orders WHERE member_id=? OR lower(email)=lower(?)", (a["id"], a["email"])).fetchone()[0]
                lead = c.execute("""SELECT COUNT(*) FROM auctions x WHERE x.status<>'cancelled'
                                    AND (SELECT MAX(amount_kwd) FROM bids WHERE auction_id=x.id AND member_id=?) >= (SELECT MAX(amount_kwd) FROM bids WHERE auction_id=x.id)""", (a["id"],)).fetchone()[0]
                if abs(float(a["balance_kwd"] or 0)) > 0.0005:
                    reason = ("لا يمكنك حذف الحساب لأن فيه رصيداً في المحفظة. تواصل مع الإدارة لسحبه أو استخدامه أولاً.",
                              "You cannot delete this account because it has a wallet balance. Contact us to withdraw or use it first.")
                elif n_orders:
                    reason = ("لا يمكنك حذف الحساب لأن عليه طلبات مسجلة.", "You cannot delete this account because it has orders.")
                elif lead:
                    reason = ("لا يمكنك حذف الحساب لأن لديك مزايدة متصدرة في مزاد.", "You cannot delete this account because you hold a leading bid in an auction.")
                if reason:
                    raise ApiError(409, reason[0], reason[1])
                c.execute("DELETE FROM bids WHERE member_id=?", (a["id"],))
                c.execute("DELETE FROM wallet_tx WHERE member_id=?", (a["id"],))
                c.execute("DELETE FROM member_sessions WHERE member_id=?", (a["id"],))
                c.execute("DELETE FROM members WHERE id=?", (a["id"],))
                c.commit()
            finally:
                c.close()
            return self.json({"ok": True}, 200, {"Set-Cookie": "xs_member=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"})
        if path == "/api/member/logout" and m == "POST":
            ck = SimpleCookie(self.headers.get("Cookie", ""))
            if "xs_member" in ck:
                c = db()
                try:
                    c.execute("DELETE FROM member_sessions WHERE token_hash=?", (hashlib.sha256(ck["xs_member"].value.encode()).hexdigest(),))
                    c.commit()
                finally:
                    c.close()
            return self.json({"ok": True}, 200, {"Set-Cookie": "xs_member=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"})
        if path == "/api/member/me" and m == "GET":
            me = self.member(required=False)
            if not me:
                return self.json({"member": None})
            c = db()
            try:
                now = int(time.time())
                tx = [dict(amount=r["amount_kwd"], note=r["note"], at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M")) for r in
                      c.execute("SELECT * FROM wallet_tx WHERE member_id=? ORDER BY id DESC LIMIT 30", (me["id"],))]
                bids = []
                for r in c.execute("""SELECT a.*, MAX(b.amount_kwd) AS mine FROM bids b JOIN auctions a ON a.id=b.auction_id
                                      WHERE b.member_id=? GROUP BY a.id ORDER BY MAX(b.id) DESC LIMIT 30""", (me["id"],)):
                    v = auction_view(c, r, now)
                    lead = v["current"] <= float(r["mine"]) + 1e-9
                    res = ("won" if lead else "lost") if v["state"] == "ended" else ("leading" if lead else "outbid")
                    if v["state"] == "cancelled":
                        res = "cancelled"
                    bids.append(dict(auction_id=v["id"], title_ar=v["title_ar"], title_en=v["title_en"], image=v["image"], mine=r["mine"],
                                     current=v["current"], state=v["state"], result=res, end_ts=v["end_ts"]))
                orders = [dict(order_no=r["order_no"], status=r["status"], currency=r["currency"],
                               total=ov(r, "total", r["currency"]), paid=r["paid"], pay_method=r["pay_method"],
                               delivery=delivery_payload(c, r),
                               at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d")) for r in
                          c.execute("SELECT * FROM orders WHERE email=? ORDER BY id DESC LIMIT 30", (me["email"],))]
                return self.json({"member": dict(id=me["id"], name=me["name"], email=me["email"], phone=me["phone"], balance=r3(me["balance_kwd"] or 0)),
                                  "tx": tx, "bids": bids, "orders": orders, "rank": rank_info(member_spent(c, me))})
            finally:
                c.close()
        raise ApiError(404, "غير موجود", "Not found")

    def member_login_ok(self, c, mid):
        tok = secrets.token_urlsafe(32)
        c.execute("INSERT INTO member_sessions(token_hash,member_id,expires) VALUES(?,?,?)",
                  (hashlib.sha256(tok.encode()).hexdigest(), mid, int(time.time()) + 30 * 86400))
        c.execute("DELETE FROM member_sessions WHERE expires<?", (int(time.time()),))
        c.commit()
        ck = "xs_member=%s; Path=/; HttpOnly; SameSite=Strict; Max-Age=%d%s" % (tok, 30 * 86400, "; Secure" if self.is_https() else "")
        return self.json({"ok": True}, 200, {"Set-Cookie": ck})

    def admin_auctions(self, c, me, p, q, m):
        now = int(time.time())
        if p == "auctions" and m == "GET":
            rows = c.execute("SELECT * FROM auctions ORDER BY id DESC LIMIT 200").fetchall()
            out = []
            for a in rows:
                d = auction_view(c, a, now, full=True)
                d["start_local"], d["end_local"] = ts_to_local(a["start_at"]), ts_to_local(a["end_at"])
                out.append(d)
            return self.json({"auctions": out})
        if p == "auctions" and m == "POST":
            return self.json(self._save_auction(c, None, self.jbody()))
        mm = re.fullmatch(r"auctions/(\d+)(/cancel|/bids)?", p)
        if mm:
            aid = int(mm.group(1))
            a = c.execute("SELECT * FROM auctions WHERE id=?", (aid,)).fetchone()
            if not a:
                raise ApiError(404, "غير موجود")
            if mm.group(2) == "/bids" and m == "GET":
                rows = c.execute("""SELECT b.id,b.amount_kwd,b.created_at,m.name,m.email,m.phone FROM bids b JOIN members m ON m.id=b.member_id
                                    WHERE b.auction_id=? ORDER BY b.amount_kwd DESC, b.id ASC LIMIT 200""", (aid,)).fetchall()
                return self.json({"bids": [dict(id=r["id"], amount=r["amount_kwd"], name=r["name"], email=r["email"], phone=r["phone"],
                                                at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M")) for r in rows]})
            if mm.group(2) == "/cancel" and m == "POST":
                c.execute("UPDATE auctions SET status=? WHERE id=?", ("active" if a["status"] == "cancelled" else "cancelled", aid))
                c.commit()
                return self.json({"ok": True})
            if m == "PUT":
                return self.json(self._save_auction(c, aid, self.jbody()))
            if m == "DELETE":
                c.execute("DELETE FROM bids WHERE auction_id=?", (aid,))
                c.execute("DELETE FROM auctions WHERE id=?", (aid,))
                c.commit()
                return self.json({"ok": True})
        mm = re.fullmatch(r"bids/(\d+)", p)
        if mm and m == "DELETE":
            c.execute("DELETE FROM bids WHERE id=?", (int(mm.group(1)),))
            c.commit()
            return self.json({"ok": True})
        if p == "members" and m == "GET":
            rows = c.execute("SELECT * FROM members ORDER BY id DESC LIMIT 500").fetchall()
            return self.json({"members": [dict(id=r["id"], name=r["name"], email=r["email"], phone=r["phone"], balance=r3(r["balance_kwd"] or 0),
                                               banned=r["banned"], verified=r["verified"], at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d")) for r in rows]})
        if p == "codes" and m == "GET":
            rows = c.execute("""SELECT r.*, m.name AS mname, m.email AS memail FROM redeem_codes r LEFT JOIN members m ON m.id=r.used_by
                                ORDER BY r.id DESC LIMIT 300""").fetchall()
            return self.json({"codes": [dict(id=r["id"], code=r["code"], amount=r3(r["amount_kwd"]), note=r["note"], used=bool(r["used_by"]),
                                             by=(r["mname"] or "") if r["used_by"] else "", by_email=(r["memail"] or "") if r["used_by"] else "",
                                             at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M"),
                                             used_at=utc_to_kw(r["used_at"]).strftime("%Y-%m-%d %H:%M") if r["used_at"] else "") for r in rows]})
        if p == "codes" and m == "POST":
            b = self.jbody()
            amt = num(b.get("amount"), "المبلغ", 0.001, 100000)
            if not amt:
                raise ApiError(400, "أدخل مبلغ الكود")
            cnt = int(num(b.get("count") or 1, "العدد", 1, 100) or 1)
            note = txt(b.get("note"), 80)
            alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
            out = []
            for _ in range(cnt):
                while True:
                    code = "-".join("".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3))
                    if not c.execute("SELECT 1 FROM redeem_codes WHERE code=?", (code,)).fetchone():
                        break
                c.execute("INSERT INTO redeem_codes(code,amount_kwd,note,created_at) VALUES(?,?,?,?)", (code, r3(amt), note, now_utc()))
                out.append(code)
            c.commit()
            return self.json({"ok": True, "codes": out, "amount": r3(amt)})
        mc = re.fullmatch(r"codes/(\d+)", p)
        if mc and m == "DELETE":
            c.execute("DELETE FROM redeem_codes WHERE id=? AND used_by=0", (int(mc.group(1)),))
            c.commit()
            return self.json({"ok": True})
        mm = re.fullmatch(r"members/(\d+)(/wallet|/tx)?", p)
        if mm:
            mid = int(mm.group(1))
            r = c.execute("SELECT * FROM members WHERE id=?", (mid,)).fetchone()
            if not r:
                raise ApiError(404, "غير موجود")
            if mm.group(2) == "/tx" and m == "GET":
                return self.json({"tx": [dict(amount=t["amount_kwd"], note=t["note"], at=utc_to_kw(t["created_at"]).strftime("%Y-%m-%d %H:%M"))
                                         for t in c.execute("SELECT * FROM wallet_tx WHERE member_id=? ORDER BY id DESC LIMIT 100", (mid,))]})
            if mm.group(2) == "/wallet" and m == "POST":
                b = self.jbody()
                amt = num(b.get("amount"), "المبلغ", -1e6, 1e6)
                if not amt:
                    raise ApiError(400, "أدخل مبلغاً غير صفري")
                amt = r3(amt)
                c.execute("UPDATE members SET balance_kwd=ROUND(COALESCE(balance_kwd,0)+?,3) WHERE id=?", (amt, mid))
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (mid, amt, txt(b.get("note"), 120), now_utc()))
                c.commit()
                return self.json({"ok": True, "balance": r3(c.execute("SELECT balance_kwd FROM members WHERE id=?", (mid,)).fetchone()[0])})
            if m == "PUT":
                b = self.jbody()
                if "banned" in b:
                    c.execute("UPDATE members SET banned=? WHERE id=?", (flag(b.get("banned")), mid))
                    if flag(b.get("banned")):
                        c.execute("DELETE FROM member_sessions WHERE member_id=?", (mid,))
                if "verified" in b:
                    c.execute("UPDATE members SET verified=? WHERE id=?", (flag(b.get("verified")), mid))
                c.commit()
                return self.json({"ok": True})
        raise ApiError(404, "غير موجود")

    def _save_auction(self, c, aid, b):
        t_ar = txt(b.get("title_ar"), 120)
        if len(t_ar) < 2:
            raise ApiError(400, "اكتب اسم المنتج المعروض في المزاد")
        st, en = local_to_ts(b.get("start_local")), local_to_ts(b.get("end_local"))
        if not st or not en:
            raise ApiError(400, "حدّد وقت الفتح ووقت الإغلاق")
        if en <= st:
            raise ApiError(400, "وقت الإغلاق يجب أن يكون بعد وقت الفتح")
        sp = num(b.get("start_price_kwd"), "سعر البداية", 0, 1e6) or 0
        inc = num(b.get("increment_kwd"), "الحد الأدنى للمزايدة", 0.001, 1e6)
        if not inc:
            raise ApiError(400, "حدّد قيمة المزايدة (الحد الأدنى للزيادة)")
        img = clean_img(b.get("image"))
        vals = (t_ar, txt(b.get("title_en"), 120), txt(b.get("desc_ar"), 3000), txt(b.get("desc_en"), 3000), img, st, en, r3(sp), r3(inc), flag(b.get("visible", 1)))
        if aid:
            c.execute("UPDATE auctions SET title_ar=?,title_en=?,desc_ar=?,desc_en=?,image=?,start_at=?,end_at=?,start_price_kwd=?,increment_kwd=?,visible=? WHERE id=?", vals + (aid,))
        else:
            cur = c.execute("INSERT INTO auctions(title_ar,title_en,desc_ar,desc_en,image,start_at,end_at,start_price_kwd,increment_kwd,visible,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)", vals + (now_utc(),))
            aid = cur.lastrowid
        c.commit()
        return {"ok": True, "id": aid}


class Handler(MemberMixin, BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 30  # يقطع الاتصالات البطيئة (Slowloris)
    server_version = "Xstor8"

    def version_string(self):
        return "web"

    def log_message(self, fmt, *a):
        if os.environ.get("XS_LOG"):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % a))

    # ----- ردود -----
    _GZ_TYPES = ("text/", "application/json", "application/javascript", "image/svg+xml")

    def send_bytes(self, status, body, ctype, extra=None):
        extra = dict(extra or {})
        enc = False
        if (status == 200 and len(body) > 600 and ctype.startswith(self._GZ_TYPES)
                and "gzip" in (self.headers.get("Accept-Encoding") or "")):
            body = gzip.compress(body, 6, mtime=0)
            enc = True
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if enc:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Vary", "Accept-Encoding")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("X-Robots-Tag", "noarchive")
        if self.is_https():
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                         "font-src https://fonts.gstatic.com; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
        for k, v in extra.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def json(self, obj, status=200, extra=None):
        extra = dict(extra or {}); extra.setdefault("Cache-Control", "no-store")
        h = {"Cache-Control": "no-store"}
        h.update(extra or {})
        self.send_bytes(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", h)

    def ip(self):
        if TRUST_PROXY:
            xf = self.headers.get("X-Forwarded-For", "")
            if xf:
                return xf.split(",")[0].strip()
        return self.client_address[0]

    def is_https(self):
        return FORCE_SECURE or (TRUST_PROXY and self.headers.get("X-Forwarded-Proto", "") == "https")

    def jbody(self):
        try:
            b = json.loads(self.body.decode("utf-8") or "{}")
            if not isinstance(b, dict):
                raise ValueError
            return b
        except Exception:
            raise ApiError(400, "بيانات غير صالحة", "Invalid data")

    # ----- التوجيه -----
    def do_GET(self): self.dispatch()
    def do_HEAD(self): self.dispatch()
    def do_POST(self): self.dispatch()
    def do_PUT(self): self.dispatch()
    def do_DELETE(self): self.dispatch()

    def dispatch(self):
        try:
            u = urlparse(self.path)
            path, q = u.path, parse_qs(u.query)
            cip = self.ip()
            if is_banned(cip):
                self.close_connection = True
                return self.send_bytes(429, b"too many requests", "text/plain", {"Retry-After": "1800"})
            if SCAN_RE.search(self.path.split("?",1)[0]) and not path.startswith(("/uploads/", "/static/", "/api/admin")):
                strike(cip, 4)
                return self.send_bytes(404, b"not found", "text/plain")
            if ADMIN_ALLOW and cip not in ADMIN_ALLOW and (path.startswith("/api/admin") or path.rstrip("/") == "/admin"):
                return self.send_bytes(404, b"not found", "text/plain")
            self.body = b""
            if self.command in ("POST", "PUT", "DELETE"):
                n = int(self.headers.get("Content-Length") or 0)
                limit = 10 * 1024 * 1024 if path == "/api/admin/upload" else 400 * 1024
                if n > limit:
                    self.close_connection = True
                    return self.json({"error": "too large"}, 413)
                self.body = self.rfile.read(n) if n else b""
            if path.startswith("/api/"):
                self.guard_api(path)
                return self.api(path, q)
            self.guard_assets(path)
            return self.page(path)
        except ApiError as e:
            self.json({"error": e.ar, "error_ar": e.ar, "error_en": e.en}, e.status)
        except Exception:
            traceback.print_exc()
            try:
                self.json({"error": "خطأ في الخادم", "error_ar": "خطأ في الخادم", "error_en": "Server error"}, 500)
            except Exception:
                pass

    def host(self):
        h = ""
        if TRUST_PROXY or self.peer_private():
            h = (self.headers.get("X-Forwarded-Host") or "").split(",")[0].strip()
        return (h or self.headers.get("Host") or "").lower()

    def peer_private(self):
        """الطلب جاي من وسيط على نفس الجهاز/الشبكة الداخلية (nginx, Caddy, Railway...)؛ نثق بترويسة المضيف منه فقط."""
        try:
            import ipaddress
            a = ipaddress.ip_address(self.client_address[0])
            return a.is_loopback or a.is_private
        except Exception:
            return False

    def same_host(self, url):
        try:
            n = urlparse(url).netloc.lower()
            return n == self.host() or n == (self.headers.get("Host") or "").lower() or n in ALLOWED_HOSTS
        except Exception:
            return False

    def guard_api(self, path):
        """الواجهة البرمجية تخدم موقعنا فقط: لا طلبات من نطاقات أخرى ولا أدوات سحب، ولا بدون مفتاح الجلسة."""
        h = self.headers
        ua = h.get("User-Agent", "")
        if not ua or BAD_UA.search(ua):
            raise ApiError(403, "غير مسموح", "Forbidden")
        origin = h.get("Origin")
        if origin and not self.same_host(origin):
            raise ApiError(403, "غير مسموح", "Forbidden")
        if h.get("Sec-Fetch-Site") == "cross-site":
            raise ApiError(403, "غير مسموح", "Forbidden")
        if self.command == "GET" and not rate_ok("scr:" + self.ip(), 300, 60):
            raise ApiError(429, "طلبات كثيرة، حاول بعد قليل", "Too many requests")
        if not path.startswith("/api/admin/") and not key_ok(h.get("X-XS-K", "")):
            raise ApiError(403, "انتهت الجلسة، حدّث الصفحة", "Session expired, please reload")

    def guard_assets(self, path):
        """منع استخدام صورنا وملفاتنا من مواقع أخرى (hotlink)."""
        if path.startswith(("/static/", "/uploads/")):
            ref = self.headers.get("Referer")
            if ref and not self.same_host(ref):
                raise ApiError(403, "غير مسموح", "Forbidden")
            ua = self.headers.get("User-Agent", "")
            if BAD_UA.search(ua) and path.startswith("/static/"):
                raise ApiError(403, "غير مسموح", "Forbidden")

    def index_page(self):
        fp = self.resolve_asset("index.html")
        if not fp:
            return self.send_bytes(404, b"not found", "text/plain")
        with open(fp, "rb") as f:
            body = f.read().decode("utf-8")
        host = self.host().replace('"', "")
        if host in ALLOWED_HOSTS or (ALLOWED_HOSTS and (self.headers.get("Host") or "").lower() in ALLOWED_HOSTS):
            host = (self.headers.get("Host") or host).lower().replace('"', "")
        body = body.replace("__XSK__", make_key()).replace("__XSH__", host)
        return self.send_bytes(200, body.encode("utf-8"), "text/html; charset=utf-8", {"Cache-Control": "no-store"})

    # ----- الصفحات والملفات -----
    def page(self, path):
        if path in ("/", "/index.html"):
            return self.index_page()
        if path in ("/admin", "/admin/"):
            return self.serve_asset("admin.html", "no-store")
        if path == "/healthz":
            return self.send_bytes(200, b"ok", "text/plain")
        if path == "/robots.txt":
            return self.send_bytes(200, b"User-agent: *\nDisallow: /admin\nDisallow: /api/\nDisallow: /invoice/\n", "text/plain")
        if path == "/favicon.ico":
            return self.serve_asset("favicon.png", "max-age=86400")
        if path.startswith("/static/"):
            return self.serve_asset(unquote(path[8:]), "public, max-age=300, stale-while-revalidate=86400")
        if path.startswith("/uploads/"):
            nm = unquote(path[9:])
            if not re.fullmatch(r"[0-9a-f]{20}\.(png|jpg|webp|gif)", nm):
                return self.send_bytes(404, b"not found", "text/plain")
            return self.file(os.path.join(UPLOADS, nm), "public, max-age=31536000, immutable", UPLOADS)
        m = re.fullmatch(r"/invoice/([A-Z0-9-]{6,30})", path)
        if m:
            return self.invoice(m.group(1), parse_qs(urlparse(self.path).query))
        # دعم الوصول المباشر لملفات الصور/الواجهة في جذر المستودع مثل /pool.png أو /codm.png أو /esign.png
        fp = self.resolve_asset(unquote(path.lstrip("/")))
        if fp:
            return self.file(fp, "no-cache")
        return self.send_bytes(404, "الصفحة غير موجودة".encode(), "text/plain; charset=utf-8")

    ASSET_EXT = {".html", ".js", ".css", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".woff2"}

    def resolve_asset(self, rel_path):
        """يبحث في static أولاً، ثم (للرفع في مجلد واحد) في مجلد الخادم نفسه لكن لملفات الواجهة فقط."""
        rel = rel_path.lstrip("/")
        if not rel or "\x00" in rel or any(part.startswith(".") for part in rel.split("/")):
            return None
        ext = os.path.splitext(rel)[1].lower()
        if ext not in self.ASSET_EXT:
            return None
        sroot = os.path.abspath(STATIC)
        full = os.path.abspath(os.path.join(sroot, rel))
        sfull = full if (full.startswith(sroot + os.sep) and os.path.isfile(full)) else None
        broot = os.path.abspath(BASE)
        full = os.path.abspath(os.path.join(broot, rel))
        # في مجلد الخادم: ملفات مباشرة فقط (بدون مجلدات فرعية مثل data)
        bfull = full if (os.path.dirname(full) == broot and os.path.isfile(full)) else None
        if sfull and bfull and os.path.abspath(sfull) != bfull:
            # نسختان: نخدم الأحدث (حتى لا تطغى نسخة قديمة في static على الملف الجديد المرفوع)
            try:
                return bfull if os.path.getmtime(bfull) > os.path.getmtime(sfull) else sfull
            except OSError:
                return sfull
        return sfull or bfull

    def serve_asset(self, rel, cache):
        fp = self.resolve_asset(rel)
        if fp:
            return self.file(fp, cache)
        return self.send_bytes(404, b"not found", "text/plain")

    def file(self, p, cache, root=None):
        p = os.path.abspath(p)
        if root and not (p == os.path.abspath(root) or p.startswith(os.path.abspath(root) + os.sep)):
            return self.send_bytes(404, b"not found", "text/plain")
        if not os.path.isfile(p):
            return self.send_bytes(404, b"not found", "text/plain")
        ct = mimetypes.guess_type(p)[0] or "application/octet-stream"
        if ct.startswith("text/") or ct in ("application/javascript", "image/svg+xml", "application/json"):
            ct += "; charset=utf-8" if "charset" not in ct else ""
        st = os.stat(p)
        etag = '"%x-%x"' % (int(st.st_mtime), st.st_size)
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            self.end_headers()
            return
        with open(p, "rb") as f:
            body = f.read()
        self.send_bytes(200, body, ct, {"Cache-Control": cache, "ETag": etag})

    def invoice(self, no, q):
        if not rate_ok("inv:" + self.ip(), 60, 600):
            return self.send_bytes(429, b"Too many requests", "text/plain")
        c = db()
        try:
            o = c.execute("SELECT * FROM orders WHERE order_no=?", (no,)).fetchone()
            tok = (q.get("t") or [""])[0]
            if not o or not hmac.compare_digest(o["token"], tok):
                return self.send_bytes(404, "الفاتورة غير موجودة".encode(), "text/plain; charset=utf-8")
            items = [dict(r) for r in c.execute("SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
            lang = (q.get("lang") or [o["lang"]])[0]
            self.send_bytes(200, invoice_html(o, items, get_settings(c), "en" if lang == "en" else "ar").encode("utf-8"),
                            "text/html; charset=utf-8", {"Cache-Control": "no-store"})
        finally:
            c.close()

    # ----- المصادقة -----
    def admin(self, need_csrf=True):
        ck = SimpleCookie(self.headers.get("Cookie", ""))
        tok = ck["xs_admin"].value if "xs_admin" in ck else ""
        if not tok:
            raise ApiError(401, "غير مصرح")
        c = db()
        r = c.execute("""SELECT a.id,a.username,a.must_change FROM sessions s JOIN admins a ON a.id=s.admin_id
                         WHERE s.token_hash=? AND s.expires>?""", (hashlib.sha256(tok.encode()).hexdigest(), int(time.time()))).fetchone()
        c.close()
        if not r:
            raise ApiError(401, "انتهت الجلسة، سجّل الدخول مجدداً")
        if self.command != "GET" and need_csrf and self.headers.get("X-Requested-With") != "xs":
            raise ApiError(403, "طلب مرفوض")
        return dict(r)

    # ----- واجهة API -----
    def api(self, path, q):
        m, ip = self.command, self.ip()
        if path.startswith("/api/admin/"):
            return self.api_admin(path[11:], q)
        # ----- عامة -----
        if path == "/api/store" and m == "GET":
            c = db()
            try:
                return self.json(store_payload(c))
            finally:
                c.close()
        if path == "/api/coupon/check" and m == "POST":
            if not rate_ok("cp:" + ip, 40, 600):
                raise ApiError(429, "محاولات كثيرة، حاول لاحقاً", "Too many attempts")
            b = self.jbody()
            c = db()
            try:
                s = get_settings(c); rate = get_rate(s); nl = now_local()
                lines, su, sk = price_cart(c, b.get("items"), rate, nl)
                du, dk, cp = apply_coupon(c, b.get("code"), su, sk, rate, nl)
                if not cp:
                    raise ApiError(400, "أدخل كود الكوبون", "Enter a coupon code")
                return self.json({"ok": True, "code": cp["code"], "discount_usd": du, "discount_kwd": dk})
            finally:
                c.close()
        if path == "/api/order" and m == "POST":
            return self.create_order(self.jbody(), ip)
        if path == "/api/track" and m == "GET":
            if not rate_ok("tr:" + ip, 40, 600):
                raise ApiError(429, "محاولات كثيرة، حاول لاحقاً", "Too many attempts")
            no = txt((q.get("order") or [""])[0], 40).upper()
            c = db()
            try:
                o = c.execute("SELECT * FROM orders WHERE order_no=?", (no,)).fetchone()
                if not o:
                    raise ApiError(404, "لم يتم العثور على طلب بهذا الرقم", "No order found with this number")
                items = [dict(name_ar=r["name_ar"], name_en=r["name_en"], label_ar=r["label_ar"], label_en=r["label_en"], qty=r["qty"])
                         for r in c.execute("SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
                tk_ = (q.get("t") or [""])[0]
                dl = delivery_payload(c, o) if (tk_ and o["token"] and hmac.compare_digest(str(tk_), str(o["token"]))) else None
                return self.json({"order_no": o["order_no"], "status": o["status"], "currency": o["currency"], "delivery": dl,
                                  "total": ov(o, "total", o["currency"]), "paid": o["paid"], "pay_method": o["pay_method"], "items": items,
                                  "created_at": utc_to_kw(o["created_at"]).strftime("%Y-%m-%d %H:%M"),
                                  "updated_at": utc_to_kw(o["updated_at"]).strftime("%Y-%m-%d %H:%M")})
            finally:
                c.close()
        if path == "/api/custom" and m == "POST":
            if not rate_ok("cr:" + ip, 8, 3600):
                raise ApiError(429, "تم تجاوز عدد الطلبات المسموح، حاول لاحقاً", "Too many requests, try later")
            b = self.jbody()
            msg = txt(b.get("message"), 2000)
            email = txt(b.get("email"), 120).lower()
            contact = txt(b.get("contact"), 80)
            if len(msg) < 3:
                raise ApiError(400, "اكتب تفاصيل الطلب", "Please describe your request")
            if email and not EMAIL_RE.match(email):
                raise ApiError(400, "البريد الإلكتروني غير صحيح", "Invalid email")
            if not email and not contact:
                raise ApiError(400, "أدخل بريدك أو وسيلة تواصل", "Enter your email or a contact method")
            c = db()
            try:
                kind = txt(b.get("kind"), 40)
                if not c.execute("SELECT 1 FROM sections WHERE slug=? AND kind='custom'", (kind,)).fetchone() and kind != "account":
                    raise ApiError(400, "نوع الطلب غير صحيح", "Invalid request type")
                sec_ = c.execute("SELECT * FROM sections WHERE slug=? AND kind='custom'", (kind,)).fetchone()
                extra_list, budget, bcur = [], None, ""
                if sec_:
                    ans = b.get("extra") if isinstance(b.get("extra"), dict) else {}
                    for f in clean_fields(sec_["fields"]):
                        val = txt(ans.get(f["id"]), 500)
                        if not val:
                            if f["required"]:
                                raise ApiError(400, "حقل «%s» مطلوب" % f["label_ar"], "The field \"%s\" is required" % (f["label_en"] or f["label_ar"]))
                            continue
                        if f["type"] == "select" and val not in f["options"]:
                            raise ApiError(400, "اختيار غير صحيح في «%s»" % f["label_ar"], "Invalid choice")
                        if f["type"] == "number":
                            try:
                                float(val.replace(",", "."))
                            except ValueError:
                                raise ApiError(400, "«%s» يجب أن يكون رقماً" % f["label_ar"], "Must be a number")
                        extra_list.append({"label": f["label_ar"], "value": val})
                    if sec_["budget_on"]:
                        budget = opt_money(b.get("budget"))
                        if budget is None or budget <= 0:
                            raise ApiError(400, "حدّد ميزانيتك", "Please enter your budget")
                        bcur = "USD" if b.get("budget_cur") == "USD" else "KWD"
                        bk = budget * get_rate(get_settings(c)) if bcur == "USD" else budget
                        if sec_["budget_min"] is not None and bk + 1e-9 < float(sec_["budget_min"]):
                            raise ApiError(400, "الحد الأدنى للميزانية %s د.ك" % sec_["budget_min"], "Minimum budget is %s KWD" % sec_["budget_min"])
                        if sec_["budget_max"] is not None and bk - 1e-9 > float(sec_["budget_max"]):
                            raise ApiError(400, "الحد الأعلى للميزانية %s د.ك" % sec_["budget_max"], "Maximum budget is %s KWD" % sec_["budget_max"])
                cur = c.execute("INSERT INTO custom_requests(kind,message,name,email,contact,created_at,extra,budget,budget_cur) VALUES(?,?,?,?,?,?,?,?,?)",
                                (kind, msg, txt(b.get("name"), 80), email, contact, now_utc(),
                                 json.dumps(extra_list, ensure_ascii=False) if extra_list else "", budget, bcur))
                rid = cur.lastrowid
                s_cr = get_settings(c)
                c.commit()
                cr_body = "طلب خاص جديد #%d\nالقسم: %s\nالاسم: %s\nالبريد: %s\nالتواصل: %s\n\nالتفاصيل:\n%s" % (
                    rid, kind, txt(b.get("name"), 80) or "-", email or "-", contact or "-", msg) + \
                    ("\nالميزانية: %s %s" % (budget, bcur) if budget else "") + "".join("\n%s: %s" % (x["label"], x["value"]) for x in extra_list)
                threading.Thread(
                    target=notify_admin_mail,
                    args=(dict(s_cr), "طلب خاص جديد #%d — %s" % (rid, s_cr.get("store_name", "Xsto.r8")), cr_body),
                    daemon=True,
                ).start()
                return self.json({"ok": True, "id": rid})
            finally:
                c.close()
        if path.startswith(("/api/auction", "/api/member/")):
            return self.api_member_auction(path, q)
        raise ApiError(404, "غير موجود", "Not found")

    def create_order(self, b, ip):
        if not rate_ok("ord:" + ip, 12, 3600):
            raise ApiError(429, "تم تجاوز عدد الطلبات المسموح، حاول لاحقاً", "Too many orders, try again later")
        email = txt(b.get("email"), 120).lower()
        name, contact, phone = txt(b.get("name"), 80), txt(b.get("contact"), 80), txt(b.get("phone"), 40)
        notes = txt(b.get("notes"), 500)
        cur = b.get("currency") if b.get("currency") == "USD" else "KWD"
        pay = "wallet" if b.get("pay") == "wallet" else "whatsapp"
        me = self.member(required=True) if pay == "wallet" else None
        if me:
            email, name = me["email"].lower(), (me["name"] or name)
        lang = "en" if b.get("lang") == "en" else "ar"
        if not b.get("accepted_terms"):
            raise ApiError(400, "يجب الموافقة على الشروط والأحكام", "You must accept the terms")
        if not EMAIL_RE.match(email):
            raise ApiError(400, "أدخل بريداً إلكترونياً صحيحاً", "Enter a valid email address")
        if len(name) < 2:
            raise ApiError(400, "أدخل اسمك", "Enter your name")
        if len(contact) < 3:
            raise ApiError(400, "أدخل رقم واتساب أو معرّف تيليجرام للتواصل", "Enter a WhatsApp number or Telegram username")
        c = db()
        try:
            c.execute("BEGIN IMMEDIATE")
            s = get_settings(c); rate = get_rate(s); nl = now_local()
            lines, su, sk = price_cart(c, b.get("items"), rate, nl)
            du, dk, cp = apply_coupon(c, b.get("coupon"), su, sk, rate, nl)
            tu, tk = r2(su - du), r3(sk - dk)
            t = now_utc()
            paid = 0
            if pay == "wallet":
                mrow = c.execute("SELECT balance_kwd FROM members WHERE id=? AND banned=0", (me["id"],)).fetchone()
                held = c.execute("""SELECT COALESCE(SUM(mx),0) FROM (SELECT MAX(b.amount_kwd) AS mx FROM bids b JOIN auctions x ON x.id=b.auction_id
                                    WHERE b.member_id=? AND x.status<>'cancelled' AND x.end_at>? GROUP BY x.id)""", (me["id"], int(time.time()))).fetchone()[0]
                avail = float(mrow["balance_kwd"] or 0) - float(held or 0) if mrow else 0
                if tk <= 0 or avail + 1e-9 < tk:
                    raise ApiError(400, "رصيدك لا يكفي لهذا الطلب. اشحن رصيدك أو اختر الدفع عبر واتساب", "Your balance is not enough. Top up or pay via WhatsApp")
                c.execute("UPDATE members SET balance_kwd=ROUND(COALESCE(balance_kwd,0)-?,3) WHERE id=?", (tk, me["id"]))
                paid = 1
            cu = c.execute("SELECT id FROM customers WHERE email=?", (email,)).fetchone()
            if cu:
                cid = cu["id"]
                c.execute("UPDATE customers SET name=?,phone=?,contact=? WHERE id=?", (name, phone, contact, cid))
            else:
                cid = c.execute("INSERT INTO customers(email,name,phone,contact,created_at) VALUES(?,?,?,?,?)", (email, name, phone, contact, t)).lastrowid
            alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
            while True:
                no = "XS-%s-%s" % (datetime.now(KW).strftime("%y%m%d"), "".join(secrets.choice(alphabet) for _ in range(5)))
                if not c.execute("SELECT 1 FROM orders WHERE order_no=?", (no,)).fetchone():
                    break
            token = secrets.token_urlsafe(12)
            oid = c.execute("""INSERT INTO orders(order_no,token,customer_id,email,name,phone,contact,notes,currency,subtotal_usd,subtotal_kwd,
                discount_usd,discount_kwd,total_usd,total_kwd,coupon_code,status,lang,email_status,created_at,updated_at,pay_method,paid,member_id)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (no, token, cid, email, name, phone, contact, notes, cur, su, sk, du, dk, tu, tk, cp["code"] if cp else None,
                             "new", lang, "pending", t, t, pay, paid, me["id"] if me else 0)).lastrowid
            if paid:
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (me["id"], -tk, "دفع الطلب " + no, t))
            for l in lines:
                c.execute("""INSERT INTO order_items(order_id,option_id,product_id,name_ar,name_en,label_ar,label_en,image,qty,unit_usd,unit_kwd,unit_cost_usd)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""", (oid, l["option_id"], l["product_id"], l["name_ar"], l["name_en"], l["label_ar"], l["label_en"],
                                                         l["image"], l["qty"], l["unit_usd"], l["unit_kwd"], l["cost"]))
                if l["stock"] is not None:
                    c.execute("UPDATE options SET stock=stock-? WHERE id=?", (l["qty"], l["option_id"]))
            if cp:
                c.execute("UPDATE coupons SET used=used+1 WHERE id=?", (cp["id"],))
            if paid:
                assign_accounts(c, oid)
            c.commit()
        except Exception:
            try:
                c.rollback()
            except Exception:
                pass
            raise
        finally:
            c.close()
        threading.Thread(target=deliver_invoice, args=(oid, True), daemon=True).start()
        self.json({"ok": True, "order_no": no, "token": token, "currency": cur, "paid": paid, "pay_method": pay,
                   "total": tk if cur == "KWD" else tu,
                   "total_usd": tu, "total_kwd": tk, "email_enabled": mail_configured(s), "invoice_url": "/invoice/%s?t=%s&lang=%s" % (no, token, lang)})

    # ───── لوحة التحكم ─────
    def api_admin(self, p, q):
        m, ip = self.command, self.ip()
        if p == "login" and m == "POST":
            key = "login:" + ip
            if not rate_peek(key, 6, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة ثم أعد المحاولة")
            b = self.jbody()
            c = db()
            try:
                a = c.execute("SELECT * FROM admins WHERE username=?", (txt(b.get("username"), 60),)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), a["salt"] if a else "00" * 16)
                if not a or not hmac.compare_digest(h, a["pw_hash"]):
                    rate_hit(key)
                    raise ApiError(401, "اسم المستخدم أو كلمة المرور غير صحيحة")
                tok = secrets.token_urlsafe(32)
                c.execute("INSERT INTO sessions(token_hash,admin_id,expires,created) VALUES(?,?,?,?)",
                          (hashlib.sha256(tok.encode()).hexdigest(), a["id"], int(time.time()) + 14 * 86400, now_utc()))
                c.commit()
                ck = "xs_admin=%s; Path=/; HttpOnly; SameSite=Strict; Max-Age=%d%s" % (tok, 14 * 86400, "; Secure" if self.is_https() else "")
                return self.json({"ok": True, "must_change": bool(a["must_change"]), "username": a["username"]}, 200, {"Set-Cookie": ck})
            finally:
                c.close()
        me = self.admin()
        c = db()
        try:
            return self.admin_routes(c, me, p, q, m)
        finally:
            c.close()

    def admin_routes(self, c, me, p, q, m):
        if p.startswith(("auctions", "members", "bids/", "codes")):
            return self.admin_auctions(c, me, p, q, m)
        if p == "me" and m == "GET":
            return self.json({"username": me["username"], "must_change": bool(me["must_change"])})
        if p == "logout" and m == "POST":
            ck = SimpleCookie(self.headers.get("Cookie", ""))
            c.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(ck["xs_admin"].value.encode()).hexdigest(),))
            c.commit()
            return self.json({"ok": True}, 200, {"Set-Cookie": "xs_admin=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"})
        if p == "password" and m == "POST":
            b = self.jbody()
            a = c.execute("SELECT * FROM admins WHERE id=?", (me["id"],)).fetchone()
            h, _ = hash_pw(str(b.get("current") or ""), a["salt"])
            if not hmac.compare_digest(h, a["pw_hash"]):
                raise ApiError(400, "كلمة المرور الحالية غير صحيحة")
            npw, nu = str(b.get("new") or ""), txt(b.get("username"), 60) or a["username"]
            if len(npw) < 8:
                raise ApiError(400, "كلمة المرور الجديدة يجب ألا تقل عن 8 أحرف")
            if len(nu) < 3:
                raise ApiError(400, "اسم المستخدم قصير")
            nh, ns = hash_pw(npw)
            c.execute("UPDATE admins SET username=?,pw_hash=?,salt=?,must_change=0 WHERE id=?", (nu, nh, ns, me["id"]))
            ck = SimpleCookie(self.headers.get("Cookie", ""))
            c.execute("DELETE FROM sessions WHERE admin_id=? AND token_hash<>?", (me["id"], hashlib.sha256(ck["xs_admin"].value.encode()).hexdigest()))
            c.commit()
            try:
                os.remove(os.path.join(DATA, "FIRST_ADMIN_LOGIN.txt"))
            except Exception:
                pass
            return self.json({"ok": True})
        if me["must_change"]:
            raise ApiError(403, "يجب تغيير كلمة المرور أولاً")
        # ----- الإعدادات -----
        if p == "settings":
            if m == "GET":
                s = get_settings(c)
                if s.get("smtp_pass"):
                    s["smtp_pass"] = MASK
                if s.get("resend_api_key"):
                    s["resend_api_key"] = MASK
                return self.json(s)
            if m == "PUT":
                b = self.jbody()
                cur = get_settings(c)
                for k in DEFAULTS:
                    if k not in b or k == "terms_version":
                        continue
                    v = str(b[k] if b[k] is not None else "")
                    if k in ("smtp_pass", "resend_api_key") and v == MASK:
                        continue
                    if k == "kwd_per_usd":
                        x = num(v, "سعر الصرف", 0.05, 2)
                        if x is None:
                            raise ApiError(400, "أدخل سعر الصرف")
                        v = str(x)
                    if k == "logo_url" and v and not (v in KNOWN_STATIC_IMGS or IMG_RE.match(v)):
                        raise ApiError(400, "شعار غير صالح")
                    if k in ("terms_ar", "terms_en"):
                        v = v.strip()[:6000]
                    elif k.startswith("announcement"):
                        v = v.strip()[:300]
                    else:
                        v = v.strip()[:200]
                    c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v))
                if ("terms_ar" in b and b["terms_ar"].strip() != cur["terms_ar"]) or ("terms_en" in b and b["terms_en"].strip() != cur["terms_en"]):
                    c.execute("INSERT INTO settings(key,value) VALUES('terms_version',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (str(int(cur["terms_version"]) + 1),))
                c.commit()
                return self.json({"ok": True})
        if p == "settings/test-email" and m == "POST":
            s = get_settings(c)
            to = txt(self.jbody().get("to"), 120) or s.get("notify_email") or s.get("smtp_user")
            if not EMAIL_RE.match(to or ""):
                raise ApiError(400, "أدخل بريداً صحيحاً للاختبار")
            st, err = send_mail(s, to, "Xsto.r8 — اختبار البريد", "<p dir='rtl'>إعدادات البريد تعمل بنجاح ✅</p>", "SMTP OK")
            return self.json({"status": st, "error": err})
        if p == "upload" and m == "POST":
            return self.json({"ok": True, "url": save_upload(self.jbody())})
        # ----- الأقسام -----
        if p == "sections":
            if m == "GET":
                rows = [dict(r, products=c.execute("SELECT COUNT(*) FROM products WHERE section_id=?", (r["id"],)).fetchone()[0])
                        for r in c.execute("SELECT * FROM sections ORDER BY parent_id IS NOT NULL, sort, id")]
                return self.json(rows)
            if m == "POST":
                b = self.jbody()
                nar = txt(b.get("name_ar"), 80)
                if not nar:
                    raise ApiError(400, "اسم القسم مطلوب")
                par = b.get("parent_id")
                if par and not c.execute("SELECT 1 FROM sections WHERE id=? AND parent_id IS NULL", (par,)).fetchone():
                    raise ApiError(400, "القسم الأب غير صحيح")
                kind = "custom" if b.get("kind") == "custom" else "products"
                slug = "s-" + secrets.token_hex(4)
                cur = c.execute("INSERT INTO sections(slug,parent_id,kind,name_ar,name_en,desc_ar,desc_en,icon,sort,visible,image) VALUES(?,?,?,?,?,?,?,?,?,1,?)",
                                (slug, par or None, kind, nar, txt(b.get("name_en"), 80), txt(b.get("desc_ar"), 300), txt(b.get("desc_en"), 300),
                                 txt(b.get("icon"), 8), int(num(b.get("sort"), "الترتيب", -1000, 1000) or 0), clean_img(b.get("image"))))
                if kind == "custom":
                    self._save_custom_cfg(c, cur.lastrowid, b)
                c.commit()
                return self.json({"ok": True, "id": cur.lastrowid})
        mm = re.fullmatch(r"sections/(\d+)", p)
        if mm:
            sid = int(mm.group(1))
            sec = c.execute("SELECT * FROM sections WHERE id=?", (sid,)).fetchone()
            if not sec:
                raise ApiError(404, "القسم غير موجود")
            if m == "PUT":
                b = self.jbody()
                for k, n in (("name_ar", 80), ("name_en", 80), ("desc_ar", 300), ("desc_en", 300), ("icon", 8)):
                    if k in b:
                        if k == "name_ar" and not txt(b[k], n):
                            raise ApiError(400, "اسم القسم مطلوب")
                        c.execute("UPDATE sections SET %s=? WHERE id=?" % k, (txt(b[k], n), sid))
                if "sort" in b:
                    c.execute("UPDATE sections SET sort=? WHERE id=?", (int(num(b["sort"], "الترتيب", -1000, 1000) or 0), sid))
                if "visible" in b:
                    c.execute("UPDATE sections SET visible=? WHERE id=?", (flag(b["visible"]), sid))
                if "image" in b:
                    c.execute("UPDATE sections SET image=? WHERE id=?", (clean_img(b["image"]), sid))
                if sec["kind"] == "custom":
                    self._save_custom_cfg(c, sid, b)
                c.commit()
                return self.json({"ok": True})
            if m == "DELETE":
                if c.execute("SELECT 1 FROM products WHERE section_id=?", (sid,)).fetchone() or c.execute("SELECT 1 FROM sections WHERE parent_id=?", (sid,)).fetchone():
                    raise ApiError(409, "لا يمكن حذف قسم يحتوي على منتجات أو أقسام فرعية. أخفِه بدلاً من ذلك")
                c.execute("DELETE FROM sections WHERE id=?", (sid,))
                c.commit()
                return self.json({"ok": True})
        # ----- المنتجات -----
        if p == "products":
            if m == "GET":
                return self.json(self.admin_products(c))
            if m == "POST":
                return self.json(self.save_product(c, None, self.jbody()))
        mm = re.fullmatch(r"products/(\d+)", p)
        if mm:
            pid = int(mm.group(1))
            if not c.execute("SELECT 1 FROM products WHERE id=?", (pid,)).fetchone():
                raise ApiError(404, "المنتج غير موجود")
            if m == "PUT":
                return self.json(self.save_product(c, pid, self.jbody()))
            if m == "DELETE":
                c.execute("DELETE FROM options WHERE product_id=?", (pid,))
                c.execute("DELETE FROM products WHERE id=?", (pid,))
                c.commit()
                return self.json({"ok": True})
        # ----- الكوبونات والعروض -----
        if p == "coupons":
            if m == "GET":
                return self.json([dict(r) for r in c.execute("SELECT * FROM coupons ORDER BY id DESC")])
            if m == "POST":
                return self.json(self.save_coupon(c, None, self.jbody()))
        mm = re.fullmatch(r"coupons/(\d+)", p)
        if mm:
            cid = int(mm.group(1))
            if m == "PUT":
                return self.json(self.save_coupon(c, cid, self.jbody()))
            if m == "DELETE":
                c.execute("DELETE FROM coupons WHERE id=?", (cid,))
                c.commit()
                return self.json({"ok": True})
        if p in ("sales", "sales/clear") and m == "POST":
            b = self.jbody()
            scope = b.get("scope")
            if scope == "all":
                where, args = "1=1", []
            elif scope == "section":
                sid = int(b.get("section_id") or 0)
                where = "product_id IN (SELECT id FROM products WHERE section_id=? OR section_id IN (SELECT id FROM sections WHERE parent_id=?))"
                args = [sid, sid]
            elif scope == "products":
                ids = [int(x) for x in (b.get("product_ids") or [])][:200]
                if not ids:
                    raise ApiError(400, "اختر منتجاً واحداً على الأقل")
                where, args = "product_id IN (%s)" % ",".join("?" * len(ids)), ids
            else:
                raise ApiError(400, "نطاق غير صحيح")
            if p == "sales/clear":
                n = c.execute("UPDATE options SET sale_percent=NULL,sale_start=NULL,sale_end=NULL WHERE " + where, args).rowcount
            else:
                pc = num(b.get("percent"), "النسبة", 0.1, 95)
                if pc is None:
                    raise ApiError(400, "أدخل نسبة الخصم")
                st, en = norm_dt(b.get("start")), norm_dt(b.get("end"))
                if st and en and en < st:
                    raise ApiError(400, "نهاية العرض قبل بدايته")
                n = c.execute("UPDATE options SET sale_percent=?,sale_start=?,sale_end=? WHERE " + where, [pc, st, en] + args).rowcount
            c.commit()
            return self.json({"ok": True, "options": n})
        # ----- التسليم والمخزون -----
        if p == "delivery" and m == "GET":
            rows = []
            for r in c.execute("""SELECT p.id, p.name_ar, p.section_id, COALESCE(p.delivery,'none') delivery,
                (SELECT COUNT(*) FROM acct_stock s WHERE s.product_id=p.id AND s.order_id=0) free,
                (SELECT COUNT(*) FROM acct_stock s WHERE s.product_id=p.id AND s.order_id!=0) sold
                FROM products p ORDER BY p.section_id, p.sort, p.id"""):
                rows.append(dict(r))
            return self.json({"products": rows})
        mm = re.fullmatch(r"delivery/(\d+)", p)
        if mm and m == "PUT":
            mode = (self.jbody().get("mode") or "none")
            if mode not in ("none", "code", "account"):
                raise ApiError(400, "نوع تسليم غير صحيح")
            c.execute("UPDATE products SET delivery=? WHERE id=?", (mode, int(mm.group(1))))
            c.commit()
            return self.json({"ok": True})
        mm = re.fullmatch(r"stock/(\d+)", p)
        if mm and m == "GET":
            pid = int(mm.group(1))
            rows = [dict(r) for r in c.execute("""SELECT s.id, s.email, s.password, s.note, s.dur, s.order_id, s.sold_at, o.order_no
                FROM acct_stock s LEFT JOIN orders o ON o.id=s.order_id WHERE s.product_id=? ORDER BY s.id DESC LIMIT 300""", (pid,))]
            md_ = c.execute("SELECT COALESCE(delivery,'none') d FROM products WHERE id=?", (pid,)).fetchone()
            return self.json({"items": rows, "mode": md_["d"] if md_ else "none"})
        if mm and m == "POST":
            pid = int(mm.group(1))
            if not c.execute("SELECT 1 FROM products WHERE id=?", (pid,)).fetchone():
                raise ApiError(404, "المنتج غير موجود")
            b = self.jbody()
            dnote = txt(b.get("note"), 500)
            added = 0
            pd_ = c.execute("SELECT COALESCE(delivery,'none') d FROM products WHERE id=?", (pid,)).fetchone()["d"]
            if pd_ == "code":
                cd_ = txt(b.get("code") or b.get("email"), 300)
                if not cd_:
                    raise ApiError(400, "اكتب الكود")
                du_ = str(b.get("dur") or "")
                if du_ and du_ not in CODE_DURS:
                    raise ApiError(400, "مدة غير صحيحة")
                c.execute("INSERT INTO acct_stock(product_id,email,password,note,dur,created_at) VALUES(?,?,?,?,?,?)",
                          (pid, cd_, "", dnote, du_, now_utc()))
                c.commit()
                return self.json({"ok": True, "added": 1})
            if b.get("email") or b.get("password"):
                em_, pw_ = txt(b.get("email"), 160), txt(b.get("password"), 200)
                if not em_ or not pw_:
                    raise ApiError(400, "اكتب الإيميل وكلمة المرور")
                c.execute("INSERT INTO acct_stock(product_id,email,password,note,created_at) VALUES(?,?,?,?,?)",
                          (pid, em_, pw_, dnote, now_utc()))
                c.commit()
                return self.json({"ok": True, "added": 1})
            for line in str(b.get("lines") or "").splitlines()[:300]:
                line = line.strip()
                if not line:
                    continue
                if "|" in line:
                    parts = [x.strip() for x in line.split("|", 2)]
                elif "\t" in line:
                    parts = [x.strip() for x in line.split("\t", 2)]
                elif ":" in line:
                    parts = [x.strip() for x in line.split(":", 1)]
                else:
                    parts = [x.strip() for x in line.split(None, 1)]
                if len(parts) < 2 or not parts[0] or not parts[1]:
                    continue
                note = txt(parts[2], 500) if len(parts) > 2 and parts[2] else dnote
                c.execute("INSERT INTO acct_stock(product_id,email,password,note,created_at) VALUES(?,?,?,?,?)",
                          (pid, txt(parts[0], 160), txt(parts[1], 200), note, now_utc()))
                added += 1
            c.commit()
            return self.json({"ok": True, "added": added})
        mm = re.fullmatch(r"stock-item/(\d+)", p)
        if mm and m == "DELETE":
            n = c.execute("DELETE FROM acct_stock WHERE id=? AND order_id=0", (int(mm.group(1)),)).rowcount
            c.commit()
            if not n:
                raise ApiError(409, "لا يمكن حذف حساب مُسلَّم لطلب")
            return self.json({"ok": True})
        mm = re.fullmatch(r"orders/(\d+)/(paid|assign)", p)
        if mm and m == "POST":
            oid = int(mm.group(1))
            o = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
            if not o:
                raise ApiError(404, "الطلب غير موجود")
            if o["status"] == "cancelled":
                raise ApiError(409, "الطلب ملغي")
            if mm.group(2) == "paid" and not o["paid"]:
                c.execute("UPDATE orders SET paid=1, updated_at=? WHERE id=?", (now_utc(), oid))
            n = assign_accounts(c, oid)
            c.commit()
            return self.json({"ok": True, "assigned": n})
        # ----- الطلبات -----
        if p == "orders" and m == "GET":
            st = (q.get("status") or [""])[0]
            s_q = txt((q.get("q") or [""])[0], 60)
            lim = min(int((q.get("limit") or ["60"])[0]), 200)
            off = max(int((q.get("offset") or ["0"])[0]), 0)
            wh, ar = [], []
            if st in STATUSES:
                wh.append("status=?"); ar.append(st)
            if s_q:
                wh.append("(order_no LIKE ? OR email LIKE ? OR name LIKE ? OR contact LIKE ?)")
                ar += ["%" + s_q + "%"] * 4
            w = (" WHERE " + " AND ".join(wh)) if wh else ""
            rows = [dict(r) for r in c.execute("SELECT * FROM orders%s ORDER BY id DESC LIMIT ? OFFSET ?" % w, ar + [lim, off])]
            for r in rows:
                r["created_local"] = utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M")
                r["items_summary"] = " ، ".join("%s×%d" % (i["name_ar"], i["qty"]) for i in c.execute("SELECT name_ar,qty FROM order_items WHERE order_id=?", (r["id"],)))
                r.pop("token", None)
            return self.json({"orders": rows, "total": c.execute("SELECT COUNT(*) FROM orders%s" % w, ar).fetchone()[0]})
        mm = re.fullmatch(r"orders/(\d+)(/resend)?", p)
        if mm:
            oid = int(mm.group(1))
            o = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
            if not o:
                raise ApiError(404, "الطلب غير موجود")
            if mm.group(2) and m == "POST":
                c.execute("UPDATE orders SET email_status='pending' WHERE id=?", (oid,))
                c.commit()
                deliver_invoice(oid)
                st = c.execute("SELECT email_status FROM orders WHERE id=?", (oid,)).fetchone()[0]
                err = c.execute("SELECT error FROM outbox WHERE order_id=? ORDER BY id DESC LIMIT 1", (oid,)).fetchone()
                return self.json({"status": st, "error": err[0] if err else None})
            if m == "GET":
                d = dict(o)
                d["created_local"] = utc_to_kw(o["created_at"]).strftime("%Y-%m-%d %H:%M")
                d["items"] = [dict(r) for r in c.execute("SELECT * FROM order_items WHERE order_id=?", (oid,))]
                d["invoice_url"] = "/invoice/%s?t=%s&lang=%s" % (o["order_no"], o["token"], o["lang"])
                d["outbox"] = [dict(r) for r in c.execute("SELECT status,error,created_at FROM outbox WHERE order_id=? ORDER BY id DESC LIMIT 5", (oid,))]
                o2 = dict(o); o2["paid"] = 1; o2["status"] = o["status"] if o["status"] != "cancelled" else "new"
                d["delivery"] = delivery_payload(c, o2)
                d.pop("token", None)
                return self.json(d)
            if m == "PUT":
                b = self.jbody()
                if "admin_notes" in b:
                    c.execute("UPDATE orders SET admin_notes=? WHERE id=?", (txt(b["admin_notes"], 1000), oid))
                if "delivery_text" in b:
                    c.execute("UPDATE orders SET delivery_text=? WHERE id=?", (txt(b["delivery_text"], 2000), oid))
                if "delivery_note" in b:
                    c.execute("UPDATE orders SET delivery_note=? WHERE id=?", (txt(b["delivery_note"], 1000), oid))
                if "delivery_dur" in b:
                    dd = str(b["delivery_dur"] or "")
                    if dd and dd not in CODE_DURS:
                        raise ApiError(400, "مدة غير صحيحة")
                    c.execute("UPDATE orders SET delivery_dur=? WHERE id=?", (dd, oid))
                if "status" in b:
                    new = b["status"]
                    if new not in STATUSES:
                        raise ApiError(400, "حالة غير صحيحة")
                    self.change_status(c, o, new)
                c.execute("UPDATE orders SET updated_at=? WHERE id=?", (now_utc(), oid))
                c.commit()
                return self.json({"ok": True})
            if m == "DELETE":
                if o["status"] != "cancelled":
                    raise ApiError(409, "يمكن حذف الطلبات الملغاة فقط")
                c.execute("DELETE FROM order_items WHERE order_id=?", (oid,))
                c.execute("DELETE FROM outbox WHERE order_id=?", (oid,))
                c.execute("DELETE FROM orders WHERE id=?", (oid,))
                c.commit()
                return self.json({"ok": True})
        # ----- العملاء -----
        if p == "customers" and m == "GET":
            s_q = txt((q.get("q") or [""])[0], 60)
            rows = c.execute("""SELECT cu.*, COUNT(o.id) orders, COALESCE(SUM(CASE WHEN o.status<>'cancelled' THEN o.total_usd END),0) spent_usd,
                COALESCE(SUM(CASE WHEN o.status<>'cancelled' THEN o.total_kwd END),0) spent_kwd, MAX(o.created_at) last_order
                FROM customers cu LEFT JOIN orders o ON o.customer_id=cu.id
                WHERE (?='' OR cu.email LIKE ? OR cu.name LIKE ? OR cu.contact LIKE ?)
                GROUP BY cu.id ORDER BY last_order DESC, cu.id DESC LIMIT 300""", (s_q, "%" + s_q + "%", "%" + s_q + "%", "%" + s_q + "%")).fetchall()
            return self.json([dict(r) for r in rows])
        mm = re.fullmatch(r"customers/(\d+)", p)
        if mm and m == "GET":
            cu = c.execute("SELECT * FROM customers WHERE id=?", (int(mm.group(1)),)).fetchone()
            if not cu:
                raise ApiError(404, "العميل غير موجود")
            os_ = []
            for o in c.execute("SELECT * FROM orders WHERE customer_id=? ORDER BY id DESC", (cu["id"],)):
                d = dict(o); d.pop("token", None)
                d["created_local"] = utc_to_kw(o["created_at"]).strftime("%Y-%m-%d %H:%M")
                d["items_summary"] = " ، ".join("%s×%d" % (i["name_ar"], i["qty"]) for i in c.execute("SELECT name_ar,qty FROM order_items WHERE order_id=?", (o["id"],)))
                os_.append(d)
            return self.json(dict(cu, orders=os_))
        # ----- الطلبات الخاصة -----
        if p == "requests" and m == "GET":
            return self.json([dict(r) for r in c.execute("SELECT * FROM custom_requests ORDER BY id DESC LIMIT 300")])
        mm = re.fullmatch(r"requests/(\d+)", p)
        if mm:
            rid = int(mm.group(1))
            if m == "PUT":
                b = self.jbody()
                def money_(x):
                    try:
                        n = float(str(x).replace(",", ".").strip())
                    except ValueError:
                        raise ApiError(400, "أدخل أرقاماً صحيحة للسعر والتكلفة")
                    if n < 0 or n > 10_000_000:
                        raise ApiError(400, "قيمة غير صحيحة")
                    return round(n, 3)
                if b.get("status") == "completed" or ("sale" in b and "cost" in b):
                    cur_ = "USD" if b.get("cur") == "USD" else "KWD"
                    c.execute("UPDATE custom_requests SET sale=?, cost=?, cur=? WHERE id=?", (money_(b.get("sale")), money_(b.get("cost")), cur_, rid))
                if "status" in b:
                    if b["status"] not in ("new", "replied", "closed", "completed"):
                        raise ApiError(400, "حالة غير صحيحة")
                    if b["status"] == "completed":
                        c.execute("UPDATE custom_requests SET done_at=COALESCE(done_at,?) WHERE id=?", (now_utc(), rid))
                    c.execute("UPDATE custom_requests SET status=? WHERE id=?", (b["status"], rid))
                if "admin_notes" in b:
                    c.execute("UPDATE custom_requests SET admin_notes=? WHERE id=?", (txt(b["admin_notes"], 1000), rid))
                c.commit()
                return self.json({"ok": True})
            if m == "DELETE":
                c.execute("DELETE FROM custom_requests WHERE id=?", (rid,))
                c.commit()
                return self.json({"ok": True})
        # ----- الإحصائيات والنسخ -----
        if p == "stats" and m == "GET":
            inc = "all" if (q.get("include") or [""])[0] == "all" else "completed"
            return self.json(compute_stats(c, inc))
        if p == "backups":
            if m == "GET":
                return self.json(list_backups())
            if m == "POST":
                return self.json({"ok": True, "name": create_backup("manual")})
        mm = re.fullmatch(r"backups/([a-z]+-\d{8}-\d{6}\.zip)", p)
        if mm and m == "GET":
            fp = os.path.join(BACKUPS, mm.group(1))
            if not os.path.isfile(fp):
                raise ApiError(404, "غير موجود")
            with open(fp, "rb") as f:
                data = f.read()
            return self.send_bytes(200, data, "application/zip", {"Content-Disposition": 'attachment; filename="xstor8-%s"' % mm.group(1), "Cache-Control": "no-store"})
        if p == "export/orders.csv" and m == "GET":
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow(["order_no", "date", "status", "name", "email", "contact", "currency", "subtotal_usd", "discount_usd", "total_usd", "total_kwd", "coupon", "items"])
            for o in c.execute("SELECT * FROM orders ORDER BY id"):
                its = " | ".join("%s (%s) x%d" % (i["name_ar"], i["label_ar"], i["qty"]) for i in c.execute("SELECT * FROM order_items WHERE order_id=?", (o["id"],)))
                esc = lambda v: ("'" + v) if isinstance(v, str) and v[:1] in "=+-@" else v
                w.writerow([o["order_no"], utc_to_kw(o["created_at"]).strftime("%Y-%m-%d %H:%M"), o["status"], esc(o["name"]), esc(o["email"]), esc(o["contact"]),
                            o["currency"], o["subtotal_usd"], o["discount_usd"], o["total_usd"], o["total_kwd"], o["coupon_code"] or "", esc(its)])
            return self.send_bytes(200, ("﻿" + buf.getvalue()).encode("utf-8"), "text/csv; charset=utf-8",
                                   {"Content-Disposition": 'attachment; filename="xstor8-orders.csv"', "Cache-Control": "no-store"})
        raise ApiError(404, "غير موجود")

    # ----- منطق المنتجات -----
    def admin_products(self, c):
        s = get_settings(c); rate = get_rate(s)
        opts = {}
        for o in c.execute("SELECT * FROM options ORDER BY sort,id"):
            opts.setdefault(o["product_id"], []).append(dict(o))
        out = []
        for p in c.execute("SELECT * FROM products ORDER BY section_id, sort, id"):
            d = dict(p)
            d["images"] = json.loads(p["images"] or "[]")
            d["options"] = opts.get(p["id"], [])
            out.append(d)
        return {"products": out, "rate": rate}

    def save_product(self, c, pid, b):
        warnings = []
        if pid is None:
            if not txt(b.get("name_ar"), 120):
                raise ApiError(400, "اسم المنتج مطلوب")
            if not c.execute("SELECT 1 FROM sections WHERE id=?", (b.get("section_id"),)).fetchone():
                raise ApiError(400, "اختر القسم")
            t = now_utc()
            pid = c.execute("INSERT INTO products(section_id,name_ar,created_at,updated_at) VALUES(?,?,?,?)", (b["section_id"], txt(b["name_ar"], 120), t, t)).lastrowid
        if "section_id" in b:
            if not c.execute("SELECT 1 FROM sections WHERE id=?", (b["section_id"],)).fetchone():
                raise ApiError(400, "القسم غير صحيح")
            c.execute("UPDATE products SET section_id=? WHERE id=?", (b["section_id"], pid))
        for k, n in (("name_ar", 120), ("name_en", 120), ("desc_ar", 3000), ("desc_en", 3000), ("notice_ar", 800), ("notice_en", 800), ("badge", 30)):
            if k in b:
                if k == "name_ar" and not txt(b[k], n):
                    raise ApiError(400, "اسم المنتج مطلوب")
                c.execute("UPDATE products SET %s=? WHERE id=?" % k, (txt(b[k], n) if k not in ("desc_ar", "desc_en") else str(b[k] or "").strip()[:n], pid))
        if "status" in b:
            c.execute("UPDATE products SET status=? WHERE id=?", ("sold" if b["status"] == "sold" else "available", pid))
        if "visible" in b:
            c.execute("UPDATE products SET visible=? WHERE id=?", (flag(b["visible"]), pid))
        if "sort" in b:
            c.execute("UPDATE products SET sort=? WHERE id=?", (int(num(b["sort"], "الترتيب", -100000, 100000) or 0), pid))
        if "images" in b:
            imgs = b["images"] if isinstance(b["images"], list) else []
            imgs = [i for i in imgs if isinstance(i, str) and (IMG_RE.match(i) or i in KNOWN_STATIC_IMGS)][:8]
            c.execute("UPDATE products SET images=? WHERE id=?", (json.dumps(imgs), pid))
        if "options" in b and isinstance(b["options"], list):
            keep = []
            for j, o in enumerate(b["options"][:20]):
                lar = txt(o.get("label_ar"), 60)
                if not lar:
                    raise ApiError(400, "اسم الخيار/المدة مطلوب")
                vals = dict(
                    label_ar=lar, label_en=txt(o.get("label_en"), 60),
                    price_usd=num(o.get("price_usd"), "السعر بالدولار"), price_kwd=num(o.get("price_kwd"), "السعر بالدينار"),
                    old_price_usd=num(o.get("old_price_usd"), "السعر القديم"), old_price_kwd=num(o.get("old_price_kwd"), "السعر القديم"),
                    cost_usd=num(o.get("cost_usd"), "التكلفة"),
                    stock=(None if o.get("stock") in (None, "") else int(num(o.get("stock"), "المخزون", 0, 1000000))),
                    sale_percent=num(o.get("sale_percent"), "نسبة الخصم", 0, 95) or None,
                    sale_start=norm_dt(o.get("sale_start")), sale_end=norm_dt(o.get("sale_end")),
                    visible=flag(o.get("visible", 1)), sort=j)
                if vals["visible"] and vals["price_usd"] is None and vals["price_kwd"] is None:
                    vals["visible"] = 0
                    warnings.append("الخيار «%s» بقي مخفياً لأنه بلا سعر" % lar)
                oid = o.get("id")
                if oid and c.execute("SELECT 1 FROM options WHERE id=? AND product_id=?", (oid, pid)).fetchone():
                    c.execute("UPDATE options SET " + ",".join("%s=?" % k for k in vals) + " WHERE id=?", list(vals.values()) + [oid])
                    keep.append(int(oid))
                else:
                    cur = c.execute("INSERT INTO options(product_id," + ",".join(vals) + ") VALUES(?," + ",".join("?" * len(vals)) + ")", [pid] + list(vals.values()))
                    keep.append(cur.lastrowid)
            if keep:
                c.execute("DELETE FROM options WHERE product_id=? AND id NOT IN (%s)" % ",".join("?" * len(keep)), [pid] + keep)
            else:
                c.execute("DELETE FROM options WHERE product_id=?", (pid,))
        c.execute("UPDATE products SET updated_at=? WHERE id=?", (now_utc(), pid))
        c.commit()
        return {"ok": True, "id": pid, "warnings": warnings}

    def save_coupon(self, c, cid, b):
        code = re.sub(r"[^A-Za-z0-9_\-]", "", txt(b.get("code"), 30)).upper()
        if len(code) < 3:
            raise ApiError(400, "كود الكوبون يجب أن يكون 3 أحرف/أرقام على الأقل (إنجليزي)")
        typ = "fixed" if b.get("type") == "fixed" else "percent"
        val = num(b.get("value"), "قيمة الخصم", 0.01, 100000)
        if val is None:
            raise ApiError(400, "أدخل قيمة الخصم")
        if typ == "percent" and val > 100:
            raise ApiError(400, "النسبة لا تزيد عن 100")
        st, en = norm_dt(b.get("start_at")), norm_dt(b.get("end_at"))
        if st and en and en < st:
            raise ApiError(400, "نهاية الكوبون قبل بدايته")
        mu = None if b.get("max_uses") in (None, "") else int(num(b.get("max_uses"), "الحد الأقصى للاستخدام", 1, 1000000))
        f = (code, typ, val, num(b.get("value_kwd"), "قيمة الخصم بالدينار") if typ == "fixed" else None, num(b.get("min_total_usd"), "الحد الأدنى") or 0, mu, st, en, flag(b.get("active", 1)), txt(b.get("note"), 200))
        try:
            if cid:
                c.execute("UPDATE coupons SET code=?,type=?,value=?,value_kwd=?,min_total_usd=?,max_uses=?,start_at=?,end_at=?,active=?,note=? WHERE id=?", f + (cid,))
            else:
                cid = c.execute("INSERT INTO coupons(code,type,value,value_kwd,min_total_usd,max_uses,start_at,end_at,active,note) VALUES(?,?,?,?,?,?,?,?,?,?)", f).lastrowid
            c.commit()
        except sqlite3.IntegrityError:
            raise ApiError(409, "هذا الكود مستخدم مسبقاً")
        return {"ok": True, "id": cid}

    def _save_custom_cfg(self, c, sid, b):
        if "fields" in b:
            c.execute("UPDATE sections SET fields=? WHERE id=?", (json.dumps(clean_fields(b["fields"]), ensure_ascii=False), sid))
        if "budget_on" in b:
            c.execute("UPDATE sections SET budget_on=? WHERE id=?", (flag(b["budget_on"]), sid))
        if "budget_min" in b:
            c.execute("UPDATE sections SET budget_min=? WHERE id=?", (opt_money(b["budget_min"]), sid))
        if "budget_max" in b:
            c.execute("UPDATE sections SET budget_max=? WHERE id=?", (opt_money(b["budget_max"]), sid))

    def change_status(self, c, o, new):
        old = o["status"]
        if new == old:
            return
        items = c.execute("SELECT option_id,qty FROM order_items WHERE order_id=?", (o["id"],)).fetchall()
        if new == "cancelled" and not o["stock_restored"]:
            for i in items:
                c.execute("UPDATE options SET stock=stock+? WHERE id=? AND stock IS NOT NULL", (i["qty"], i["option_id"]))
            if o["coupon_code"]:
                c.execute("UPDATE coupons SET used=MAX(used-1,0) WHERE code=?", (o["coupon_code"],))
            c.execute("UPDATE orders SET stock_restored=1 WHERE id=?", (o["id"],))
            if o["paid"] and o["pay_method"] == "wallet" and not o["refunded"] and o["member_id"]:
                c.execute("UPDATE members SET balance_kwd=ROUND(COALESCE(balance_kwd,0)+?,3) WHERE id=?", (o["total_kwd"], o["member_id"]))
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (o["member_id"], o["total_kwd"], "استرجاع الطلب " + o["order_no"], now_utc()))
                c.execute("UPDATE orders SET refunded=1 WHERE id=?", (o["id"],))
        elif old == "cancelled" and o["stock_restored"]:
            for i in items:
                r = c.execute("SELECT stock FROM options WHERE id=?", (i["option_id"],)).fetchone()
                if r and r["stock"] is not None and r["stock"] < i["qty"]:
                    raise ApiError(409, "لا يمكن إعادة تفعيل الطلب: المخزون غير كافٍ")
            if o["refunded"] and o["member_id"]:
                mb = c.execute("SELECT balance_kwd FROM members WHERE id=?", (o["member_id"],)).fetchone()
                if not mb or float(mb["balance_kwd"] or 0) + 1e-9 < float(o["total_kwd"]):
                    raise ApiError(409, "لا يمكن إعادة تفعيل الطلب: رصيد الزبون لا يكفي لإعادة الخصم")
                c.execute("UPDATE members SET balance_kwd=ROUND(COALESCE(balance_kwd,0)-?,3) WHERE id=?", (o["total_kwd"], o["member_id"]))
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (o["member_id"], -o["total_kwd"], "إعادة تفعيل الطلب " + o["order_no"], now_utc()))
                c.execute("UPDATE orders SET refunded=0 WHERE id=?", (o["id"],))
            for i in items:
                c.execute("UPDATE options SET stock=stock-? WHERE id=? AND stock IS NOT NULL", (i["qty"], i["option_id"]))
            if o["coupon_code"]:
                c.execute("UPDATE coupons SET used=used+1 WHERE code=?", (o["coupon_code"],))
            c.execute("UPDATE orders SET stock_restored=0 WHERE id=?", (o["id"],))
        if new == "completed" and not o["paid"]:
            c.execute("UPDATE orders SET paid=1 WHERE id=?", (o["id"],))
            assign_accounts(c, o["id"])
        c.execute("UPDATE orders SET status=? WHERE id=?", (new, o["id"]))


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 256
    _busy = 0
    _busy_lock = threading.Lock()
    MAX_BUSY = int(os.environ.get("MAX_CONNECTIONS", "600"))

    def process_request(self, request, client_address):
        with self._busy_lock:
            if self._busy >= self.MAX_BUSY:
                try:
                    request.sendall(b"HTTP/1.1 503 Service Unavailable\r\nRetry-After: 3\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                except OSError:
                    pass
                return self.shutdown_request(request)
            self._busy += 1
        super().process_request(request, client_address)

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            with self._busy_lock:
                self._busy -= 1


def main():
    import signal
    init_db()
    threading.Thread(target=backup_loop, daemon=True).start()
    srv = Server((HOST, PORT), Handler)

    def _stop(*_):
        threading.Thread(target=srv.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _stop)
    print("Xsto.r8 store running on http://%s:%d   (admin: /admin)   data: %s" % ("localhost" if HOST == "0.0.0.0" else HOST, PORT, DATA), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
