#!/usr/bin/env bash
# Put Meridian on the EKS cluster. It takes the images of a release that ../release.sh has brought to your registry.
#
#   ./deploy.sh up NUMBER      start it, and open the door on http://localhost:8088
#   ./deploy.sh down           take it away again. Do this BEFORE "terraform destroy": the disks belong to Kubernetes, Terraform does not know them
#
# You need kubectl, helm and the aws command.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export KUBECONFIG=$PWD/.kubeconfig AWS_PAGER=                      # our own file, so that no other cluster is ever touched by mistake
region=${AWS_REGION:-us-east-1}
aws eks update-kubeconfig --region "$region" --name meridian-eks --kubeconfig "$KUBECONFIG" >/dev/null

case ${1:-} in
  up)
    tag=${2:?Which release? See ../release.sh --list}
    account=$(aws sts get-caller-identity --query Account --output text)
    registry=$account.dkr.ecr.$region.amazonaws.com/meridian-live
    # k3s had a front door built in, EKS has none. ClusterIP: no load balancer, because that would cost 2 cents an hour more
    helm upgrade --install traefik traefik --repo https://traefik.github.io/charts -n kube-system --set service.type=ClusterIP --wait >/dev/null
    kubectl apply -f ../../../10-docker-kubernetes/project/k8s/base/namespace.yaml
    if ! kubectl -n meridian get secret meridian >/dev/null 2>&1; then
      kubectl -n meridian create secret generic meridian --from-env-file=<(
        for key in POSTGRES_PASSWORD JWT_SECRET WEBHOOK_SECRET DEMO_PASSWORD SWIFTSHIP_KEY DESKPOINT_SECRET; do echo "$key=$(openssl rand -hex 20)"; done)
    fi
    kubectl -n meridian delete job prepare --ignore-not-found
    kubectl kustomize k8s | sed -E "s|image: meridian/([a-z]+)$|image: $registry/\1:$tag|" | kubectl apply -f -
    kubectl -n meridian wait --for=condition=complete job/prepare --timeout=300s
    for name in $(kubectl -n meridian get deployments -o name); do kubectl -n meridian rollout status "$name" --timeout=300s; done
    echo "User priya, password $(kubectl -n meridian get secret meridian -o jsonpath='{.data.DEMO_PASSWORD}' | base64 -d). Open http://localhost:8088   (Ctrl-C closes the door, Meridian goes on)"
    kubectl -n kube-system port-forward svc/traefik 8088:80 ;;
  down)
    kubectl delete namespace meridian --ignore-not-found --timeout=300s        # also deletes the disks
    helm uninstall traefik -n kube-system --ignore-not-found
    echo "disks that are left: $(aws ec2 describe-volumes --region "$region" --filters Name=tag:kubernetes.io/cluster/meridian-eks,Values=owned Name=status,Values=available --query 'length(Volumes)')"
    echo "Now: terraform destroy" ;;
  *) sed -n '2,8s/^# \{0,1\}//p' "$0"; exit 2 ;;
esac
