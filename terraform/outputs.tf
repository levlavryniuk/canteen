output "cluster_name" {
  value = kind_cluster.canteen.name
}

output "api_server" {
  value = kind_cluster.canteen.endpoint
}
