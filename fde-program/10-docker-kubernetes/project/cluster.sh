#!/usr/bin/env bash
# A real Kubernetes on your own computer. It is k3s, the same program we install on the AWS server later, here inside one Docker container.
#
#   ./cluster.sh up          start the cluster (about 30 seconds)
#   ./cluster.sh load [TAG]  copy the images you built into the cluster (the cluster cannot see the images of your Docker)
#   ./cluster.sh deploy      secrets, database, all services. Then open http://localhost:8088
#   ./cluster.sh down        delete the cluster and everything in it
#
# kubectl needs to know which cluster you mean:   export KUBECONFIG=$PWD/.kubeconfig
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
name=meridian-k3s
export KUBECONFIG=${MERIDIAN_KUBECONFIG:-$PWD/.kubeconfig}      # not your normal KUBECONFIG: that could be the cluster of your company
images=(backend dashboard copilot agent gateway)

up() {
  if docker inspect $name >/dev/null 2>&1; then docker start $name >/dev/null; else
    # --privileged: this container runs other containers inside itself. Fine on your laptop, never on a server.
    # shellcheck disable=SC2086  # K3S_OPTIONS may hold several options
    docker run -d --name $name --hostname meridian --privileged --tmpfs /run --tmpfs /var/run -v $name:/var/lib/rancher/k3s \
      -p 127.0.0.1:8088:80 -p 127.0.0.1:6443:6443 "${K3S_IMAGE:-rancher/k3s:v1.37.4-k3s1}" server --tls-san 127.0.0.1 ${K3S_OPTIONS:-} >/dev/null
  fi
  echo "Waiting for Kubernetes ..."
  for _ in $(seq 60); do docker exec $name kubectl get --raw /readyz >/dev/null 2>&1 && break; sleep 1; done
  (umask 077 && docker exec $name cat /etc/rancher/k3s/k3s.yaml >"$KUBECONFIG")      # whoever has this file is the boss of the cluster
  for _ in $(seq 60); do kubectl get node meridian >/dev/null 2>&1 && break; sleep 1; done
  kubectl wait --for=condition=Ready node/meridian --timeout=60s >/dev/null
  kubectl get nodes
  echo "Now type:   export KUBECONFIG=$KUBECONFIG"
}

load() {
  local tag=${1:-dev} list=()
  for i in "${images[@]}"; do docker image inspect "meridian/$i:$tag" >/dev/null 2>&1 && list+=("meridian/$i:$tag"); done
  [[ ${#list[@]} -gt 0 ]] || { echo "There are no images with the tag $tag. Run: TAG=$tag ./build.sh" >&2; exit 1; }
  docker save "${list[@]}" | docker exec -i $name ctr -n k8s.io images import - >/dev/null
  printf 'loaded %s\n' "${list[@]}"
}

deploy() {
  [[ -f .env ]] || ./secrets.sh
  kubectl apply -f k8s/base/namespace.yaml
  kubectl -n meridian create secret generic meridian --from-env-file=.env --dry-run=client -o yaml | kubectl apply -f -
  kubectl -n meridian delete job prepare --ignore-not-found >/dev/null     # a Job that has run cannot be changed, only made again
  kubectl apply -k "k8s/overlays/${OVERLAY:-local}"
  kubectl -n meridian rollout status statefulset/db --timeout=120s
  for d in api dashboard copilot agent partners gateway; do kubectl -n meridian rollout status "deployment/$d" --timeout=180s; done
  echo "Open ${URL:-http://localhost:8088} and log in as priya with the password $(grep DEMO .env | cut -d= -f2)"
}

down() {
  docker rm -f $name >/dev/null 2>&1 || true
  docker volume rm $name >/dev/null 2>&1 || true
  rm -f "$KUBECONFIG"
  echo "The cluster is gone."
}

case ${1:-} in
  up | down | deploy) "$1" ;;
  load) load "${2:-}" ;;
  *) sed -n '2,9s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac
