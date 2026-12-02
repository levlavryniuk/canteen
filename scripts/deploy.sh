#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

TAG=$(date +%s)

docker build -t canteen:$TAG .
kind load docker-image canteen:$TAG --name canteen

kubectl --context kind-canteen set image deployment/canteen canteen=canteen:$TAG
kubectl --context kind-canteen rollout status deployment/canteen
