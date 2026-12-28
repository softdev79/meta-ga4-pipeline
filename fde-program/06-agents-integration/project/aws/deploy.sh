#!/usr/bin/env bash
# Put the agent and the two partner mocks on AWS.
#
#   ./aws/deploy.sh [STACK] [Key=Value ...]      default stack: meridian-agent     example: ./aws/deploy.sh meridian-agent Brain=offline
#
# Needs the stacks of Module 3 (backend) and Module 4 (website). DASHBOARD_STACK=other-name if yours has another name.
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION="${AWS_REGION:-us-east-1}"
stack="${1:-meridian-agent}"
shift || true
python="${PYTHON:-python3}"
output() { aws cloudformation describe-stacks --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text; }

echo "1/5  Looking for the website from Module 4"
website=$(output "${DASHBOARD_STACK:-meridian-dashboard}" Url)
echo "     $website"

echo "2/5  Keys for the two partners"
for name in swiftship-key deskpoint-secret; do
  if aws ssm get-parameter --name "/meridian/$name" --query Parameter.Name --output text >/dev/null 2>&1; then
    echo "     /meridian/$name exists"
  else   # through a pipe, because every user of a computer can see the options of a running command
    openssl rand -hex 24 | tr -d '\n' | aws ssm put-parameter --name "/meridian/$name" --type SecureString --value file:///dev/stdin --query Version --output text >/dev/null
    echo "     /meridian/$name created"
  fi
done

echo "3/5  Creating or updating the stack"
../../tools/aws/stack.sh up "$stack" aws/agent.yaml BackendUrl="$website" "$@"

echo "4/5  Building and uploading the code (one zip for both functions)"
rm -rf build/lambda build/lambda.zip
mkdir -p build/lambda
# Lambda runs Linux. These options fetch the Linux files, also when you work on a Mac or on Windows.
"$python" -m pip install --quiet --no-compile --disable-pip-version-check --target build/lambda -r aws/requirements.txt \
  --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 --implementation cp --python-version 3.13 --only-binary=:all:
cp -R agent mocks aws/handler.py build/lambda/
find build/lambda -name __pycache__ -type d -prune -exec rm -rf {} +
(cd build/lambda && "$python" -m zipfile -c ../lambda.zip ./*)
for function in $(output "$stack" AgentFunction) $(output "$stack" PartnersFunction); do
  aws lambda update-function-code --function-name "$function" --zip-file fileb://build/lambda.zip --query CodeSize --output text
  aws lambda wait function-updated-v2 --function-name "$function"
done

echo "5/5  Asking both functions how they feel"
check() {   # check NAME ADDRESS EXPECTED_TEXT      some partner calls fail on purpose, so one bad answer means nothing
  local answer=""
  for _ in 1 2 3 4 5 6; do
    answer=$(curl -s -m 30 "$2" || true)
    [[ "$answer" == *"$3"* ]] && { echo "PASS  $1: $answer"; return; }
    sleep 3
  done
  echo "FAIL  $1. Last answer: $answer" >&2
  echo "Look at the log:  aws logs tail /aws/lambda/$1 --since 10m" >&2
  exit 1
}
check "$(output "$stack" PartnersFunction)" "$(output "$stack" PartnersUrl)" '"partners"'
check "$(output "$stack" AgentFunction)" "$(output "$stack" Url)agent/health" '"status":"ok"'
echo "Now run the Module 4 deploy again. Then the Copilot and Approvals pages will use the agent."
