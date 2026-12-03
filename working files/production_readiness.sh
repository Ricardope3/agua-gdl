#!/bin/sh
set -u

for name in DATABASE_URL PUBLIC_BASE_URL HEARTBEAT_URL TG_TOKEN TG_WEBHOOK_SECRET; do
  eval "value=\${$name:-}"
  if [ -n "$value" ]; then
    echo "$name: configured"
  else
    echo "$name: MISSING"
  fi
done

for name in REMINDERS_ENABLED TG_REMINDERS_ENABLED; do
  eval "value=\${$name:-}"
  case "$value" in
    true) echo "$name: enabled" ;;
    false) echo "$name: disabled" ;;
    "") echo "$name: unset" ;;
    *) echo "$name: unexpected value" ;;
  esac
done

if [ "${REPORT_WAL:-}" = "/data/web-reports.wal" ]; then
  echo "REPORT_WAL: correct path"
else
  echo "REPORT_WAL: incorrect or unset"
fi

eval "database_url=\${DATABASE_URL:-}"
rest=${database_url#*@}
if [ -z "$database_url" ] || [ "$rest" = "$database_url" ]; then
  echo "DATABASE_URL host: not parsed"
else
  hostport=${rest%%/*}
  host=${hostport%%:*}
  case "$host" in
    *-pooler.*) echo "DATABASE_URL host: pooler (direct connection required)" ;;
    *) echo "DATABASE_URL host: direct (not pooler)" ;;
  esac
fi

if [ -d /data ] && [ -w /data ]; then
  echo "/data: present and writable"
else
  echo "/data: missing or not writable"
fi

if [ -f /data/web-reports.wal ]; then
  echo "WAL: present"
else
  echo "WAL: missing"
fi

if [ -f /data/web-reports.wal.tmp ]; then
  echo "WAL temporary file: present"
else
  echo "WAL temporary file: absent"
fi

df -h /data | awk 'NR <= 2 {print}'
