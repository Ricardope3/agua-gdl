"""Print deployment readiness facts without exposing configuration secrets."""
import json
import sys
import tomllib

raw = sys.stdin.buffer.read()
try:
    config = json.loads(raw)
except json.JSONDecodeError:
    config = tomllib.loads(raw.decode())
env = config.get("env") or {}
for key in ("PORT", "REMINDER_HOUR", "DAILY_CAP", "MONTHLY_CAP", "REPORT_WAL", "MIN_REPORTS_SHOWN", "REMINDERS_ENABLED", "TG_REMINDERS_ENABLED"):
    print(f"{key}: {env.get(key, 'not in non-secret config')}")
for key in ("DATABASE_URL", "PUBLIC_BASE_URL", "HEARTBEAT_URL", "TG_TOKEN", "TG_WEBHOOK_SECRET"):
    print(f"{key}: {'present in non-secret config' if key in env else 'not in non-secret config'}")
mounts = config.get("mounts") or []
if isinstance(mounts, dict):
    mounts = [mounts]
print(f"mounts: {len(mounts)}")
for mount in mounts:
    print(f"mount destination: {mount.get('destination', 'unknown')}; source: {mount.get('source', 'unknown')}")
