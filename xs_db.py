# -*- coding: utf-8 -*-
"""Xsto.r8 — قاعدة البيانات: المخطط والترحيلات والاتصال."""
from xs_core import *  # noqa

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
CREATE TABLE IF NOT EXISTS login_attempts(
  id INTEGER PRIMARY KEY, kind TEXT, username TEXT, ip TEXT, device TEXT, ua TEXT DEFAULT '',
  success INTEGER DEFAULT 0, created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_orders_created ON orders(created_at);
CREATE INDEX IF NOT EXISTS ix_login_created ON login_attempts(created_at);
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
    from xs_member import AUC_SCHEMA, ensure_terms_auction  # استيراد متأخر لتفادي الدائرية (مخطط المزادات يعيش مع منطقه)
    from xs_vendor import VEND_SCHEMA  # استيراد متأخر لتفادي الدائرية (مخطط الموردين يعيش مع منطقه)
    c = db()
    c.executescript(SCHEMA)
    c.executescript(AUC_SCHEMA)
    c.executescript(VEND_SCHEMA)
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
    mcols2 = [r[1] for r in c.execute("PRAGMA table_info(members)")]
    for col, ddl in (("is_reseller", "INTEGER DEFAULT 0"), ("reseller_balance_kwd", "REAL DEFAULT 0")):
        if col not in mcols2:
            c.execute("ALTER TABLE members ADD COLUMN %s %s" % (col, ddl))
    ocols2 = [r[1] for r in c.execute("PRAGMA table_info(options)")]
    for col, ddl in (("reseller_price_usd", "REAL"), ("reseller_price_kwd", "REAL")):
        if col not in ocols2:
            c.execute("ALTER TABLE options ADD COLUMN %s %s" % (col, ddl))
    if "kind" not in [r[1] for r in c.execute("PRAGMA table_info(wallet_tx)")]:
        c.execute("ALTER TABLE wallet_tx ADD COLUMN kind TEXT DEFAULT 'wallet'")
    if "vendor_id" not in [r[1] for r in c.execute("PRAGMA table_info(orders)")]:
        c.execute("ALTER TABLE orders ADD COLUMN vendor_id INTEGER DEFAULT 0")
    if "balance_frozen" not in [r[1] for r in c.execute("PRAGMA table_info(vendors)")]:
        c.execute("ALTER TABLE vendors ADD COLUMN balance_frozen INTEGER DEFAULT 0")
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
