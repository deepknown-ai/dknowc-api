#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${DKNOWC_API_KEY:-}" ]]; then
  echo "请先导出 DKNOWC_API_KEY：export DKNOWC_API_KEY=\"sk-...\"" >&2
  exit 1
fi

curl --fail-with-body -sS -X POST 'https://open.dknowc.cn/open-api/maas/dependable/v2/search' \
  -H "api-key: ${DKNOWC_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "北京住房公积金租房提取条件",
    "searchType": ["policy", "govSite"]
  }'
