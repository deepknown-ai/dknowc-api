#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${DKNOWC_API_KEY:-}" ]]; then
  echo "请先导出 DKNOWC_API_KEY：export DKNOWC_API_KEY=\"sk-...\"" >&2
  exit 1
fi

curl --fail-with-body -sS -X POST 'https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query' \
  -H "api-key: ${DKNOWC_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{
    "filters": {
      "title": "施工许可",
      "regions": {
        "values": ["北京市"],
        "includeAllChildRegions": true
      },
      "itemProps": ["行政许可"]
    }
  }'
