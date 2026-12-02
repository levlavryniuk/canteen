# Canteen

A small pre-order service for a campus canteen, used as the application for a DevOps final project: Docker, GitHub Actions, Terraform, and a 3-node minikube cluster that keeps serving when a node is lost.

Orders are kept in memory. There is no database.

## Endpoints

| Method | Path | |
|---|---|---|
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

## Run on minikube

Needs Docker, minikube, kubectl, Terraform and openssl.

```sh
terraform -chdir=terraform init
terraform -chdir=terraform apply
scripts/deploy.sh
curl $(minikube -p canteen ip):30080/health
```

`terraform apply` creates a 3-node cluster named `canteen` and then runs `scripts/fix-network.sh`, which works around two problems with minikube on this machine: the nodes cannot pull the CNI image because the host resolver does not listen on minikube's network, and the Terraform provider leaves a generic bridge CNI config active, which gives pods on different nodes the same IP range.

`scripts/deploy.sh` builds the image, loads it into the nodes, creates the `canteen-secrets` secret with a random token on first run, and applies `k8s/`. Nothing is pushed to a registry.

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
terraform/   minikube cluster
scripts/     deploy, failover, network fix
docs/        product definition, runbook, write-up, evidence
```
