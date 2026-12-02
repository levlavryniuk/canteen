#!/usr/bin/env bash
set -euo pipefail

PROFILE=${PROFILE:-canteen}
MODE=${1:-drain}
NODE=${2:-canteen-m03}
URL=http://$(minikube -p "$PROFILE" ip):30080/health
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
  kubectl --context "$PROFILE" get pods -l app=canteen --no-headers \
    -o custom-columns=POD:.metadata.name,PHASE:.status.phase,NODE:.spec.nodeName
}

pods
sleep 5
echo "$(date +%T) $MODE $NODE"
case $MODE in
  drain) kubectl --context "$PROFILE" drain "$NODE" --ignore-daemonsets --delete-emptydir-data --timeout=90s ;;
  kill) minikube -p "$PROFILE" node stop "$NODE" >/dev/null ;;
  pod) kubectl --context "$PROFILE" delete "$(kubectl --context "$PROFILE" get pods -l app=canteen -o name | head -1)" ;;
  rollout) kubectl --context "$PROFILE" rollout restart deployment/canteen && kubectl --context "$PROFILE" rollout status deployment/canteen ;;
  *) echo "usage: failover.sh drain|kill|pod|rollout [node]" >&2; exit 2 ;;
esac
sleep 90
pods

case $MODE in
  drain) kubectl --context "$PROFILE" uncordon "$NODE" >/dev/null ;;
  kill) minikube -p "$PROFILE" node start "$NODE" >/dev/null ;;
esac

awk '
  $2 != 200 { fails++; if (!first) first = $1; last = $1 }
  END { printf "%d requests, %d failed, failure window %d ms\n", NR, fails, fails ? last - first : 0 }
' "$LOG"
