# -*- coding: utf-8 -*-
"""Xsto.r8 — الأعضاء والمحفظة والرتب والتسليم والمزادات."""
from xs_ops import *  # noqa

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
CREATE TABLE IF NOT EXISTS custom_payments(
  id INTEGER PRIMARY KEY, member_id INTEGER, amount_kwd REAL, purpose TEXT DEFAULT '',
  status TEXT DEFAULT 'pending', admin_note TEXT DEFAULT '', reviewed_by TEXT DEFAULT '',
  created_at TEXT, reviewed_at TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_cpay_member ON custom_payments(member_id);
CREATE INDEX IF NOT EXISTS ix_cpay_status ON custom_payments(status);
"""

# دفع مبلغ مخصص لشي معيّن (طلب خاص/خدمة) — منفصل تماماً عن رصيد المحفظة
# (لا يضيف أي رصيد، ولا يخصم منه؛ مجرد طلب دفع يراجعه الأدمن يدوياً).
CPAY_MIN_KWD = 1
CPAY_MAX_KWD = 1000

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
    email_addr, html_body, text_body = r["email"], code_mail(lang, code, nm, link, reset, purpose, copy_link), \
        "%s: %s (valid 15 minutes)" % ({"reset": "Reset code", "login": "Sign-in code"}.get(purpose, "Verification code"), code)

    # الإرسال الفعلي عبر SMTP يأخذ ثوانٍ (اتصال شبكي)؛ تنفيذه هنا مباشرة
    # كان يجمّد رد الطلب الحالي حتى ينتهي، فيبطّئ الموقع عند الزحمة. نرسله
    # بالخلفية في خيط منفصل بدون تعليق استجابة تسجيل الدخول/التسجيل.
    def _bg_send_code():
        try:
            st, err = send_mail(s, email_addr, subj, html_body, text_body)
            if st != "sent":
                print("[verify-mail]", email_addr, st, err)
        except Exception:
            traceback.print_exc()

    threading.Thread(target=_bg_send_code, daemon=True).start()
    return "queued"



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
                alert_attack("member_brute", ip, "البريد المُستهدَف: %s" % email)
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة", "Too many attempts. Wait 15 minutes")
            ua = self.headers.get("User-Agent", "")
            c = db()
            try:
                a = c.execute("SELECT * FROM members WHERE email=?", (email,)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), a["salt"] if a else "00" * 16)
                if not a or not hmac.compare_digest(h, a["pw_hash"]):
                    rate_hit(key)
                    log_login_attempt(c, "member", email, ip, ua, False)
                    raise ApiError(401, "البريد أو كلمة المرور غير صحيحة", "Wrong email or password")
                log_login_attempt(c, "member", email, ip, ua, True)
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
        # ----- دفع مبلغ مخصص لشي معيّن (طلب خاص/خدمة) — منفصل تماماً عن رصيد المحفظة -----
        if path == "/api/member/custom-payment" and m == "POST":
            me = self.member(required=True)
            if not rate_peek("cp:%s" % me["id"], 10, 3600) or not rate_peek("cpip:" + ip, 20, 3600):
                raise ApiError(429, "محاولات كثيرة، حاول بعد قليل", "Too many attempts, try again shortly")
            b = self.jbody()
            amt = num(b.get("amount"), "المبلغ", CPAY_MIN_KWD, CPAY_MAX_KWD)
            purpose = txt(b.get("purpose"), 200)
            if len(purpose.strip()) < 2:
                raise ApiError(400, "اكتب وصفاً مختصراً لما تدفع مقابله", "Describe what this payment is for")
            c = db()
            try:
                cur = c.execute("INSERT INTO custom_payments(member_id,amount_kwd,purpose,created_at) VALUES(?,?,?,?)",
                                 (me["id"], r3(amt), purpose, now_utc()))
                c.commit()
                return self.json({"ok": True, "id": cur.lastrowid, "amount": r3(amt), "status": "pending"})
            finally:
                c.close()
        if path == "/api/member/custom-payments" and m == "GET":
            me = self.member(required=True)
            c = db()
            try:
                rows = [dict(id=r["id"], amount=r3(r["amount_kwd"]), purpose=r["purpose"], status=r["status"],
                             admin_note=r["admin_note"], created_at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M"))
                        for r in c.execute("SELECT * FROM custom_payments WHERE member_id=? ORDER BY id DESC LIMIT 50", (me["id"],))]
                return self.json({"payments": rows})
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
        # ----- طلبات دفع مبلغ مخصص لشي معيّن (منفصلة تماماً عن رصيد المحفظة — لا تُضيف أي رصيد) -----
        if p == "payments" and m == "GET":
            st = (q.get("status") or [""])[0]
            s_q = txt((q.get("q") or [""])[0], 60)
            wh, ar = [], []
            if st in ("pending", "paid", "rejected"):
                wh.append("t.status=?"); ar.append(st)
            if s_q:
                wh.append("(mm.email LIKE ? OR mm.name LIKE ?)")
                ar += ["%" + s_q + "%"] * 2
            w = (" WHERE " + " AND ".join(wh)) if wh else ""
            rows = [dict(r) for r in c.execute(
                """SELECT t.id,t.amount_kwd,t.purpose,t.status,t.admin_note,t.reviewed_by,t.created_at,t.reviewed_at,
                          mm.id AS member_id, mm.name AS member_name, mm.email AS member_email
                   FROM custom_payments t JOIN members mm ON mm.id=t.member_id%s ORDER BY t.id DESC LIMIT 200""" % w, ar)]
            for r in rows:
                r["created_local"] = utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M")
                r["reviewed_local"] = utc_to_kw(r["reviewed_at"]).strftime("%Y-%m-%d %H:%M") if r["reviewed_at"] else ""
            return self.json({"payments": rows})
        mm = re.fullmatch(r"payments/(\d+)/(mark_paid|reject)", p)
        if mm and m == "POST":
            tid, action = int(mm.group(1)), mm.group(2)
            t = c.execute("SELECT * FROM custom_payments WHERE id=?", (tid,)).fetchone()
            if not t:
                raise ApiError(404, "الطلب غير موجود")
            if t["status"] != "pending":
                raise ApiError(409, "تمت مراجعة هذا الطلب مسبقاً")
            b = self.jbody()
            # ملاحظة: هذا يسجّل فقط أن الدفع استُلم لهذا الغرض المحدد؛ لا يضيف أو يخصم أي رصيد بالمحفظة إطلاقاً.
            if action == "mark_paid":
                c.execute("UPDATE custom_payments SET status='paid', reviewed_by=?, reviewed_at=? WHERE id=?", (me["username"], now_utc(), tid))
            else:
                c.execute("UPDATE custom_payments SET status='rejected', admin_note=?, reviewed_by=?, reviewed_at=? WHERE id=?",
                          (txt(b.get("reason"), 200), me["username"], now_utc(), tid))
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
