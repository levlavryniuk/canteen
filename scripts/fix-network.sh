#!/usr/bin/env bash
set -euo pipefail

PROFILE=${1:-canteen}
KUBECTL="kubectl --context $PROFILE"

IMAGE=$($KUBECTL -n kube-system get ds kindnet -o jsonpath='{.spec.template.spec.containers[0].image}')
docker pull -q "$IMAGE" >/dev/null
minikube -p "$PROFILE" image load "$IMAGE"

for node in $(minikube -p "$PROFILE" node list | awk '{print $1}'); do
  docker exec "$node" sh -c 'f=/etc/cni/net.d/87-podman-bridge.conflist; [ ! -f $f ] || mv $f $f.disabled'
done

$KUBECTL -n kube-system delete pod -l app=kindnet >/dev/null
$KUBECTL -n kube-system rollout status ds/kindnet --timeout=180s
for node in $(minikube -p "$PROFILE" node list | awk '{print $1}'); do
  until docker exec "$node" test -f /etc/cni/net.d/10-kindnet.conflist; do sleep 1; done
done
$KUBECTL wait --for=condition=Ready nodes --all --timeout=180s
$KUBECTL -n kube-system rollout restart deploy/coredns >/dev/null
