# Acme 档案中心 —— CTF Web 新手题
FROM python:3.12-slim

LABEL org.opencontainers.image.title="Acme Archive (CTF challenge)" \
      org.opencontainers.image.description="Path traversal CTF challenge with a naive str_replace filter" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.authors="Shi Peihao"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=5000

WORKDIR /app

COPY app.py /app/app.py

# 运行期要往 /app/instance 写数据，先建好目录并把属主交给 ctf 用户
RUN useradd -m -u 10001 ctf \
 && mkdir -p /app/instance \
 && chown -R ctf:ctf /app

USER ctf

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/').status==200 else 1)"

CMD ["python", "app.py", "5000"]
