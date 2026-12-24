# -*- coding: utf-8 -*-
"""Xsto.r8 — بوابة الموردين (الباعة الرسميين) — حسابات مستقلة تماماً عن الأعضاء والإدارة."""
from xs_member import *  # noqa

# ───────────────────────── مخطط الموردين ─────────────────────────
VEND_SCHEMA = """
CREATE TABLE IF NOT EXISTS vendor_ranks(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, sort INTEGER DEFAULT 0, created_at TEXT);
CREATE TABLE IF NOT EXISTS vendors(
  id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE COLLATE NOCASE, pw_hash TEXT, salt TEXT,
  name TEXT DEFAULT '', contact TEXT DEFAULT '', rank_id INTEGER, balance_kwd REAL DEFAULT 0,
  banned INTEGER DEFAULT 0, balance_frozen INTEGER DEFAULT 0, must_change INTEGER DEFAULT 1, created_at TEXT);
CREATE TABLE IF NOT EXISTS vendor_sessions(token_hash TEXT PRIMARY KEY, vendor_id INTEGER, expires INTEGER);
CREATE TABLE IF NOT EXISTS vendor_tx(
  id INTEGER PRIMARY KEY AUTOINCREMENT, vendor_id INTEGER, amount_kwd REAL, note TEXT DEFAULT '', created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_vtx_vendor ON vendor_tx(vendor_id);
CREATE TABLE IF NOT EXISTS vendor_prices(
  id INTEGER PRIMARY KEY AUTOINCREMENT, rank_id INTEGER NOT NULL, option_id INTEGER NOT NULL,
  price_usd REAL, price_kwd REAL, UNIQUE(rank_id, option_id));
CREATE INDEX IF NOT EXISTS ix_vprice_rank ON vendor_prices(rank_id);
CREATE INDEX IF NOT EXISTS ix_vprice_opt ON vendor_prices(option_id);
CREATE TABLE IF NOT EXISTS vendor_requests(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT DEFAULT '', contact TEXT DEFAULT '', note TEXT DEFAULT '',
  status TEXT DEFAULT 'pending', admin_note TEXT DEFAULT '', created_at TEXT, reviewed_at TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_vreq_status ON vendor_requests(status);
"""


def vendor_rank_map(c, rank_id):
    """{option_id: (price_usd, price_kwd)} للرتبة المحددة."""
    return {r["option_id"]: (r["price_usd"], r["price_kwd"])
            for r in c.execute("SELECT option_id,price_usd,price_kwd FROM vendor_prices WHERE rank_id=?", (rank_id,))}


def vendor_unit_price(o, rate, nowl, vmap):
    base = price_info(o, rate, nowl)
    if not base:
        return None
    vp = vmap.get(o["id"])
    if vp:
        vu, vk = vp
        if vu is not None or vk is not None:
            u = vu if vu is not None else r2(vk / rate)
            k = vk if vk is not None else r3(vu * rate)
            out = dict(base)
            out.update(price_usd=r2(u), price_kwd=r3(k), old_usd=base["price_usd"], old_kwd=base["price_kwd"],
                       on_sale=False, percent=None, vendor_price=True)
            return out
    return base


def vendor_store_payload(c, rank_id):
    pl = store_payload(c)
    vmap = vendor_rank_map(c, rank_id)
    s = get_settings(c); rate = get_rate(s); nowl = now_local()
    for p in pl["products"]:
        for o in p.get("options", []):
            raw = c.execute("SELECT * FROM options WHERE id=?", (o["id"],)).fetchone()
            if not raw:
                continue
            pi = vendor_unit_price(raw, rate, nowl, vmap)
            if pi:
                o.update(pi)
    return pl


def vendor_price_cart(c, items, rate, nowl, rank_id):
    vmap = vendor_rank_map(c, rank_id)
    items = items or []
    if not isinstance(items, list) or not items or len(items) > 20:
        raise ApiError(400, "السلة فارغة أو غير صحيحة", "Cart is empty or invalid")
    lines, su, sk = [], 0.0, 0.0
    for it in items:
        oid = int(it.get("option_id") or 0)
        qty = max(1, min(50, int(it.get("qty") or 1)))
        r = c.execute("""SELECT o.*, p.name_ar pn_ar, p.name_en pn_en, p.images pimg, p.id prod_id
                          FROM options o JOIN products p ON p.id=o.product_id WHERE o.id=? AND o.visible=1""", (oid,)).fetchone()
        nm = (r["label_ar"] if r else "") or str(oid)
        if not r:
            raise ApiError(409, "أحد العناصر لم يعد متاحاً", "An item is no longer available")
        pi = vendor_unit_price(r, rate, nowl, vmap)
        if not pi:
            raise ApiError(409, "المنتج غير متاح: " + nm, "Unavailable: " + (r["pn_en"] or nm))
        if r["stock"] is not None and r["stock"] < qty:
            raise ApiError(409, "الكمية غير متوفرة: " + nm, "Out of stock: " + nm)
        imgs = json.loads(r["pimg"] or "[]")
        lines.append(dict(option_id=oid, product_id=r["prod_id"], qty=qty, name_ar=r["pn_ar"], name_en=r["pn_en"],
                          label_ar=r["label_ar"], label_en=r["label_en"], image=(imgs[0] if imgs else ""),
                          unit_usd=pi["price_usd"], unit_kwd=pi["price_kwd"], cost=r["cost_usd"], stock=r["stock"]))
        su += pi["price_usd"] * qty
        sk += pi["price_kwd"] * qty
    return lines, r2(su), r3(sk)


class VendorMixin:
    """مسارات /api/vendor/* (البائع نفسه) + مسارات إدارة الموردين داخل /api/admin/*."""

    # ----- مصادقة البائع -----
    def vendor(self, required=True, csrf=True):
        ck = SimpleCookie(self.headers.get("Cookie", ""))
        tok = ck["xs_vendor"].value if "xs_vendor" in ck else ""
        r = None
        if tok:
            c = db()
            try:
                r = c.execute("""SELECT v.* FROM vendor_sessions s JOIN vendors v ON v.id=s.vendor_id
                                 WHERE s.token_hash=? AND s.expires>? AND v.banned=0""",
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

    def vendor_me_payload(self, c, v):
        rk = c.execute("SELECT name FROM vendor_ranks WHERE id=?", (v["rank_id"],)).fetchone()
        return dict(id=v["id"], username=v["username"], name=v["name"], must_change=bool(v["must_change"]),
                    balance=r3(v["balance_kwd"] or 0), balance_frozen=bool(v["balance_frozen"]), rank=(rk["name"] if rk else ""))

    # ----- مسارات البائع العامة -----
    def api_vendor(self, p, q):
        m, ip = self.command, self.ip()
        if p == "request" and m == "POST":
            if not rate_ok("vreq:" + ip, 5, 3600):
                raise ApiError(429, "محاولات كثيرة، حاول لاحقاً", "Too many attempts, try again later")
            b = self.jbody()
            name, contact, note = txt(b.get("name"), 80), txt(b.get("contact"), 80), txt(b.get("note"), 300)
            if len(name) < 2:
                raise ApiError(400, "أدخل اسمك", "Enter your name")
            if len(contact) < 3:
                raise ApiError(400, "أدخل رقم واتساب أو معرّف للتواصل", "Enter a contact number or handle")
            c = db()
            try:
                c.execute("INSERT INTO vendor_requests(name,contact,note,created_at) VALUES(?,?,?,?)", (name, contact, note, now_utc()))
                c.commit()
                return self.json({"ok": True})
            finally:
                c.close()
        if p == "login" and m == "POST":
            key = "vlogin:" + ip
            if not rate_peek(key, 8, 900):
                raise ApiError(429, "محاولات كثيرة. انتظر قليلاً ثم أعد المحاولة", "Too many attempts, please wait")
            b = self.jbody()
            uname = txt(b.get("username"), 60)
            ua = self.headers.get("User-Agent", "")
            c = db()
            try:
                v = c.execute("SELECT * FROM vendors WHERE username=?", (uname,)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), v["salt"] if v else "00" * 16)
                if not v or v["banned"] or not hmac.compare_digest(h, v["pw_hash"]):
                    rate_hit(key)
                    log_login_attempt(c, "vendor", uname, ip, ua, False)
                    raise ApiError(401, "اسم المستخدم أو كلمة المرور غير صحيحة", "Incorrect username or password")
                log_login_attempt(c, "vendor", uname, ip, ua, True)
                tok = secrets.token_urlsafe(32)
                c.execute("INSERT INTO vendor_sessions(token_hash,vendor_id,expires) VALUES(?,?,?)",
                          (hashlib.sha256(tok.encode()).hexdigest(), v["id"], int(time.time()) + 14 * 86400))
                c.commit()
                ck = "xs_vendor=%s; Path=/; HttpOnly; SameSite=Strict; Max-Age=%d%s" % (tok, 14 * 86400, "; Secure" if self.is_https() else "")
                return self.json({"ok": True, "must_change": bool(v["must_change"]), "username": v["username"]}, 200, {"Set-Cookie": ck})
            finally:
                c.close()
        if p == "logout" and m == "POST":
            ck = SimpleCookie(self.headers.get("Cookie", ""))
            if "xs_vendor" in ck:
                c = db()
                c.execute("DELETE FROM vendor_sessions WHERE token_hash=?", (hashlib.sha256(ck["xs_vendor"].value.encode()).hexdigest(),))
                c.commit(); c.close()
            return self.json({"ok": True}, 200, {"Set-Cookie": "xs_vendor=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"})
        v = self.vendor(required=(p not in ()))
        c = db()
        try:
            if p == "me" and m == "GET":
                return self.json({"vendor": self.vendor_me_payload(c, v)})
            if p == "password" and m == "POST":
                b = self.jbody()
                h, _ = hash_pw(str(b.get("current") or ""), v["salt"])
                if not hmac.compare_digest(h, v["pw_hash"]):
                    raise ApiError(400, "كلمة المرور الحالية غير صحيحة", "Current password is incorrect")
                npw = str(b.get("new") or "")
                if len(npw) < 8:
                    raise ApiError(400, "كلمة المرور الجديدة يجب ألا تقل عن 8 أحرف", "New password must be at least 8 characters")
                nh, ns = hash_pw(npw)
                c.execute("UPDATE vendors SET pw_hash=?,salt=?,must_change=0 WHERE id=?", (nh, ns, v["id"]))
                ck = SimpleCookie(self.headers.get("Cookie", ""))
                if "xs_vendor" in ck:
                    c.execute("DELETE FROM vendor_sessions WHERE vendor_id=? AND token_hash<>?",
                              (v["id"], hashlib.sha256(ck["xs_vendor"].value.encode()).hexdigest()))
                c.commit()
                v2 = c.execute("SELECT * FROM vendors WHERE id=?", (v["id"],)).fetchone()
                return self.json({"ok": True, "vendor": self.vendor_me_payload(c, v2)})
            if p == "store" and m == "GET":
                return self.json(vendor_store_payload(c, v["rank_id"]))
            if p == "orders" and m == "GET":
                rows = [dict(id=o["id"], order_no=o["order_no"], total_kwd=r3(o["total_kwd"]), total_usd=r2(o["total_usd"]),
                             status=o["status"], created_at=utc_to_kw(o["created_at"]).strftime("%Y-%m-%d %H:%M"),
                             invoice_url="/invoice/%s?t=%s&lang=ar" % (o["order_no"], o["token"]))
                        for o in c.execute("SELECT * FROM orders WHERE vendor_id=? ORDER BY id DESC LIMIT 100", (v["id"],))]
                return self.json({"orders": rows})
            if p == "tx" and m == "GET":
                rows = [dict(amount=r3(t["amount_kwd"]), note=t["note"], at=utc_to_kw(t["created_at"]).strftime("%Y-%m-%d %H:%M"))
                        for t in c.execute("SELECT * FROM vendor_tx WHERE vendor_id=? ORDER BY id DESC LIMIT 100", (v["id"],))]
                return self.json({"tx": rows})
            if p == "order" and m == "POST":
                return self.vendor_create_order(c, v, self.jbody())
            raise ApiError(404, "غير موجود", "Not found")
        finally:
            c.close()

    def vendor_create_order(self, c, v, b):
        if not rate_ok("vord:" + str(v["id"]), 20, 3600):
            raise ApiError(429, "تم تجاوز عدد الطلبات المسموح، حاول لاحقاً", "Too many orders, try again later")
        contact = txt(b.get("contact"), 80) or v["contact"] or v["username"]
        name = v["name"] or v["username"]
        email = "vendor%d@xstor8.local" % v["id"]
        c.execute("BEGIN IMMEDIATE")
        try:
            s = get_settings(c); rate = get_rate(s); nl = now_local()
            lines, su, sk = vendor_price_cart(c, b.get("items"), rate, nl, v["rank_id"])
            tu, tk = su, sk
            t = now_utc()
            vrow = c.execute("SELECT balance_kwd, balance_frozen FROM vendors WHERE id=? AND banned=0", (v["id"],)).fetchone()
            if not vrow:
                raise ApiError(403, "الحساب موقوف", "Account suspended")
            if vrow["balance_frozen"]:
                raise ApiError(403, "رصيدك مجمّد مؤقتاً من الإدارة، تواصل معنا", "Your balance is frozen by admin, please contact us")
            avail = float(vrow["balance_kwd"] or 0)
            if tk <= 0 or avail + 1e-9 < tk:
                raise ApiError(400, "رصيدك لا يكفي لهذا الطلب", "Your balance is not enough for this order")
            c.execute("UPDATE vendors SET balance_kwd=ROUND(COALESCE(balance_kwd,0)-?,3) WHERE id=?", (tk, v["id"]))
            cu = c.execute("SELECT id FROM customers WHERE email=?", (email,)).fetchone()
            if cu:
                cid = cu["id"]
                c.execute("UPDATE customers SET name=?,contact=? WHERE id=?", (name, contact, cid))
            else:
                cid = c.execute("INSERT INTO customers(email,name,phone,contact,created_at) VALUES(?,?,?,?,?)", (email, name, "", contact, t)).lastrowid
            alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
            while True:
                no = "XV-%s-%s" % (datetime.now(KW).strftime("%y%m%d"), "".join(secrets.choice(alphabet) for _ in range(5)))
                if not c.execute("SELECT 1 FROM orders WHERE order_no=?", (no,)).fetchone():
                    break
            token = secrets.token_urlsafe(12)
            oid = c.execute("""INSERT INTO orders(order_no,token,customer_id,email,name,phone,contact,notes,currency,subtotal_usd,subtotal_kwd,
                discount_usd,discount_kwd,total_usd,total_kwd,status,lang,email_status,created_at,updated_at,pay_method,paid,member_id,vendor_id)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (no, token, cid, email, name, "", contact, "", "KWD", su, sk, 0, 0, tu, tk,
                             "new", "ar", "skipped", t, t, "vendor", 1, 0, v["id"])).lastrowid
            c.execute("INSERT INTO vendor_tx(vendor_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (v["id"], -tk, "دفع الطلب " + no, t))
            for l in lines:
                c.execute("""INSERT INTO order_items(order_id,option_id,product_id,name_ar,name_en,label_ar,label_en,image,qty,unit_usd,unit_kwd,unit_cost_usd)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""", (oid, l["option_id"], l["product_id"], l["name_ar"], l["name_en"], l["label_ar"], l["label_en"],
                                                         l["image"], l["qty"], l["unit_usd"], l["unit_kwd"], l["cost"]))
                if l["stock"] is not None:
                    c.execute("UPDATE options SET stock=stock-? WHERE id=?", (l["qty"], l["option_id"]))
            assign_accounts(c, oid)
            c.commit()
        except Exception:
            try:
                c.rollback()
            except Exception:
                pass
            raise
        return self.json({"ok": True, "order_no": no, "token": token, "paid": 1, "total_kwd": tk, "total_usd": tu,
                          "invoice_url": "/invoice/%s?t=%s&lang=ar" % (no, token)})

    # ----- إدارة الموردين من لوحة الإدارة (/api/admin/vendor...) -----
    def admin_vendor(self, c, me, p, q, m):
        if p == "vendor-ranks":
            if m == "GET":
                return self.json({"ranks": [dict(r) for r in c.execute("SELECT * FROM vendor_ranks ORDER BY sort,id")]})
            if m == "POST":
                b = self.jbody()
                nm = txt(b.get("name"), 60)
                if not nm:
                    raise ApiError(400, "اسم الرتبة مطلوب", "Rank name is required")
                rid = c.execute("INSERT INTO vendor_ranks(name,sort,created_at) VALUES(?,?,?)", (nm, int(num(b.get("sort"), "", 0, 9999) or 0), now_utc())).lastrowid
                c.commit()
                return self.json({"ok": True, "id": rid})
        mm = re.fullmatch(r"vendor-ranks/(\d+)", p)
        if mm:
            rid = int(mm.group(1))
            if m == "PUT":
                b = self.jbody()
                if "name" in b and txt(b["name"], 60):
                    c.execute("UPDATE vendor_ranks SET name=? WHERE id=?", (txt(b["name"], 60), rid))
                if "sort" in b:
                    c.execute("UPDATE vendor_ranks SET sort=? WHERE id=?", (int(num(b.get("sort"), "", 0, 9999) or 0), rid))
                c.commit()
                return self.json({"ok": True})
            if m == "DELETE":
                if c.execute("SELECT 1 FROM vendors WHERE rank_id=?", (rid,)).fetchone():
                    raise ApiError(409, "لا يمكن حذف رتبة مرتبطة بموردين حاليين", "Cannot delete a rank in use by vendors")
                c.execute("DELETE FROM vendor_ranks WHERE id=?", (rid,))
                c.execute("DELETE FROM vendor_prices WHERE rank_id=?", (rid,))
                c.commit()
                return self.json({"ok": True})
        if p == "vendor-prices":
            if m == "GET":
                rid = int((q.get("rank_id") or [0])[0] or 0)
                if not rid:
                    raise ApiError(400, "حدد الرتبة", "Select a rank")
                vmap = vendor_rank_map(c, rid)
                out = []
                for pr in c.execute("SELECT * FROM products ORDER BY section_id,sort,id"):
                    opts = []
                    for o in c.execute("SELECT * FROM options WHERE product_id=? ORDER BY sort,id", (pr["id"],)):
                        vp = vmap.get(o["id"])
                        opts.append(dict(option_id=o["id"], label_ar=o["label_ar"], price_usd=o["price_usd"], price_kwd=o["price_kwd"],
                                         vendor_price_usd=(vp[0] if vp else None), vendor_price_kwd=(vp[1] if vp else None)))
                    if opts:
                        out.append(dict(product_id=pr["id"], name_ar=pr["name_ar"], options=opts))
                return self.json({"products": out})
            if m == "POST":
                b = self.jbody()
                rid, oid = int(b.get("rank_id") or 0), int(b.get("option_id") or 0)
                if not rid or not oid:
                    raise ApiError(400, "بيانات ناقصة", "Missing data")
                pu, pk = num(b.get("price_usd")), num(b.get("price_kwd"))
                if pu is None and pk is None:
                    c.execute("DELETE FROM vendor_prices WHERE rank_id=? AND option_id=?", (rid, oid))
                else:
                    c.execute("""INSERT INTO vendor_prices(rank_id,option_id,price_usd,price_kwd) VALUES(?,?,?,?)
                                ON CONFLICT(rank_id,option_id) DO UPDATE SET price_usd=excluded.price_usd,price_kwd=excluded.price_kwd""",
                             (rid, oid, pu, pk))
                c.commit()
                return self.json({"ok": True})
        if p == "vendor-requests" and m == "GET":
            st = (q.get("status") or [""])[0]
            wh, ar = ("WHERE status=?", [st]) if st in ("pending", "approved", "rejected") else ("", [])
            rows = [dict(r, created_local=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d %H:%M")) for r in
                    c.execute("SELECT * FROM vendor_requests %s ORDER BY id DESC LIMIT 200" % wh, ar)]
            return self.json({"requests": rows})
        mm = re.fullmatch(r"vendor-requests/(\d+)/(approve|reject)", p)
        if mm and m == "POST":
            rid, action = int(mm.group(1)), mm.group(2)
            req = c.execute("SELECT * FROM vendor_requests WHERE id=?", (rid,)).fetchone()
            if not req:
                raise ApiError(404, "الطلب غير موجود", "Request not found")
            if req["status"] != "pending":
                raise ApiError(409, "تمت مراجعة هذا الطلب مسبقاً", "This request has already been reviewed")
            b = self.jbody()
            if action == "reject":
                c.execute("UPDATE vendor_requests SET status='rejected', admin_note=?, reviewed_at=? WHERE id=?",
                         (txt(b.get("reason"), 200), now_utc(), rid))
                c.commit()
                return self.json({"ok": True})
            uname = txt(b.get("username"), 60)
            pw = str(b.get("password") or "")
            rank_id = int(b.get("rank_id") or 0)
            if len(uname) < 3:
                raise ApiError(400, "اسم مستخدم قصير", "Username too short")
            if len(pw) < 8:
                raise ApiError(400, "كلمة المرور يجب ألا تقل عن 8 أحرف", "Password must be at least 8 characters")
            if not rank_id or not c.execute("SELECT 1 FROM vendor_ranks WHERE id=?", (rank_id,)).fetchone():
                raise ApiError(400, "اختر رتبة صحيحة", "Choose a valid rank")
            if c.execute("SELECT 1 FROM vendors WHERE username=?", (uname,)).fetchone():
                raise ApiError(409, "اسم المستخدم مستخدم بالفعل", "Username already taken")
            nh, ns = hash_pw(pw)
            vid = c.execute("""INSERT INTO vendors(username,pw_hash,salt,name,contact,rank_id,created_at)
                               VALUES(?,?,?,?,?,?,?)""", (uname, nh, ns, req["name"], req["contact"], rank_id, now_utc())).lastrowid
            c.execute("UPDATE vendor_requests SET status='approved', reviewed_at=? WHERE id=?", (now_utc(), rid))
            c.commit()
            return self.json({"ok": True, "vendor_id": vid})
        if p == "vendors" and m == "GET":
            rows = c.execute("""SELECT v.*, r.name AS rank_name FROM vendors v LEFT JOIN vendor_ranks r ON r.id=v.rank_id ORDER BY v.id DESC LIMIT 500""").fetchall()
            return self.json({"vendors": [dict(id=r["id"], username=r["username"], name=r["name"], contact=r["contact"],
                                               rank_id=r["rank_id"], rank_name=r["rank_name"] or "", balance=r3(r["balance_kwd"] or 0),
                                               banned=r["banned"], balance_frozen=r["balance_frozen"],
                                               at=utc_to_kw(r["created_at"]).strftime("%Y-%m-%d")) for r in rows]})
        if p == "vendors" and m == "POST":
            b = self.jbody()
            uname, pw, rank_id = txt(b.get("username"), 60), str(b.get("password") or ""), int(b.get("rank_id") or 0)
            if len(uname) < 3:
                raise ApiError(400, "اسم مستخدم قصير", "Username too short")
            if len(pw) < 8:
                raise ApiError(400, "كلمة المرور يجب ألا تقل عن 8 أحرف", "Password must be at least 8 characters")
            if not rank_id or not c.execute("SELECT 1 FROM vendor_ranks WHERE id=?", (rank_id,)).fetchone():
                raise ApiError(400, "اختر رتبة صحيحة", "Choose a valid rank")
            if c.execute("SELECT 1 FROM vendors WHERE username=?", (uname,)).fetchone():
                raise ApiError(409, "اسم المستخدم مستخدم بالفعل", "Username already taken")
            nh, ns = hash_pw(pw)
            vid = c.execute("INSERT INTO vendors(username,pw_hash,salt,name,contact,rank_id,created_at) VALUES(?,?,?,?,?,?,?)",
                           (uname, nh, ns, txt(b.get("name"), 80), txt(b.get("contact"), 80), rank_id, now_utc())).lastrowid
            c.commit()
            return self.json({"ok": True, "id": vid})
        mm = re.fullmatch(r"vendors/(\d+)(/wallet|/password)?", p)
        if mm:
            vid = int(mm.group(1))
            if not c.execute("SELECT 1 FROM vendors WHERE id=?", (vid,)).fetchone():
                raise ApiError(404, "غير موجود", "Not found")
            if mm.group(2) == "/wallet" and m == "POST":
                b = self.jbody()
                amt = num(b.get("amount"), "المبلغ", -1e6, 1e6)
                if not amt:
                    raise ApiError(400, "أدخل مبلغاً غير صفري", "Enter a non-zero amount")
                amt = r3(amt)
                c.execute("UPDATE vendors SET balance_kwd=ROUND(COALESCE(balance_kwd,0)+?,3) WHERE id=?", (amt, vid))
                c.execute("INSERT INTO vendor_tx(vendor_id,amount_kwd,note,created_at) VALUES(?,?,?,?)", (vid, amt, txt(b.get("note"), 120), now_utc()))
                c.commit()
                return self.json({"ok": True, "balance": r3(c.execute("SELECT balance_kwd FROM vendors WHERE id=?", (vid,)).fetchone()[0])})
            if mm.group(2) == "/password" and m == "POST":
                b = self.jbody()
                pw = str(b.get("password") or "")
                if len(pw) < 8:
                    raise ApiError(400, "كلمة المرور يجب ألا تقل عن 8 أحرف", "Password must be at least 8 characters")
                nh, ns = hash_pw(pw)
                c.execute("UPDATE vendors SET pw_hash=?,salt=?,must_change=1 WHERE id=?", (nh, ns, vid))
                c.execute("DELETE FROM vendor_sessions WHERE vendor_id=?", (vid,))
                c.commit()
                return self.json({"ok": True})
            if m == "PUT":
                b = self.jbody()
                if "banned" in b:
                    c.execute("UPDATE vendors SET banned=? WHERE id=?", (flag(b.get("banned")), vid))
                    if flag(b.get("banned")):
                        c.execute("DELETE FROM vendor_sessions WHERE vendor_id=?", (vid,))
                if "balance_frozen" in b:
                    c.execute("UPDATE vendors SET balance_frozen=? WHERE id=?", (flag(b.get("balance_frozen")), vid))
                if "rank_id" in b and c.execute("SELECT 1 FROM vendor_ranks WHERE id=?", (b["rank_id"],)).fetchone():
                    c.execute("UPDATE vendors SET rank_id=? WHERE id=?", (b["rank_id"], vid))
                if "name" in b:
                    c.execute("UPDATE vendors SET name=? WHERE id=?", (txt(b.get("name"), 80), vid))
                if "contact" in b:
                    c.execute("UPDATE vendors SET contact=? WHERE id=?", (txt(b.get("contact"), 80), vid))
                c.commit()
                return self.json({"ok": True})
        raise ApiError(404, "غير موجود", "Not found")
