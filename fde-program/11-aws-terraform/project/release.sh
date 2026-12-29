#!/usr/bin/env bash
# Bring a version of Meridian to the live server.
#
#   ./release.sh             build the images, send them, start them. The number of the release is the short number of the commit
#   ./release.sh NUMBER      start a release that exists already. This is also how you go back
#   ./release.sh --list      which releases are there?
#
# On your computer it asks Terraform where everything is. In GitHub Actions the same values come from the variables of the repository.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
kitchen=$here/../../10-docker-kubernetes/project                         # the Dockerfiles are in Module 10

if [[ -z ${REGISTRY:-} ]]; then
  eval "$(terraform -chdir="$here/live" output -json release | python3 -c '
import json, shlex, sys
for name, value in json.load(sys.stdin).items():
    print(f"export {name}={shlex.quote(value or str())}")')"
fi
export AWS_REGION=${REGION:?} AWS_PAGER=
: "${REGISTRY:?}" "${BUCKET:?}" "${DOCUMENT:?}" "${SERVER:?}"

exists() { aws s3api head-object --bucket "$BUCKET" --key "releases/$1.yaml" >/dev/null 2>&1; }

if [[ ${1:-} == --list ]]; then
  # shellcheck disable=SC2016  # these backticks belong to the query language of the aws command
  aws s3api list-objects-v2 --bucket "$BUCKET" --prefix releases/ --query 'reverse(sort_by(Contents || `[]`, &LastModified))[:10].[LastModified, Key]' --output text | sed 's|releases/||; s|\.yaml$||'
  exit
fi

tag=${1:-$(git -C "$here" rev-parse --short=10 HEAD)}
[[ $tag =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,39}$ ]] || { echo "\"$tag\" cannot be the number of a release." >&2; exit 2; }

if exists "$tag"; then
  echo "Release $tag exists already, so I only start it."
elif [[ -n ${1:-} ]]; then
  echo "There is no release \"$tag\". Look with: ./release.sh --list" >&2; exit 1
else
  if [[ -n $(git -C "$here" status --porcelain -- ../..) ]]; then
    echo "You changed files and did not commit them. Then nobody could say later what is in release $tag. Commit first." >&2; exit 1
  fi
  aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRY" >/dev/null
  TAG=$tag REPO=$REGISTRY/$SERVER "$kitchen/build.sh"
  for image in backend dashboard copilot agent gateway; do docker push --quiet "$REGISTRY/$SERVER/$image:$tag" >/dev/null & done
  for job in $(jobs -p); do wait "$job"; done                            # one after the other, so that a failed one is noticed
  echo "The images are in the registry."
  file=$(mktemp)
  kubectl kustomize "$here/k8s" | sed -E "s|image: meridian/([a-z]+)$|image: $REGISTRY/$SERVER/\1:$tag|" > "$file"
  aws s3 cp --only-show-errors "$file" "s3://$BUCKET/releases/$tag.yaml"                          # last of all: only now the release exists
  rm "$file"
fi

command=$(aws ssm send-command --document-name "$DOCUMENT" --targets "Key=tag:Name,Values=$SERVER" --parameters "Tag=$tag" --query Command.CommandId --output text)
echo "The server is bringing out release $tag ..."
for _ in $(seq 100); do
  sleep 5
  answer=$(aws ssm list-command-invocations --command-id "$command" --details --query 'CommandInvocations[0].[Status, CommandPlugins[0].Output]' --output text)
  case $answer in
    Success*) echo "${answer#Success}"; exit 0 ;;
    None* | Pending* | InProgress* | Delayed*) ;;
    *) echo "$answer" >&2; exit 1 ;;
  esac
done
echo "No answer from the server. Is it switched on?  terraform -chdir=live output start_the_server_again" >&2; exit 1
