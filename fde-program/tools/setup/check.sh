#!/usr/bin/env bash
# Is my computer ready? Shows every tool, its version, and the module that needs it. Changes nothing.
missing=0
newer() { [ "$(printf '%s\n%s\n' "$1" "$2" | sort -t. -k1,1n -k2,2n -k3,3n | head -1)" = "$1" ]; }          # is $2 at least $1?
row() {                                                                        # name, needed version, module, command that shows the version
  local found; found=$(eval "$4" 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -1)
  if [ -z "$found" ]; then printf 'FIX   %-11s not found, needed from Module %s\n' "$1" "$3"; missing=$((missing + 1))
  elif newer "$2" "$found"; then printf 'ok    %-11s %s\n' "$1" "$found"
  else printf 'FIX   %-11s %s is too old, you need %s from Module %s\n' "$1" "$found" "$2" "$3"; missing=$((missing + 1)); fi
}
row Python    3.11  1  "python3 --version"
row Git       2.30  1  "git --version"
row Docker    24.0  1  "docker --version"
row Compose   2.20  10 "docker compose version"
row Node      22.0  4  "node --version"
row jq        1.6   9  "jq --version"
row openssl   3.0   9  "openssl version"
row "AWS CLI" 2.32  11 "aws --version"
row Terraform 1.15  11 "terraform version"
row kubectl   1.35  10 "kubectl version --client"

if command -v docker >/dev/null && ! docker info >/dev/null 2>&1; then
  echo "FIX   Docker is installed, but it does not answer. Start Docker Desktop, or: sudo service docker start"; missing=$((missing + 1))
fi
if [ -r /proc/meminfo ]; then
  gb=$(awk '/MemTotal/ {printf "%.0f", $2 / 1048576}' /proc/meminfo)
  if [ "$gb" -ge 8 ]; then echo "ok    memory      $gb GB"; else echo "note  memory      $gb GB. Enough for most labs. For Module 10 use the workbench (00-start-here/04-workbench.md)"; fi
fi
free=$(df -Pk . | awk 'NR==2 {printf "%.0f", $4 / 1048576}')
if [ "$free" -ge 20 ]; then echo "ok    free disk   $free GB"; else echo "note  free disk   $free GB. 20 GB are comfortable"; fi
echo
if [ "$missing" = 0 ]; then echo "Ready."; else echo "$missing to repair. On the first day you need only Python and Git."; exit 1; fi
