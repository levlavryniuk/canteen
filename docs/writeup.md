# Write-up

Repository: https://github.com/levlavryniuk/canteen

I chose the local track: a 4-node kind cluster (one control plane, three workers) on one machine, where each node is a Docker container. It costs nothing, and the scheduler, Service and probes behave the same way as on a managed cluster. I picked kind over minikube because the Terraform provider for minikube left a stray CNI config active, which gave pods on different nodes the same IP range. That needed a fix script. The kind provider needs no workaround.

The application is a small service I wrote for this assignment. It is not reused from another course.

## Container

The image is `oven/bun:1-alpine` plus the source, 175 MB. Most of that is the Bun runtime. To keep it small I used the Alpine base, copied in only `src/`, and installed no dev dependencies or build tools. The `.dockerignore` keeps tests, Terraform, manifests and `.git` out of the build context.

I didn't use a multi-stage build because nothing needs building: Bun runs the TypeScript directly. I tried a two-stage build with `bun build --compile` onto plain Alpine and got 171 MB, since the binary embeds the runtime. That saved 4 MB for an extra stage, so I dropped it.

The container runs as the unprivileged `bun` user (uid 1000). Configuration comes from environment variables, and `ORDER_TOKEN` is required: the process exits at start without it. `docker compose up --build` starts the service locally. The app has no database (orders are in memory), so compose starts only the app.

## Pipeline

`.github/workflows/ci.yml` runs on every push and pull request. It has three jobs, `lint` (type check), `test` and `image`, each with `needs:` on the one before. Bun's package cache is keyed on the lockfile hash, and the Docker build uses the GitHub Actions layer cache. The test report is uploaded with `if: always()`.

- Green run on `main`, after the merge of PR #1: https://github.com/levlavryniuk/canteen/actions/runs/46934566663
- Red run: https://github.com/levlavryniuk/canteen/actions/runs/46930050695. I pushed a test for ordering tea before the menu had tea. `lint` passed, `test` failed, the report artifact was still uploaded, and `image` was skipped because of `needs:`.
- Green run that fixed it: https://github.com/levlavryniuk/canteen/actions/runs/46930359841
- Pull request with a review comment, merged: https://github.com/levlavryniuk/canteen/pull/1

The brief asks for the image to be pushed to GHCR on `main`. I chose not to. The cluster runs the image built locally and loaded with `kind load`, so nothing needs a registry, and a push would add a credential and a public package with no benefit here. The `image` job builds the Dockerfile on every push to show that it builds, and stops there.

## Terraform

`terraform/` defines the cluster with the `tehcyx/kind` provider. The cluster name and worker count are variables, and the cluster name and API address are outputs. One resource creates the whole cluster, with no scripts and no credentials. State is local.

- `docs/evidence/terraform-apply.txt`: apply from nothing.
- `docs/evidence/terraform-plan-no-changes.txt`: a second plan that reports "No changes".
- `docs/evidence/terraform-destroy.txt`: teardown.

The kind provider prints the cluster's client key and certificates when it destroys a cluster. I redacted them in the destroy file, but earlier commits (and the earlier minikube evidence) still contain the real values. They belong to clusters that have since been destroyed, so they open nothing. That is the rotation.

## Kubernetes

| Choice | Reason |
|---|---|
| 2 replicas | the smallest number that survives losing one |
| topology spread, one per node, `DoNotSchedule` | losing one node can't take out both pods |
| rolling update `maxUnavailable: 0`, `maxSurge: 1` | a new pod is ready before an old one stops |
| PodDisruptionBudget `minAvailable: 1` | a drain can't remove the last pod |
| readiness and liveness on `/health` | the service has no dependencies, so one endpoint is enough |
| `preStop` sleep of 3 s and a SIGTERM handler | the Service stops routing to the pod before it stops, and the process exits at once instead of waiting for SIGKILL |
| requests 25m CPU / 32Mi, limits 250m / 128Mi | measured at idle: about 5 MiB and 0.01% CPU per pod, and the limits leave room for bursts |
| ConfigMap `canteen-config`, Secret `canteen-secrets` | the name and port are configuration; the token is created by `deploy.sh` on the first run and never committed |
| NodePort 30080 | reachable on the node IP without an ingress controller |

Orders live in the memory of the pod that took them. Each replica has its own list, `GET /orders` shows only the answering pod's orders, and a restarted pod starts empty. That comes from the in-memory design, and Kubernetes can't fix it.

## Failover

`scripts/failover.sh` sends ten requests a second to `/health` through NodePort 30080, which is mapped to the control-plane container. The output is in `docs/evidence/`.

| Failure | Requests | Failed |
|---|---|---|
| `kubectl drain` of a worker | 941 | 0 |
| delete one pod | 937 | 0 |
| rolling restart | 919 | 0 |
| `docker stop` a worker | 481 | 48, over about 60 s |

A drain or a rollout is announced, so the endpoint is removed first and no request fails. A stopped node is silent. Kubernetes waits 40 s (the default) before marking it NotReady, and until then about half the requests go to the dead pod. Lowering `node-monitor-grace-period` on the controller manager would shorten the window. I left it at the default.

## Single points of failure

1. Orders are in memory, so they are lost on restart and not shared between replicas.
2. There is one control-plane node, and `localhost:30080` is mapped to it. If it stops, the demo address stops and nothing is rescheduled.
3. Everything runs on one machine and one Docker daemon, so a node failure here is a simulation.
4. An unannounced node loss costs about 40 s of failed requests.
5. The secret is an ordinary Kubernetes Secret, not encrypted at rest.
6. The service speaks plain HTTP. TLS would go on the load balancer or an ingress.

## Cost estimate

This runs on a laptop and costs nothing. On AWS the same design would be an EKS control plane at $0.10 an hour (about $73 a month), two t3.small workers in two zones at $0.0208 an hour each (about $30 together), and an Application Load Balancer at $0.0225 an hour plus capacity units (about $16 idle, closer to $20 to $25 with a public IPv4 address per zone). That comes to roughly $125 a month. These are us-east-1 on-demand list prices from AWS's pricing pages, and they leave out data transfer. The first thing I would cut is the managed control plane: two small instances in two zones behind the load balancer would run this service for about $50 a month.
