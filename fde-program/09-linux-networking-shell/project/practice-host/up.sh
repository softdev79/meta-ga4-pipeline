#!/usr/bin/env bash
# A Linux server to practise on, in a container.
#
#   ./up.sh            build and start it, then open a terminal on it        ./up.sh shell     open one more terminal
#   ./up.sh down       delete it. The next ./up.sh starts with a fresh one
#
# The project folder is there as /kit (read-only). It needs --privileged, because it has its own systemd and its own firewall.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
case ${1:-up} in
  up)
    docker build -q -t meridian-practice ${BASE:+--build-arg "BASE=$BASE"} "$here" >/dev/null
    docker rm -f practice >/dev/null 2>&1 || true
    groups=(--cgroupns=private)
    if [[ $(docker info --format '{{.CgroupVersion}}') == 1 ]]; then groups=(--cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw); fi      # older Linux
    docker run -d --name practice --hostname shop-1 --privileged "${groups[@]}" --tmpfs /run --tmpfs /tmp:exec -v "$(dirname "$here"):/kit:ro" meridian-practice >/dev/null
    for _ in {1..50}; do [[ $(docker exec practice systemctl is-system-running 2>/dev/null) =~ running|degraded ]] && break; sleep 0.2; done
    echo "The server \"shop-1\" is running. You are root on it. Leave it with: exit"
    if [[ -t 0 ]]; then exec docker exec -it -w /kit practice bash; fi ;;
  shell) exec docker exec -it -w /kit practice bash ;;
  down) docker rm -f practice >/dev/null && echo "Deleted." ;;
  *) sed -n '2,/^set/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2 ;;
esac
