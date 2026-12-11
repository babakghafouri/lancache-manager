#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d)
project="xcache-smoke-$$"
export CLICKHOUSE_PASSWORD=$(openssl rand -hex 24) DASHBOARD_PASSWORD=$(openssl rand -hex 24) DASHBOARD_USER=admin
export LANCACHE_LOG_DIR="$root/logs" GEOIP_DIR="$root/geoip" LOG_GID=10001
export DASHBOARD_BIND=127.0.0.1 DASHBOARD_PORT="${SMOKE_PORT:-18088}" BACKFILL_ROTATED=false START_AT_END=false
export LOG_FILENAME=access.log BATCH_SIZE=100 FLUSH_SECONDS=0.2
mkdir -p "$LANCACHE_LOG_DIR" "$GEOIP_DIR"
chmod 755 "$root" "$LANCACHE_LOG_DIR" "$GEOIP_DIR"
touch "$LANCACHE_LOG_DIR/access.log"; chmod 644 "$LANCACHE_LOG_DIR/access.log"
compose(){ docker compose --env-file /dev/null -p "$project" "$@"; }
cleanup(){ compose down -v --remove-orphans >/dev/null 2>&1 || true; rm -rf "$root"; }
trap cleanup EXIT
append(){ printf '[steam] 192.0.2.10 / - - - [%s] "GET /depot/%s HTTP/1.1" 206 %s "-" "test" "%s" "cache.steamcontent.com" "-"\n' "$(LC_ALL=C date -u '+%d/%b/%Y:%H:%M:%S +0000')" "$2" "$2" "$1" >> "$LANCACHE_LOG_DIR/access.log"; }
base="http://127.0.0.1:$DASHBOARD_PORT"
api(){ curl -fsS --max-time 30 -u "$DASHBOARD_USER:$DASHBOARD_PASSWORD" "$base/api/$1"; }
wait_count(){ for _ in $(seq 1 60); do if api 'kpi?period=15m' 2>/dev/null | python -c "import json,sys; assert json.load(sys.stdin)['requests']==$1" 2>/dev/null; then return; fi; sleep 2; done; compose logs --tail 60; return 1; }
append HIT 1000; append MISS 500
compose up -d --build --wait --wait-timeout 240
wait_count 2
[ "$(curl -s -o /dev/null -w '%{http_code}' "$base/api/kpi")" = 401 ]
curl -fsS -u "$DASHBOARD_USER:$DASHBOARD_PASSWORD" "$base/" | grep -q 'id="root"'
api 'kpi?period=15m' | python -c 'import json,sys; x=json.load(sys.stdin); assert x["total_bytes"]==1500 and x["hit_bytes"]==1000 and x["miss_bytes"]==500'
api 'timeseries?period=15m' | python -c 'import json,sys; assert json.load(sys.stdin)["points"]'
api 'users?period=15m&group=subnet' | python -c 'import json,sys; assert json.load(sys.stdin)["items"][0]["user_key"]=="192.0.2.0/24"'
mv "$LANCACHE_LOG_DIR/access.log" "$LANCACHE_LOG_DIR/access.log.1"
append MISS 77; chmod 644 "$LANCACHE_LOG_DIR/access.log"
wait_count 3
compose restart collector
wait_count 3
sleep 3; wait_count 3
echo 'PASS: authentication, REST, rotation and restart.'
