# -*- coding: utf-8 -*-
"""Xsto.r8 — معالج HTTP الرئيسي (Handler)."""
from xs_admin import *  # noqa

class Handler(MemberMixin, AdminMixin, VendorMixin, BaseHTTPRequestHandler):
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
                alert_attack("scan", cip, "المسار: %s" % self.path[:200])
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

    def vendor_page(self):
        fp = self.resolve_asset("vendor.html")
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
        if path in ("/vendor", "/vendor/"):
            return self.vendor_page()
        if path == "/healthz":
            return self.send_bytes(200, b"ok", "text/plain")
        if path == "/robots.txt":
            return self.send_bytes(200, b"User-agent: *\nDisallow: /admin\nDisallow: /vendor\nDisallow: /api/\nDisallow: /invoice/\n", "text/plain")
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
        if path.startswith("/api/vendor/"):
            return self.api_vendor(path[12:], q)
        # ----- عامة -----
        if path == "/api/store" and m == "GET":
            c = db()
            try:
                me = self.member(required=False)
                return self.json(store_payload(c, reseller=bool(me and me["is_reseller"])))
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
        pay = b.get("pay") if b.get("pay") in ("wallet", "reseller") else "whatsapp"
        me = self.member(required=False)
        if pay in ("wallet", "reseller") and not me:
            raise ApiError(401, "سجّل الدخول أولاً", "Please log in first")
        if pay == "reseller" and not me["is_reseller"]:
            raise ApiError(403, "هذا الخيار متاح للبائعين فقط", "This option is only available to resellers")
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
            lines, su, sk = price_cart(c, b.get("items"), rate, nl, reseller=bool(me and me["is_reseller"]))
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
            elif pay == "reseller":
                mrow = c.execute("SELECT reseller_balance_kwd FROM members WHERE id=? AND banned=0", (me["id"],)).fetchone()
                avail = float(mrow["reseller_balance_kwd"] or 0) if mrow else 0
                if tk <= 0 or avail + 1e-9 < tk:
                    raise ApiError(400, "رصيد البائع لا يكفي لهذا الطلب. اشحن رصيدك أو اختر طريقة دفع أخرى", "Your reseller balance is not enough. Top up or pay another way")
                c.execute("UPDATE members SET reseller_balance_kwd=ROUND(COALESCE(reseller_balance_kwd,0)-?,3) WHERE id=?", (tk, me["id"]))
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
                c.execute("INSERT INTO wallet_tx(member_id,amount_kwd,note,created_at,kind) VALUES(?,?,?,?,?)", (me["id"], -tk, "دفع الطلب " + no, t, pay))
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
