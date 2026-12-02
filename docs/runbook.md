# Runbook

All commands assume the repository root and the `canteen` kind cluster.

## Deploy

```sh
terraform -chdir=terraform apply
scripts/deploy.sh
curl localhost:30080/health
```

`scripts/deploy.sh` creates the secret on the first run and keeps it afterwards. `scripts/deploy.sh` is also how a code change is released: change the tag in `k8s/deployment.yaml` (for example `canteen:1.0` to `canteen:1.1`), then run the script. It builds that tag and does a rolling update with `maxUnavailable: 0`, so a new pod is ready before an old one stops. If the tag is not changed, nothing rolls: the pods keep running the old image.

To read the order token (needed for `POST /orders`):

```sh
kubectl --context kind-canteen get secret canteen-secrets -o jsonpath='{.data.ORDER_TOKEN}' | base64 -d
```

## Roll back

```sh
kubectl --context kind-canteen rollout history deployment/canteen
kubectl --context kind-canteen rollout undo deployment/canteen
kubectl --context kind-canteen rollout status deployment/canteen
```

## Logs

```sh
kubectl --context kind-canteen logs deployment/canteen --tail=100
kubectl --context kind-canteen logs deployment/canteen -f
```

## When it stops working

1. **Are the pods running, and on which nodes?**
   `kubectl --context kind-canteen get pods -o wide` and `kubectl --context kind-canteen get nodes`.
   Pods on a `NotReady` node stay unreachable for about 40 seconds before Kubernetes reacts. A node stopped with `docker stop canteen-worker3` comes back with `docker start canteen-worker3`.
2. **Why is a pod failing?**
   `kubectl --context kind-canteen describe pod <pod>` and `kubectl --context kind-canteen logs <pod>`.
   `ORDER_TOKEN must be set` means the `canteen-secrets` secret is missing. `ErrImageNeverPull` or `ImagePullBackOff` means the image is not on the node: run `scripts/deploy.sh` again.
3. **Does the Service have endpoints?**
   `kubectl --context kind-canteen get endpointslices` should list two pod IPs. No endpoints means no pod is ready.

## Tear down

```sh
terraform -chdir=terraform destroy
```
