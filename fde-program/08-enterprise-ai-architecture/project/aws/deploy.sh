#!/usr/bin/env bash
# Put the AI gateway on AWS.
#
#   ./aws/deploy.sh [STACK] [Key=Value ...]      default stack: meridian-gateway     example: ./aws/deploy.sh meridian-gateway Models=bedrock
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION="${AWS_REGION:-us-east-1}"
stack="${1:-meridian-gateway}"
shift || true
python="${PYTHON:-python3}"
settings=features.json
[[ " $* " == *" Models=bedrock "* ]] && settings=aws/features.bedrock.json
output() { aws cloudformation describe-stacks --stack-name "$stack" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
exists() { aws ssm get-parameter --name "$1" --query Parameter.Name --output text >/dev/null 2>&1; }

echo "1/4  Settings, and one key per feature"
if exists /meridian/gateway/features; then
  echo "     /meridian/gateway/features exists and stays as it is"   # a deploy must never undo a rollout
else
  aws ssm put-parameter --name /meridian/gateway/features --type String --value "file://$settings" --query Version --output text >/dev/null
  echo "     /meridian/gateway/features created from $settings"
fi
for feature in $("$python" -c "import json, sys; print(*json.load(open(sys.argv[1], encoding='utf-8')))" "$settings"); do
  if ! exists "/meridian/gateway/keys/$feature"; then
    openssl rand -hex 24 | tr -d '\n' | aws ssm put-parameter --name "/meridian/gateway/keys/$feature" --type SecureString --value file:///dev/stdin --query Version --output text >/dev/null
    echo "     /meridian/gateway/keys/$feature created"
  fi
done

echo "2/4  Creating or updating the stack"
../../tools/aws/stack.sh up "$stack" aws/gateway.yaml "$@"

echo "3/4  Building and uploading the code"
rm -rf build/lambda build/lambda.zip
mkdir -p build/lambda
"$python" -m pip install --quiet --no-compile --disable-pip-version-check --target build/lambda -r aws/requirements.txt \
  --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 --implementation cp --python-version 3.13 --only-binary=:all:
cp -R gateway evals models.json aws/handler.py build/lambda/
find build/lambda -name __pycache__ -type d -prune -exec rm -rf {} +
(cd build/lambda && "$python" -m zipfile -c ../lambda.zip ./*)
name=$(output FunctionName)
aws lambda update-function-code --function-name "$name" --zip-file fileb://build/lambda.zip --query CodeSize --output text
aws lambda wait function-updated-v2 --function-name "$name"

echo "4/4  Asking how it feels"
url=$(output Url)
for _ in 1 2 3 4 5 6; do
  answer=$(curl -s -m 30 "${url}healthz" || true)
  if [[ "$answer" == *'"status":"ok"'* ]]; then
    cat <<END
PASS  $answer

Work with the settings on AWS from this terminal:
  export GATEWAY_FEATURES=/meridian/gateway/features GATEWAY_TABLE=$(output Table)
  python -m gateway status

Connect the copilot from Module 5 (in the folder 05-production-rag/project):
  ./aws/deploy.sh meridian-copilot GatewayUrl=$url ChatModel=copilot

Dashboard: $(output Dashboard)
END
    exit 0
  fi
  sleep 3
done
echo "FAIL  Last answer: $answer" >&2
echo "Look at the log:  aws logs tail /aws/lambda/$name --since 10m" >&2
exit 1
