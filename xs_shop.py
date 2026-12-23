# -*- coding: utf-8 -*-
"""Xsto.r8 — الأسعار والسلة."""
from xs_db import *  # noqa

# ───────────────────────── الأسعار والسلة ─────────────────────────
def price_info(o, rate, nowl, reseller=False):
    pu, pk = o["price_usd"], o["price_kwd"]
    if pu is None and pk is None:
        return None
    base_u = pu if pu is not None else r2(pk / rate)
    derived = pk is None
    base_k = pk if pk is not None else r3(pu * rate)
    if reseller:
        ru, rk = o["reseller_price_usd"], o["reseller_price_kwd"]
        if ru is not None or rk is not None:
            r_u = ru if ru is not None else r2(rk / rate)
            r_k = rk if rk is not None else r3(ru * rate)
            return dict(price_usd=r2(r_u), price_kwd=r3(r_k), old_usd=r2(base_u), old_kwd=r3(base_k),
                        derived_kwd=False, on_sale=False, sale_end=None, percent=None, reseller_price=True)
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


def store_payload(c, reseller=False):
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
        pi = price_info(o, rate, nowl, reseller=reseller)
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


def price_cart(c, items, rate, nowl, reseller=False):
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
        pi = price_info(r, rate, nowl, reseller=reseller)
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
