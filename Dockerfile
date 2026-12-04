FROM python:3.12-slim
WORKDIR /app
RUN mkdir -p /app/static
COPY server.py /app/
COPY *.html *.css *.js *.png *.jpg *.jpeg *.webp *.gif *.svg *.ico /app/static/
ENV DATA_DIR=/data PORT=8080 TRUST_PROXY=1 FORCE_SECURE_COOKIE=1
VOLUME /data
EXPOSE 8080
CMD ["python3", "server.py"]
