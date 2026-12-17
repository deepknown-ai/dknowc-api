#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${DKNOWC_API_KEY:-}" ]]; then
  echo "请先导出 DKNOWC_API_KEY：export DKNOWC_API_KEY=\"sk-...\"" >&2
  exit 1
fi

curl --fail-with-body -sS --connect-timeout 10 --max-time 300 \
  -X POST 'https://open.dknowc.cn/open-api/maas/reflect-search/v1/search' \
  -H "api-key: ${DKNOWC_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
  }'
