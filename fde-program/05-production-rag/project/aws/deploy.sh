#!/usr/bin/env bash
# Put the copilot on AWS: create the stack, upload the code, publish the policies, wait until it answers.
#
#   ./aws/deploy.sh [STACK] [Key=Value ...]      default stack: meridian-copilot     example: ./aws/deploy.sh meridian-copilot Brain=offline
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION="${AWS_REGION:-us-east-1}"
stack="${1:-meridian-copilot}"
shift || true
python="${PYTHON:-python3}"
output() { aws cloudformation describe-stacks --stack-name "$stack" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }

echo "1/4  Creating or updating the stack"
../../tools/aws/stack.sh up "$stack" aws/copilot.yaml "$@"

echo "2/4  Uploading the code"
rm -rf build/lambda build/lambda.zip
mkdir -p build/lambda
"$python" -m pip install --quiet --no-compile --target build/lambda "PyJWT~=2.15"   # boto3 is already inside Lambda
cp -R copilot aws/handler.py build/lambda/
find build/lambda -name __pycache__ -type d -prune -exec rm -rf {} +
(cd build/lambda && "$python" -m zipfile -c ../lambda.zip ./*)
name=$(output FunctionName)
aws lambda update-function-code --function-name "$name" --zip-file fileb://build/lambda.zip --query CodeSize --output text
aws lambda wait function-updated-v2 --function-name "$name"

echo "3/4  Publishing the policies"
bucket=$(output PolicyBucket)
aws s3 sync policies "s3://$bucket" --delete --exclude "publish.txt" --only-show-errors
date -u | aws s3 cp - "s3://$bucket/publish.txt" --only-show-errors   # this file starts the refresh

echo "4/4  Waiting for the index"
url=$(output Url)
for _ in $(seq 1 24); do
  health=$(curl -s "${url}copilot/health" || true)
  if [[ "$health" == *'"clauses": '[1-9]* ]]; then
    echo "$health"
    echo "PASS  The copilot is ready. Run the Module 4 deploy again, and the Copilot page of the dashboard will use it."
    exit 0
  fi
  sleep 5
done
echo "FAIL  No index after 2 minutes. Last answer: $health" >&2
echo "Look at the log:  aws logs tail /aws/lambda/$name --since 10m" >&2
exit 1
