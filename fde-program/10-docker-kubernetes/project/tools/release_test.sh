#!/usr/bin/env bash
# Release the backend while customers use the shop, in three ways, and count the errors.   ./tools/release_test.sh [URL]
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
export KUBECONFIG=${MERIDIAN_KUBECONFIG:-$PWD/.kubeconfig}
MERIDIAN_DEMO_PASSWORD=$(grep DEMO .env | cut -d= -f2); export MERIDIAN_DEMO_PASSWORD
url=${1:-http://127.0.0.1:8088}

release() {   # release TITLE JSON-PATCH
  echo "$1"
  kubectl -n meridian patch deployment api --type json -p "$2" >/dev/null
  kubectl -n meridian rollout status deployment/api --timeout=90s >/dev/null
  while [[ $(kubectl -n meridian get pods -l app=api --no-headers) == *Terminating* ]]; do sleep 1; done    # the old copies are really gone
  sleep 3
  python3 tools/knock.py "$url" --seconds "${SECONDS_EACH:-22}" &
  sleep 2
  kubectl -n meridian rollout restart deployment/api >/dev/null         # the same as a new version: all copies are replaced
  wait
}
container=/spec/template/spec/containers/0
release "1. No readiness probe, no waiting before the stop" "[{\"op\":\"remove\",\"path\":\"$container/startupProbe\"},{\"op\":\"remove\",\"path\":\"$container/readinessProbe\"},{\"op\":\"remove\",\"path\":\"$container/lifecycle\"}]"
ready='{"httpGet":{"path":"/readyz","port":8000},"periodSeconds":3,"timeoutSeconds":2}'
start='{"httpGet":{"path":"/healthz","port":8000},"periodSeconds":1,"failureThreshold":60}'
release "2. With a readiness probe: no visitors before the new copy is ready" "[{\"op\":\"add\",\"path\":\"$container/startupProbe\",\"value\":$start},{\"op\":\"add\",\"path\":\"$container/readinessProbe\",\"value\":$ready}]"
release "3. Also wait 5 seconds before the old copy stops" "[{\"op\":\"add\",\"path\":\"$container/lifecycle\",\"value\":{\"preStop\":{\"sleep\":{\"seconds\":5}}}}]"
