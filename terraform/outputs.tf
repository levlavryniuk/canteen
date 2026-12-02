output "cluster_name" {
  value = minikube_cluster.canteen.cluster_name
}

output "api_server" {
  value = minikube_cluster.canteen.host
}
