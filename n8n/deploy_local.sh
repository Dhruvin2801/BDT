#!/bin/sh
# Build workflows from n8n/code and (re)import + publish them into the local Docker n8n.
set -e
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1
python n8n/build_workflows.py >/dev/null
docker compose up -d >/dev/null 2>&1
for f in n8n/workflows/*.json; do
  b=$(basename "$f"); id="${b%.json}"
  docker cp "$f" "shivalik-n8n:/tmp/$b"
  docker exec shivalik-n8n n8n import:workflow --input="/tmp/$b" >/dev/null 2>&1
  docker exec shivalik-n8n n8n publish:workflow --id="$id" >/dev/null 2>&1
  echo "imported + published $id"
done
docker restart shivalik-n8n >/dev/null
