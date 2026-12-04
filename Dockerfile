FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=8080 \
    TRUST_PROXY=1 \
    FORCE_SECURE_COOKIE=1

WORKDIR /app

COPY server.py /app/
RUN mkdir -p /app/static /data
COPY admin.css admin.html admin.js app.js index.html style.css \
     codm.png esign.png favicon.png favicon.svg logo.png logo.svg pool.png wm-logo.png wm-pattern.jpg \
     /app/static/

EXPOSE 8080
CMD ["python3", "server.py"]
