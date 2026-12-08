# -*- coding: utf-8 -*-
"""Xsto.r8 — الفاتورة والبريد الإلكتروني."""
from xs_shop import *  # noqa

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
