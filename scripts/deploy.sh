#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

IMAGE=$(awk '/image:/ {print $2}' k8s/deployment.yaml)

docker build -t $IMAGE .
kind load docker-image $IMAGE --name canteen

if ! kubectl --context kind-canteen get secret canteen-secrets >/dev/null 2>&1; then
  kubectl --context kind-canteen create secret generic canteen-secrets --from-literal=ORDER_TOKEN=$(openssl rand -hex 16)
fi

kubectl --context kind-canteen apply -f k8s/
kubectl --context kind-canteen rollout status deployment/canteen
