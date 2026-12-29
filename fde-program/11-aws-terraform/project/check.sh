#!/usr/bin/env bash
# Everything that can be checked without an AWS account: about one minute, no cost. GitHub runs the same for every pull request.
#
#   ./check.sh
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")" || exit
# The AWS plugin is big. Fetch it once and share it between all folders, otherwise every folder gets its own copy.
export TF_PLUGIN_CACHE_DIR=${TF_PLUGIN_CACHE_DIR:-$HOME/.terraform.d/plugin-cache} TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE=1
mkdir -p "$TF_PLUGIN_CACHE_DIR"
bad=0
say() { if [[ $2 == 0 ]]; then echo "ok    $1"; else echo "BAD   $1"; bad=1; fi; }

terraform fmt -check -recursive . >/dev/null; say "all files are neatly formatted (if not: terraform fmt -recursive .)" $?

for place in first-steps bootstrap live eks-sprint; do
  out=$(terraform -chdir="$place" init -backend=false -input=false -no-color 2>&1 && terraform -chdir="$place" validate -no-color 2>&1); code=$?
  say "$place is valid" $code; [[ $code == 0 ]] || echo "$out" | tail -20
done

for file in modules/*/tests; do
  module=${file%/tests}
  out=$(terraform -chdir="$module" init -input=false -no-color 2>&1 && terraform -chdir="$module" test -no-color 2>&1); code=$?
  say "$module: $(grep -E '^(Success|Failure)' <<<"$out" | tail -1)" $code; [[ $code == 0 ]] || grep -B1 -A14 "^Error" <<<"$out"
done
exit $bad
