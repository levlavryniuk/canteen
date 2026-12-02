# Architecture

```
                 curl / browser
                       |
                localhost:30080
                       |
 +---------------------------------------- Docker host (one machine) ---+
 |                     |                                                |
 |  canteen-control-plane   (kind node, API server, NodePort 30080)      |
 |                     |  Service "canteen" (NodePort 30080 -> 8080)     |
 |        +------------+------------+                                    |
 |        |                         |                                    |
 |  canteen-worker2           canteen-worker3        canteen-worker      |
 |  pod canteen (replica 1)   pod canteen (replica 2)   (spare)          |
 |                                                                       |
 |  ConfigMap canteen-config   Secret canteen-secrets (ORDER_TOKEN)      |
 +-----------------------------------------------------------------------+

 Terraform (tehcyx/kind)  -> creates the cluster
 scripts/deploy.sh        -> builds the image, kind load, kubectl apply
 GitHub Actions           -> lint, test, image build (nothing pushed)
```

Each node is a Docker container. A topology spread constraint puts the two replicas on different workers. The third worker is spare: when a worker is drained or lost, its pod is rescheduled there.
