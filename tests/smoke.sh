#!/usr/bin/env bash
#
# smoke.sh — poll the locally-running Odoo until /web/health passes.
#
# Used by `make smoke` after `docker compose up`. First boot installs the
# module set, so allow a few minutes.
#
set -euo pipefail

URL="${1:-http://localhost:8069/web/health}"
ATTEMPTS="${2:-60}"   # 60 × 5s = 5 minutes

echo "Waiting for Odoo health at ${URL} ..."
for i in $(seq 1 "${ATTEMPTS}"); do
  if curl -fsS "${URL}" >/dev/null 2>&1; then
    echo "OK — Odoo healthy after ~$((i * 5))s"
    curl -fsS "${URL}" && echo
    exit 0
  fi
  sleep 5
done

echo "FAILED — Odoo did not become healthy within $((ATTEMPTS * 5))s" >&2
docker compose logs --tail=80 odoo >&2 || true
exit 1
