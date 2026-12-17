#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${DKNOWC_API_KEY:-}" ]]; then
  echo "请先导出 DKNOWC_API_KEY：export DKNOWC_API_KEY=\"sk-...\"" >&2
  exit 1
fi

curl --fail-with-body -sS -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter' \
  -H "api-key: ${DKNOWC_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{
    "filters": {
      "title": "住房公积金管理办法",
      "regions": {
        "values": ["北京市"],
        "includeAllChildRegions": true
      }
    },
    "searchType": ["policy"],
    "limit": 3
  }'
