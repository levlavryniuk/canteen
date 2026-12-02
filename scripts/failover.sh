#!/usr/bin/env bash
set -euo pipefail

CONTEXT=${CONTEXT:-kind-canteen}
MODE=${1:-drain}
NODE=${2:-canteen-worker3}
URL=http://localhost:30080/health
LOG=$(mktemp)

probe() {
  while :; do
    t=$(date +%s%3N)
    code=$(curl -s -o /dev/null -m 1 -w '%{http_code}' "$URL" || true)
    echo "$t $code" >>"$LOG"
    sleep 0.1
  done
}

probe &
PROBE=$!
trap 'kill $PROBE 2>/dev/null || true; rm -f "$LOG"' EXIT

pods() {
  kubectl --context "$CONTEXT" get pods -l app=canteen --no-headers \
    -o custom-columns=POD:.metadata.name,PHASE:.status.phase,NODE:.spec.nodeName
}

pods
sleep 5
echo "$(date +%T) $MODE $NODE"
case $MODE in
  drain) kubectl --context "$CONTEXT" drain "$NODE" --ignore-daemonsets --delete-emptydir-data --timeout=90s ;;
  kill) docker stop "$NODE" >/dev/null ;;
  pod) kubectl --context "$CONTEXT" delete "$(kubectl --context "$CONTEXT" get pods -l app=canteen -o name | head -1)" ;;
  rollout) kubectl --context "$CONTEXT" rollout restart deployment/canteen && kubectl --context "$CONTEXT" rollout status deployment/canteen ;;
  *) echo "usage: failover.sh drain|kill|pod|rollout [node]" >&2; exit 2 ;;
esac
sleep 90
pods

case $MODE in
  drain) kubectl --context "$CONTEXT" uncordon "$NODE" >/dev/null ;;
  kill) docker start "$NODE" >/dev/null ;;
esac

awk '
  $2 != 200 { fails++; if (!first) first = $1; last = $1 }
  END { printf "%d requests, %d failed, failure window %d ms\n", NR, fails, fails ? last - first : 0 }
' "$LOG"
