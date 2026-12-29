#!/usr/bin/env bash
# Look for known holes in everything we did not write ourselves, and for secrets in everything we did.
#
#   ./scan.sh              all of it (the first time about 3 minutes, it downloads a list of known holes)
#   ./scan.sh python       packages of our Python services      (pip-audit)
#   ./scan.sh node         packages of the dashboard            (npm audit)
#   ./scan.sh images       the container images on this computer (Trivy)
#   ./scan.sh config       Dockerfiles, Kubernetes and Terraform (Trivy)
#   ./scan.sh secrets      passwords and keys in the Git history (gitleaks)
#   ./scan.sh hook         look for secrets before every commit from now on
#   ./scan.sh parts        writes the list of all parts of an image (SBOM) into the folder "runs"
#
# Exit code 1 = something was found. Needs Docker, Python and Node.js. Nothing leaves your computer except the names of public packages.
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")" || exit
program=$(realpath ../../..)
# A scanner reads everything, so attackers like to poison it. It happened to Trivy in March 2026: somebody moved the names of the versions to a bad program.
# A name can be moved, a fingerprint (sha256) cannot. To change the version: docker pull, docker inspect, and change both here on purpose.
trivy=${TRIVY:-aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36}
gitleaks=${GITLEAKS:-zricethezav/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f}
bad=()

title() { printf '\n== %s\n' "$*"; }

python_packages() {
  title "Python packages"
  command -v pip-audit >/dev/null || { echo "First: pip install pip-audit" >&2; bad+=(python); return; }
  for file in "$program"/10-docker-kubernetes/project/images/requirements/*.txt; do
    printf '%-14s ' "$(basename "$file" .txt)"
    pip-audit -r "$file" --no-deps --disable-pip --progress-spinner off 2>/dev/null || true
  done | tee runs/python.txt
  # pip-audit says so in its last line. We look at the text, because one bad file must not hide the next one.
  grep -qE "^Name|Found [0-9]+ known" runs/python.txt && bad+=(python)
}

node_packages() {
  title "Packages of the dashboard (only what the visitors get)"
  (cd "$program/04-ops-dashboard/project" && npm audit --omit=dev --audit-level=high) || bad+=(node)
}

in_docker() {
  # shellcheck disable=SC2086  # TRIVY_OPTIONS may hold several options, for example for a company proxy
  docker run --rm -v meridian-trivy:/root/.cache -v "$program:/program:ro" -v "$PWD:/out" -v /var/run/docker.sock:/var/run/docker.sock ${TRIVY_OPTIONS:-} "$trivy" "$@"
}

images() {
  title "Container images: high and critical holes that can be repaired today"
  for name in backend copilot agent gateway dashboard; do
    docker image inspect "meridian/$name:${TAG:-dev}" >/dev/null 2>&1 || { echo "meridian/$name:${TAG:-dev} does not exist here. Build it with 10-docker-kubernetes/project/build.sh"; continue; }
    in_docker image --quiet --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed --ignorefile /out/accepted.yaml --exit-code 1 "meridian/$name:${TAG:-dev}" || bad+=("image:$name")
  done
}

config() {
  title "Dockerfiles, Kubernetes, Terraform"
  in_docker config --quiet --severity HIGH,CRITICAL --ignorefile /out/accepted.yaml --exit-code 1 --skip-dirs '**/node_modules' --skip-dirs '**/.terraform' --skip-dirs '**/build' --skip-dirs '**/runs' /program || bad+=(config)
}

secrets() {
  local repo
  if repo=$(git -C "$program" rev-parse --show-toplevel 2>/dev/null); then
    title "Secrets in everything that was ever committed (a deleted file is still in the history)"
    docker run --rm -v "$repo:/repo:ro" -v "$PWD:/out:ro" "$gitleaks" git /repo --log-opts="--all -- $(realpath --relative-to="$repo" "$program")" --config /out/gitleaks.toml --redact --no-banner || bad+=(secrets)
  else
    title "Secrets in our files"
    docker run --rm -v "$program:/program:ro" -v "$PWD:/out:ro" "$gitleaks" dir /program --config /out/gitleaks.toml --redact --no-banner || bad+=(secrets)
  fi
}

hook() {   # runs before every commit. A secret that never gets into Git is a secret that nobody has to change
  local place
  place=$(git -C "$program" rev-parse --git-path hooks/pre-commit) && place=$(cd "$program" && realpath "$place")
  [[ -e $place ]] && { echo "$place exists already. Add this line yourself: $PWD/scan.sh before-commit"; return; }
  printf '#!/bin/sh\nexec "%s/scan.sh" before-commit\n' "$PWD" >"$place" && chmod +x "$place" && echo "Written: $place"
}

before-commit() {
  docker run --rm -v "$(git -C "$program" rev-parse --show-toplevel):/repo:ro" -v "$PWD:/out:ro" "$gitleaks" git /repo --staged --config /out/gitleaks.toml --redact --no-banner --log-level error ||
    { echo "This commit contains something that looks like a secret. Take it out: git restore --staged FILE" >&2; exit 1; }
  exit 0
}

parts() {
  title "All parts of an image (SBOM)"
  in_docker image --quiet --format cyclonedx --output /out/runs/parts-backend.json "meridian/backend:${TAG:-dev}" && python3 -c "
import json; parts = json.load(open('runs/parts-backend.json'))['components']; print(len(parts), 'parts, for example', ', '.join(p['name'] + ' ' + p.get('version', '') for p in parts[:4]))"
}

mkdir -p runs
case ${1:-all} in
  python) python_packages ;;
  node) node_packages ;;
  hook | before-commit) "$1"; exit ;;
  images | config | secrets | parts) "$1" ;;
  all) python_packages; node_packages; images; config; secrets ;;
  *) sed -n '2,14p' "$0"; exit 2 ;;
esac
echo
if [[ ${#bad[@]} -gt 0 ]]; then echo "Look at: ${bad[*]}"; exit 1; fi
echo "Nothing found."
