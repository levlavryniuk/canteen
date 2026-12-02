#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

TAG=$(date +%s)
CTX=kind-canteen

docker build -t canteen:$TAG .
kind load docker-image canteen:$TAG --name canteen

kubectl --context $CTX apply -f k8s/configmap.yaml -f k8s/service.yaml
sed "s|image: canteen\$|image: canteen:$TAG|" k8s/deployment.yaml | kubectl --context $CTX apply -f -
kubectl --context $CTX rollout status deployment/canteen
