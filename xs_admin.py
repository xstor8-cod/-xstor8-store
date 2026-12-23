# -*- coding: utf-8 -*-
"""Xsto.r8 — مسارات لوحة التحكم (AdminMixin)."""
from xs_vendor import *  # noqa

class AdminMixin:
    """مسارات /api/admin — تُدمج في Handler."""
    def api_admin(self, p, q):
        m, ip = self.command, self.ip()
        if p == "login" and m == "POST":
            key = "login:" + ip
            if not rate_peek(key, 6, 900):
                alert_attack("admin_brute", ip, "محاولات دخول متكررة على لوحة الإدارة")
                raise ApiError(429, "محاولات كثيرة. انتظر 15 دقيقة ثم أعد المحاولة")
            b = self.jbody()
            uname = txt(b.get("username"), 60)
            ua = self.headers.get("User-Agent", "")
            c = db()
            try:
                a = c.execute("SELECT * FROM admins WHERE username=?", (uname,)).fetchone()
                h, _ = hash_pw(str(b.get("password") or ""), a["salt"] if a else "00" * 16)
                if not a or not hmac.compare_digest(h, a["pw_hash"]):
                    rate_hit(key)
                    log_login_attempt(c, "admin", uname, ip, ua, False)
                    raise ApiError(401, "اسم المستخدم أو كلمة المرور غير صحيحة")
                log_login_attempt(c, "admin", uname, ip, ua, True)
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
        if p.startswith(("auctions", "members", "bids/", "codes", "payments")):
            return self.admin_auctions(c, me, p, q, m)
        if p.startswith(("vendor-ranks", "vendor-requests", "vendor-prices", "vendors")):
            return self.admin_vendor(c, me, p, q, m)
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
                    if k == "entry_mode" and v not in ("login", "open"):
                        v = "login"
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
        # ----- سجل محاولات الدخول (بدون تخزين كلمات المرور إطلاقاً) -----
        if p == "login-log" and m == "GET":
            rows = c.execute("SELECT id,kind,username,ip,device,success,created_at FROM login_attempts ORDER BY id DESC LIMIT 400").fetchall()
            return self.json([dict(r) for r in rows])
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
                    reseller_price_usd=num(o.get("reseller_price_usd"), "سعر البائع"), reseller_price_kwd=num(o.get("reseller_price_kwd"), "سعر البائع"),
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
