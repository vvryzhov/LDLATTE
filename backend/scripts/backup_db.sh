#!/bin/sh
# Скрипт бэкапа PostgreSQL (запуск в контейнере/хосте с pg_dump)
set -e
OUT="${1:-/backups/wb_analytics_$(date +%Y%m%d_%H%M).sql.gz}"
pg_dump -h "${POSTGRES_HOST:-postgres}" -U "${POSTGRES_USER:-postgres}" "${POSTGRES_DB:-wb_analytics}" | gzip > "$OUT"
echo "Backup written to $OUT"
