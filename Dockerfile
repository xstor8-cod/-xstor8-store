FROM python:3.12-slim
WORKDIR /app
# نسخ كل ملفات المشروع (يعمل سواء الملفات مسطحة أو داخل static/)
COPY . /app/
ENV DATA_DIR=/data PORT=8080 TRUST_PROXY=1 FORCE_SECURE_COOKIE=1 PYTHONUNBUFFERED=1
VOLUME /data
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python3 -c "import urllib.request,os;urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8080')+'/healthz',timeout=4)"
CMD ["python3", "server.py"]
