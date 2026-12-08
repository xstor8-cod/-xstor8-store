# -*- coding: utf-8 -*-
"""Xsto.r8 — النسخ الاحتياطي والإحصائيات والصور وحماية ضد النسخ."""
from xs_mail import *  # noqa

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
