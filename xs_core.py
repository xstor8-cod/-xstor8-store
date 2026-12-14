# -*- coding: utf-8 -*-
"""Xsto.r8 — الأساسيات: الإعدادات والمتغيرات وأدوات عامة وحماية المعدّل/الحظر والنصوص الافتراضية."""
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
            if ip not in _ban:
                alert_attack("ban", ip, "عدد المخالفات: %d خلال 10 دقائق" % c)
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


# ───────────────────────── تنبيه بريدي عند رصد هجوم ─────────────────────────
_alert_last = {}
_alert_lock = threading.Lock()


def alert_attack(kind, ip, detail=""):
    """يرسل بريداً للإدارة عند رصد نشاط هجومي (بحد أقصى مرة كل 15 دقيقة لكل نوع، لمنع إغراق البريد أثناء هجوم مستمر)."""
    now = time.time()
    with _alert_lock:
        if now - _alert_last.get(kind, 0) < 900:
            return
        _alert_last[kind] = now

    def _send():
        try:
            import xs_db, xs_mail
            c = xs_db.db()
            try:
                s = get_settings(c)
            finally:
                c.close()
            labels = {
                "scan": "فحص/مسح آلي مريب للموقع",
                "ban": "تم حظر عنوان IP تلقائياً (محاولات متكررة)",
                "admin_brute": "محاولات دخول فاشلة متكررة على لوحة الإدارة",
                "member_brute": "محاولات دخول فاشلة متكررة على حساب عميل",
            }
            subject = "⚠️ تنبيه أمني — " + labels.get(kind, kind)
            body = ("تم رصد نشاط مريب على متجرك.\n\nالنوع: %s\nعنوان IP: %s\n%s\nالوقت (UTC): %s\n\n"
                    "هذه رسالة تلقائية من نظام الحماية ولا تحتاج رداً.") % (
                labels.get(kind, kind), ip, detail, datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"))
            xs_mail.notify_admin_mail(s, subject, body)
        except Exception:
            pass
    threading.Thread(target=_send, daemon=True).start()


_UA_OS = (
    ("iPhone", re.compile(r"iPhone")),
    ("iPad", re.compile(r"iPad")),
    ("Android", re.compile(r"Android")),
    ("Mac", re.compile(r"Macintosh")),
    ("Windows", re.compile(r"Windows")),
    ("Linux", re.compile(r"Linux")),
)
_UA_BROWSER = (
    ("Edge", re.compile(r"Edg/")),
    ("Opera", re.compile(r"OPR/")),
    ("Chrome", re.compile(r"Chrome/")),
    ("Firefox", re.compile(r"Firefox/")),
    ("Safari", re.compile(r"Safari/")),
)

def parse_device(ua):
    """يحوّل نص الـ User-Agent إلى تسمية مفهومة مثل «iPhone — Safari»، بدون أي تخزين لبيانات حساسة."""
    ua = ua or ""
    if not ua.strip():
        return "غير معروف"
    osn = next((n for n, rx in _UA_OS if rx.search(ua)), "جهاز غير معروف")
    br = next((n for n, rx in _UA_BROWSER if rx.search(ua)), "متصفح غير معروف")
    if osn == "Mac" and br == "متصفح غير معروف":
        br = "Safari"
    return "%s — %s" % (osn, br)

def log_login_attempt(c, kind, username, ip, ua, success):
    """يسجّل محاولة دخول (نجاح أو فشل) بدون أي حفظ لكلمة المرور نفسها: الاسم/الإيميل المُدخَل، IP، نوع الجهاز، والنتيجة فقط."""
    try:
        c.execute("INSERT INTO login_attempts(kind,username,ip,device,ua,success,created_at) VALUES(?,?,?,?,?,?,?)",
                  (kind, (username or "")[:120], ip or "", parse_device(ua), (ua or "")[:200], 1 if success else 0, now_utc()))
        c.commit()
    except Exception:
        pass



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
    "auction_require_wallet": "1", "entry_mode": "login", "terms_ar": TERMS_AR, "terms_en": TERMS_EN, "terms_version": "1",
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
