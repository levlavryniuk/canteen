# Write-up

Repository: https://github.com/levlavryniuk/canteen

Track: local, a 4-node kind cluster (one control plane, three workers) on one machine; each node is a Docker container. It costs nothing and has the same scheduler, Service and probe behaviour as a managed cluster.

## Container

- Image `oven/bun:1-alpine` plus the source: 175 MB. Most of that is the Bun runtime. To keep it small: Alpine base, only `src/` copied in (no dev dependencies, tests, manifests or `.git`), no build tools. There is nothing to build, so a single stage is enough. I tried a two-stage build with `bun build --compile` onto plain Alpine: 171 MB, because the binary embeds the runtime, so it was not worth the extra stage; the `.dockerignore` keeps tests, Terraform, manifests and `.git` out of the build context.
- Runs as the unprivileged `bun` user (uid 1000).
- Configuration is environment variables. `ORDER_TOKEN` is required and the process exits at start without it.
- `docker compose up --build` starts the service locally. The app has no database (orders are in memory), so compose starts only the app.

## Pipeline

`.github/workflows/ci.yml`, on every push and pull request: `lint` (type check), then `test`, then `image`, each with `needs:` on the previous one. Bun's package cache is cached on the lockfile hash and the Docker build uses the GitHub Actions layer cache. The test report is uploaded with `if: always()`. The image job builds the Dockerfile and does not push it anywhere.

Evidence:

- Green run on `main`: https://github.com/levlavryniuk/canteen/actions/runs/46928899705
- Red run: https://github.com/levlavryniuk/canteen/actions/runs/46930050695. A test for ordering tea was pushed before the menu had tea. `lint` passed, `test` failed, the report artifact was still uploaded, and `image` was skipped because of `needs:`.
- Green run that fixed it: https://github.com/levlavryniuk/canteen/actions/runs/46930359841
- Pull request: https://github.com/levlavryniuk/canteen/pull/1 (the two commits above, reviewed and merged).

The brief asks for the image to be pushed to GHCR on `main`. I chose not to publish images: the cluster runs the image built locally and loaded with `kind load`, so nothing needs a registry, and a push would add a credential and a public package for no benefit here. The `image` job builds the Dockerfile on every push to prove it builds, and stops there.

## Terraform

`terraform/` defines the cluster with the `tehcyx/kind` provider: cluster name and worker count are variables, the cluster name and API address are outputs. One resource creates the whole cluster, with no scripts. There are no credentials. State is local.

- `docs/evidence/terraform-apply.txt`: apply from nothing.
- `docs/evidence/terraform-plan-no-changes.txt`: re-plan, "No changes".
- `docs/evidence/terraform-destroy.txt`: teardown. The kind provider prints the cluster's client key and certificates in this output. They are redacted in the file, but earlier commits (and the earlier minikube evidence) contain the real values. Those belong to clusters that have since been destroyed, so they open nothing; this is the rotation.

## Kubernetes

| Choice | Reason |
|---|---|
| 2 replicas | the smallest number that survives losing one |
| topology spread, one per node, `DoNotSchedule` | killing one node cannot take out both pods |
| rolling update `maxUnavailable: 0`, `maxSurge: 1` | a new pod is ready before an old one stops |
| PodDisruptionBudget `minAvailable: 1` | a drain cannot remove the last pod |
| readiness and liveness on `/health` | the service has no dependencies, so one endpoint is enough |
| `preStop` sleep 3 and a SIGTERM handler | the Service stops routing before the pod stops, and the process exits immediately instead of waiting for SIGKILL |
| requests 25m CPU / 32Mi, limits 250m / 128Mi | measured at idle: about 5 MiB and 0.01% CPU per pod; limits leave room for bursts |
| ConfigMap `canteen-config`, Secret `canteen-secrets` | name and port are configuration; the token is created by `deploy.sh` on the first run and never committed |
| NodePort 30080 | reachable on the node IP without an ingress controller |

State: orders live in the memory of the pod that took them. Each replica has its own list, `GET /orders` shows only the answering pod's orders, and a restarted pod starts empty. This is a limitation of the in-memory design, not something Kubernetes can fix.

## Failover

`scripts/failover.sh` sends ten requests a second to `/health` through NodePort 30080, which is mapped to the control-plane container. Output is in `docs/evidence/`.

| Failure | Requests | Failed |
|---|---|---|
| `kubectl drain` of a worker | 941 | 0 |
| delete one pod | 937 | 0 |
| rolling restart | 919 | 0 |
| `docker stop` a worker | 481 | 48, over about 60 s |

A drain or a rollout is announced, so the endpoint is removed first. A stopped node is silent: Kubernetes waits 40 s (the default) before marking it NotReady, and until then about half the requests go to the dead pod. The window can be shortened by lowering `node-monitor-grace-period` on the controller manager; it was left at the default.

## Single points of failure

1. Orders are in memory: lost on restart, not shared between replicas.
2. One control-plane node, which is also where `localhost:30080` is mapped. If it stops, the demo address stops and nothing is rescheduled.
3. One machine and one Docker daemon: node failure here is a simulation.
4. About 40 s of failed requests on an unannounced node loss.
5. The secret is an ordinary Kubernetes Secret, not encrypted at rest.
6. The service speaks plain HTTP. TLS would go on the load balancer or an ingress.

## Cost estimate

It runs on a laptop and costs nothing. On AWS the same design would be an EKS control plane (about $73 a month), two t3.small workers in two zones (about $30), and an Application Load Balancer (about $20): roughly $125 a month, from memory of list prices, to be checked. The first thing to cut is the control plane: two small instances in two zones behind the load balancer would run this service for about $50.
