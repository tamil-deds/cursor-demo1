FROM python:3.12-slim AS build

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV DJANGO_ENV=prod DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_SECRET_KEY=build-only \
    DATABASE_URL=sqlite:////tmp/build.db S3_ENDPOINT=
RUN python manage.py collectstatic --noinput

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DJANGO_ENV=prod \
    DJANGO_SETTINGS_MODULE=config.settings.prod
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends nginx libpq5 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 appuser
COPY --from=build /usr/local /usr/local
COPY --from=build /app /app
COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY scripts/start.sh /start.sh
RUN chmod +x /start.sh \
    && mkdir -p /var/cache/nginx /var/run /var/log/nginx /var/lib/nginx /tmp/nginx \
    && chown -R appuser:appuser /app /var/cache/nginx /var/run /var/log/nginx /var/lib/nginx /tmp/nginx
USER appuser
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz')"
CMD ["/start.sh"]
