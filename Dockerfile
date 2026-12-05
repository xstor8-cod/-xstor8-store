FROM python:3.12-slim
WORKDIR /app
COPY server.py /app/
COPY static /app/static
ENV DATA_DIR=/data PORT=8080 TRUST_PROXY=1 FORCE_SECURE_COOKIE=1
VOLUME /data
EXPOSE 8080
CMD ["python3", "server.py"]
