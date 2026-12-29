#!/usr/bin/env bash
# GitOps in 15 lines, to understand the idea. Real tools (Flux, Argo CD) do the same thing, but safer and with more comfort.
#
#   ./tiny-gitops.sh https://github.com/YOU/YOUR-REPO main path/to/k8s/overlays/local
#
# Git says how the cluster should look. This program compares all the time and repairs every difference. Two things follow from that:
#   - a release is a commit, and "undo" is git revert
#   - whoever changes something by hand in the cluster finds it changed back a few seconds later
set -euo pipefail
repo=$1 branch=$2 path=$3
copy=$(mktemp -d); trap 'rm -rf "$copy"' EXIT
git clone -q --depth 1 -b "$branch" "$repo" "$copy"
while true; do
  git -C "$copy" fetch -q --depth 1 origin "$branch"
  git -C "$copy" reset -q --hard FETCH_HEAD
  if difference=$(kubectl diff -k "$copy/$path" 2>/dev/null); then
    echo "$(date +%T)  $(git -C "$copy" log -1 --format='%h %s')  -> nothing to do"
  else                                                                   # kubectl diff ends with 1 when it found a difference
    echo "$(date +%T)  $(git -C "$copy" log -1 --format='%h %s')  -> repairing:"
    grep -E '^[+-] ' <<<"$difference" | grep -vE 'generation|resourceVersion' | sed 's/^/          /' || true
    kubectl apply -k "$copy/$path" >/dev/null
  fi
  sleep "${EVERY:-10}"
done
