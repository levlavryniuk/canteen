# Canteen

A small pre-order service for a campus canteen, used as the application for a DevOps final project: Docker, GitHub Actions, Terraform, and a 4-node kind cluster that keeps serving when a node is lost.

Orders are kept in memory. There is no database.

## Endpoints

| Method | Path | |
| --- | --- | --- |
| GET | /health | liveness and readiness, returns the pod name |
| GET | /menu | canteen name and menu |
| GET | /orders | orders held by the pod that answered |
| POST | /orders | `{"item": "soup"}`, needs `Authorization: Bearer $ORDER_TOKEN` |

## Run locally

```sh
bun install
ORDER_TOKEN=dev bun run start
bun test
bun run lint
```

With Docker:

```sh
docker compose up --build
curl localhost:8080/menu
```

## Run on kind

Needs Docker, kind, kubectl, Terraform and openssl.

```sh
terraform -chdir=terraform init
terraform -chdir=terraform apply
kubectl --context kind-canteen create secret generic canteen-secrets --from-literal=ORDER_TOKEN=$(openssl rand -hex 16)
kubectl --context kind-canteen apply -f k8s/
scripts/deploy.sh
curl localhost:30080/health
```

`terraform apply` creates a cluster named `canteen` with one control-plane node and three workers, and maps NodePort 30080 on the control-plane container to `localhost:30080`.

`scripts/deploy.sh` builds the image, loads it into the nodes with `kind load`, and points the Deployment at it with `kubectl set image`. `k8s/` is applied once by hand because the manifest holds no image tag; the `canteen-secrets` secret is created once by hand (the command above), so the token never touches the repository.

Tear down with `terraform -chdir=terraform destroy`.

## Failure demos

```sh
scripts/failover.sh drain
scripts/failover.sh pod
scripts/failover.sh rollout
scripts/failover.sh kill
```

Each one sends ten requests a second to `/health` while the failure happens and prints how many failed.

## Layout

```
src/         service and tests
Dockerfile   image
k8s/         ConfigMap, Deployment, PodDisruptionBudget, Service
terraform/   kind cluster
scripts/     deploy, failover
docs/        product definition, runbook, write-up, evidence
```
