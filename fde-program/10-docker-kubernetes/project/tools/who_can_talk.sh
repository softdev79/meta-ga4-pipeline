#!/usr/bin/env bash
# Try every connection between our services and compare it with what the network rules promise.
set -euo pipefail
export KUBECONFIG=${MERIDIAN_KUBECONFIG:-$(dirname "$(readlink -f "$0")")/../.kubeconfig}
services=(api:8000 dashboard:8080 copilot:8100 agent:8200 partners:8300 gateway:8400 db:5432)
allowed=" api>db agent>api agent>copilot agent>partners agent>gateway copilot>gateway partners>api "
surprises=0
printf '%-10s' "from / to"; printf '%-11s' "${services[@]%%:*}"; printf '%s\n' internet
for from in api copilot agent partners gateway; do
  printf '%-10s' "$from"
  line=$(kubectl -n meridian exec "deploy/$from" -- python -c '
import socket, sys
from concurrent.futures import ThreadPoolExecutor
def knock(target):
    host, port = target.rsplit(":", 1)
    try: socket.create_connection((host, int(port)), 2).close(); return "open"
    except OSError: return "-"
with ThreadPoolExecutor(9) as pool: print(*pool.map(knock, sys.argv[1:]))' "${services[@]}" 1.1.1.1:443 2>/dev/null)
  read -ra answers <<<"$line"
  for i in "${!services[@]}"; do
    to=${services[$i]%%:*}
    [[ $allowed == *" $from>$to "* || $from == "$to" ]] && want=open || want=-
    mark=${answers[$i]}
    if [[ $from == "$to" ]]; then mark=.; elif [[ $mark != "$want" ]]; then mark="$mark(!)"; surprises=$((surprises + 1)); fi
    printf '%-11s' "$mark"
  done
  printf '%s\n' "${answers[7]}"
done
echo "$surprises surprises"
[[ $surprises -eq 0 ]]
