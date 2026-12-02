#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

IMAGE=$(awk '/image:/ {print $2}' k8s/deployment.yaml)

docker build -t $IMAGE .
kind load docker-image $IMAGE --name canteen

kubectl --context kind-canteen apply -f k8s/
kubectl --context kind-canteen rollout status deployment/canteen
