FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# psycopg2 needs compiler and PostgreSQL headers during build.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc libpq-dev libpq5 gettext \
    && rm -rf /var/lib/apt/lists/*

COPY req.txt /app/req.txt
# Normalize requirements encoding (handles UTF-16/CRLF from Windows).
RUN python -c "from pathlib import Path; p=Path('/app/req.txt'); b=p.read_bytes(); b=b.replace(b'\\x00', b''); p.write_bytes(b)"
RUN pip install --no-cache-dir -r /app/req.txt

COPY . /app

RUN chmod +x /app/docker-entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]
