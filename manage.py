#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة إدارة Xsto.r8 (بدون مكتبات):
  python3 manage.py check            فحص إعدادات الإنتاج والأمان
  python3 manage.py backup           نسخة احتياطية الآن (قاعدة البيانات + الصور)
  python3 manage.py list             عرض النسخ المتوفرة
  python3 manage.py restore FILE     استرجاع نسخة (أوقف السيرفر أولاً)
  python3 manage.py test             تشغيل الاختبارات الآلية
"""
import os, sys, shutil, sqlite3, subprocess, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
BACKUPS = os.path.join(DATA, "backups")
UPLOADS = os.path.join(DATA, "uploads")
DB = os.path.join(DATA, "xstor8.db")


def check():
    e, bad, warn = os.environ.get, [], []
    pw = e("ADMIN_PASS") or ""
    if not pw: warn.append("ADMIN_PASS غير محدد: كلمة مرور مؤقتة تُولَّد عند أول تشغيل (تحقق من FIRST_ADMIN_LOGIN.txt واحذفه).")
    elif len(pw) < 12 or pw.lower() == pw or pw.isdigit(): bad.append("ADMIN_PASS ضعيفة: استخدم 12 حرفاً أو أكثر مع أحرف كبيرة وأرقام.")
    if (e("ADMIN_USER") or "").lower() in ("admin", "root", "owner", "administrator", ""): warn.append("ADMIN_USER متوقّع: غيّره لاسم غير شائع.")
    if not (e("SITE_URL") or "").startswith("https://"): bad.append("SITE_URL يجب أن يكون https://… (روابط الإيميلات).")
    if e("TRUST_PROXY") != "1": warn.append("TRUST_PROXY=1 مطلوب خلف Cloudflare/Nginx، وإلا لن يعمل الحظر ولا تحديد المحاولات بشكل صحيح.")
    if e("FORCE_SECURE_COOKIE") != "1": bad.append("FORCE_SECURE_COOKIE=1 مطلوب على HTTPS.")
    if not e("ALLOWED_HOSTS"): warn.append("ALLOWED_HOSTS غير محدد: حدّد نطاقاتك فقط.")
    if not e("ADMIN_ALLOW_IPS"): warn.append("ADMIN_ALLOW_IPS غير محدد (اختياري لكنه يغلق لوحة الإدارة على IP معيّن).")
    if e("XS_DEV") == "1": bad.append("XS_DEV=1 يطبع رموز التحقق في السجل: شغّله للتطوير فقط.")
    if not e("DATA_DIR") and os.path.isdir("/data") is False and e("PORT"): warn.append("DATA_DIR غير محدد: تأكد أن مجلد data على قرص دائم.")
    if os.path.exists(os.path.join(DATA, "FIRST_ADMIN_LOGIN.txt")): warn.append("ملف FIRST_ADMIN_LOGIN.txt موجود: احذفه بعد حفظ كلمة المرور.")
    autos = sorted(f for f in os.listdir(BACKUPS)) if os.path.isdir(BACKUPS) else []
    if not autos: warn.append("لا توجد نسخ احتياطية بعد (تُنشأ تلقائياً يومياً أثناء تشغيل السيرفر).")
    for m in bad: print("✗", m)
    for m in warn: print("⚠", m)
    if not bad and not warn: print("✓ الإعدادات سليمة")
    print("\nالنتيجة: %d خطأ، %d تحذير" % (len(bad), len(warn)))
    return 1 if bad else 0


def backup():
    os.makedirs(BACKUPS, exist_ok=True)
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d-%H%M%S"); snap = os.path.join(BACKUPS, ".snap-%s.db" % ts)
    src = sqlite3.connect(DB); dst = sqlite3.connect(snap); src.backup(dst); dst.close(); src.close()
    name = os.path.join(BACKUPS, "manual-%s.zip" % ts)
    with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(snap, "xstor8.db")
        for f in (os.listdir(UPLOADS) if os.path.isdir(UPLOADS) else []): z.write(os.path.join(UPLOADS, f), "uploads/" + f)
    os.remove(snap); print("✓", name); return 0


def lst():
    for f in sorted(os.listdir(BACKUPS), reverse=True) if os.path.isdir(BACKUPS) else []:
        if f.endswith(".zip"): print("%-34s %8.1f KB" % (f, os.path.getsize(os.path.join(BACKUPS, f)) / 1024))
    return 0


def restore(path):
    if not os.path.isabs(path) and not os.path.exists(path): path = os.path.join(BACKUPS, path)
    if not os.path.exists(path): print("✗ الملف غير موجود:", path); return 1
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if "xstor8.db" not in names: print("✗ ليست نسخة صالحة"); return 1
        if any(n.startswith("/") or ".." in n for n in names): print("✗ مسارات غير آمنة داخل النسخة"); return 1
        if os.path.exists(DB):
            shutil.copy2(DB, DB + ".before-restore"); print("• حُفظت نسخة من الحالية: xstor8.db.before-restore")
        z.extract("xstor8.db", DATA)
        os.makedirs(UPLOADS, exist_ok=True)
        for n in names:
            if n.startswith("uploads/") and not n.endswith("/"): z.extract(n, DATA)
    ok = sqlite3.connect(DB).execute("PRAGMA integrity_check").fetchone()[0]
    print("✓ تم الاسترجاع، فحص سلامة القاعدة:", ok); return 0 if ok == "ok" else 1


def main():
    a = sys.argv[1:] or ["help"]
    if a[0] == "check": return check()
    if a[0] == "backup": return backup()
    if a[0] == "list": return lst()
    if a[0] == "restore" and len(a) > 1: return restore(a[1])
    if a[0] == "test": return subprocess.call([sys.executable, "-m", "unittest", "discover", "-s", os.path.join(ROOT, "tests"), "-v"], cwd=ROOT)
    print(__doc__); return 0


if __name__ == "__main__":
    sys.exit(main())
