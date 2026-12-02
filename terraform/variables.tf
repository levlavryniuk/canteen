variable "cluster_name" {
  type    = string
  default = "canteen"
}

variable "nodes" {
  type    = number
  default = 3
}

variable "kubernetes_version" {
  type    = string
  default = "v1.35.1"
}
