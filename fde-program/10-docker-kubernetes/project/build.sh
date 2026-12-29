#!/usr/bin/env bash
# Build the images.
#
#   ./build.sh                    all five, with the tag "dev"
#   ./build.sh backend            only one
#   TAG=v2 ./build.sh backend     another tag             REPO=ghcr.io/your-name/meridian ./build.sh      for a registry
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
program=$(dirname "$(dirname "$here")")          # the images take files from several modules, so Docker has to see the whole program folder
all=(backend dashboard copilot agent gateway)
for name in "${@:-${all[@]}}"; do
  [[ -f $here/images/$name.Dockerfile ]] || { echo "There is no image \"$name\". There are: ${all[*]}" >&2; exit 1; }
  image=${REPO:-meridian}/$name:${TAG:-dev}
  start=$SECONDS
  # shellcheck disable=SC2086  # BUILD_OPTIONS may hold several options
  docker build --quiet -f "$here/images/$name.Dockerfile" -t "$image" --label "org.opencontainers.image.revision=$(git -C "$here" rev-parse --short HEAD 2>/dev/null || echo unknown)" ${BUILD_OPTIONS:-} "$program" >/dev/null
  printf '%-32s %7s   %3s s\n' "$image" "$(docker image inspect -f '{{.Size}}' "$image" | awk '{ printf "%d MB", $1 / 1000000 }')" "$((SECONDS - start))"
done
