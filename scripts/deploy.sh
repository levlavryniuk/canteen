#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

PROFILE=${PROFILE:-canteen}
TAG=$(date +%s)
KUBECTL="kubectl --context $PROFILE"

docker build -t "canteen:$TAG" .
minikube -p "$PROFILE" image load "canteen:$TAG"

$KUBECTL get secret canteen-secrets >/dev/null 2>&1 ||
  $KUBECTL create secret generic canteen-secrets --from-literal=ORDER_TOKEN="$(openssl rand -hex 16)"

$KUBECTL apply -f k8s/configmap.yaml -f k8s/service.yaml
sed "s|image: canteen\$|image: canteen:$TAG|" k8s/deployment.yaml | $KUBECTL apply -f -
$KUBECTL rollout status deployment/canteen --timeout=120s
$KUBECTL get pods -o wide
