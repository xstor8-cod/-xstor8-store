FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=8080 \
    TRUST_PROXY=1 \
    FORCE_SECURE_COOKIE=1

WORKDIR /app

# إذا كان عندك ملف requirements.txt في المستودع فكّ التعليق عن السطرين التاليين:
# COPY requirements.txt /app/
# RUN pip install --no-cache-dir -r requirements.txt

COPY server.py /app/
COPY static /app/static

RUN mkdir -p /data
VOLUME /data

EXPOSE 8080
CMD ["python3", "server.py"]
