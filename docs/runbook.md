# Runbook

All commands assume the repository root and the `canteen` minikube cluster.

## Deploy

```sh
terraform -chdir=terraform apply
scripts/deploy.sh
curl $(minikube -p canteen ip):30080/health
```

`scripts/deploy.sh` is also the way to release a code change. It builds a new image tagged with the current time and performs a rolling update with `maxUnavailable: 0`, so a new pod is ready before an old one stops.

## Roll back

```sh
kubectl --context canteen rollout history deployment/canteen
kubectl --context canteen rollout undo deployment/canteen
kubectl --context canteen rollout status deployment/canteen
```

## Logs

```sh
kubectl --context canteen logs deployment/canteen --tail=100
kubectl --context canteen logs deployment/canteen -f
```

## When it stops working

1. **Are the pods running, and on which nodes?**
   `kubectl --context canteen get pods -o wide` and `kubectl --context canteen get nodes`.
   A `NotReady` node means the pods on it will be unreachable for about 40 seconds before Kubernetes reacts. A node stopped with `minikube node stop` comes back with `minikube -p canteen node start <name>`.
2. **Why is a pod failing?**
   `kubectl --context canteen describe pod <pod>` and `kubectl --context canteen logs <pod>`.
   `ORDER_TOKEN must be set` means the `canteen-secrets` secret is missing. `ImagePullBackOff` or `ErrImageNeverPull` means the image is not on the node: run `scripts/deploy.sh` again.
3. **Does the Service have endpoints?**
   `kubectl --context canteen get endpointslices` should list two pod IPs. No endpoints means no pod is ready. If pods on different nodes have the same IP range, the CNI is wrong: run `scripts/fix-network.sh canteen`.

## Tear down

```sh
terraform -chdir=terraform destroy
```
