#!/usr/bin/env bash
# Build all images, send them to a registry, and write the new version into Git. The workflow calls this, and you can call it yourself.
#
#   REPO=ghcr.io/your-name/meridian ./release.sh [TAG]        TAG: without it, the short number of the commit
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
export REPO=${REPO:?For example ghcr.io/your-name/meridian}
REPO=${REPO,,}                                                      # a registry accepts only small letters
export TAG=${1:-$(git rev-parse --short=10 HEAD)}                   # never "latest": nobody can say afterwards what that was
images=(backend dashboard copilot agent gateway)
./build.sh
for i in "${images[@]}"; do docker push --quiet "$REPO/$i:$TAG" >/dev/null; echo "sent $REPO/$i:$TAG"; done
file=k8s/overlays/registry/kustomization.yaml
for i in "${images[@]}"; do sed -i "s|{name: meridian/$i, .*|{name: meridian/$i, newName: $REPO/$i, newTag: $TAG}|" "$file"; done
sed -i "s|newTag: \([0-9]*e*[0-9]*\)}|newTag: \"\1\"}|" "$file"     # a commit number like 12345678 must stay a text
echo "$file now says $TAG"
