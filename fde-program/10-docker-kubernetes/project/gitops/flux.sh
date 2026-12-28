#!/usr/bin/env bash
# Install Flux and tell it which folder of your repository it should keep an eye on.
#
#   ./flux.sh install                                    two small programs in the cluster
#   ./flux.sh watch https://github.com/YOU/YOUR-REPO main [local]
#   ./flux.sh status                                     what did it do last?
#   ./flux.sh now                                        do not wait for the next minute: fetch, apply, and say when it is done
#   ./flux.sh remove
#
# A private repository also needs a key: see the lab.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export KUBECONFIG=${MERIDIAN_KUBECONFIG:-$PWD/../.kubeconfig}
version=v2.10.2 registry=docker.io/fluxcd          # the same images are also on ghcr.io/fluxcd

case ${1:-} in
  install)
    # Only two of its seven parts: one fetches Git, the other one applies it. They need about 100 MB together.
    docker run --rm "$registry/flux-cli:$version" install --registry="$registry" --components=source-controller,kustomize-controller --export | kubectl apply -f - | tail -3
    for d in source-controller kustomize-controller; do kubectl -n flux-system rollout status "deployment/$d" --timeout=120s; done ;;
  watch)
    repo=${2:?Which repository?} branch=${3:-main} overlay=${4:-local}
    folder=$(git rev-parse --show-prefix)                 # this folder, seen from the top of the repository
    sed -e "s|REPOSITORY|$repo|; s|BRANCH|$branch|; s|FOLDER|./${folder%gitops/}k8s/overlays/$overlay|" flux.yaml | kubectl apply -f - ;;
  status)
    kubectl -n flux-system get gitrepository,kustomization -o custom-columns='WHAT:.kind,READY:.status.conditions[?(@.type=="Ready")].status,MESSAGE:.status.conditions[?(@.type=="Ready")].message' ;;
  now)
    at=$(date +%s)
    for what in gitrepository kustomization; do             # first fetch, then apply. And wait until it is done
      kubectl -n flux-system annotate --overwrite "$what/meridian" "reconcile.fluxcd.io/requestedAt=$at" >/dev/null
      kubectl -n flux-system wait "$what/meridian" --for="jsonpath={.status.lastHandledReconcileAt}=$at" --timeout=240s >/dev/null
    done
    "./$(basename "$0")" status ;;
  remove)
    kubectl -n flux-system patch kustomization meridian --type merge -p '{"spec":{"prune":false}}' >/dev/null 2>&1 || true    # otherwise Flux deletes everything it made
    kubectl -n flux-system delete kustomization,gitrepository --all
    docker run --rm "$registry/flux-cli:$version" install --registry="$registry" --components=source-controller,kustomize-controller --export | kubectl delete -f - | tail -1 ;;
  *) sed -n '2,10s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac
