resource "minikube_cluster" "canteen" {
  cluster_name = var.cluster_name
  driver       = "docker"
  nodes        = var.nodes
  cni          = "kindnet"
  cpus         = "2"
  memory       = "2048"
  addons       = ["default-storageclass", "storage-provisioner"]
}

resource "terraform_data" "network_fix" {
  depends_on = [minikube_cluster.canteen]

  provisioner "local-exec" {
    command = "${path.module}/../scripts/fix-network.sh ${var.cluster_name}"
  }
}
