#!/usr/bin/env bash
# Build the dashboard and put it on the internet, in front of your Module 3 server.
#
#   ./aws/deploy.sh [BACKEND_STACK] [DASHBOARD_STACK]       defaults: meridian-backend meridian-dashboard
#
# Run it again after every change, and also after you stopped and started the server: its address changes then.
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION="${AWS_REGION:-us-east-1}"
backend="${1:-meridian-backend}"
stack="${2:-meridian-dashboard}"
helper=../../tools/aws/stack.sh

output() { aws cloudformation describe-stacks --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text; }

echo "1/4  Looking for the Module 3 server"
instance=$(output "$backend" InstanceId)
firewall=$(output "$backend" ApiFirewall)
address=$(aws ec2 describe-instances --instance-ids "$instance" --query 'Reservations[0].Instances[0].PublicDnsName' --output text)
if [[ -z "$address" || "$address" == "None" ]]; then
  echo "The server $instance is stopped. Start it:  aws ec2 start-instances --instance-ids $instance" >&2
  exit 1
fi
prefix_list=$(aws ec2 describe-managed-prefix-lists --query 'PrefixLists[0].PrefixListId' --output text \
  --filters Name=prefix-list-name,Values=com.amazonaws.global.cloudfront.origin-facing)

# Modules 5 and 6 add two more services. If their stacks exist, this website passes /copilot/* and /agent/* on to them.
copilot=$(output meridian-copilot Domain 2>/dev/null || true)
agent=$(output meridian-agent Domain 2>/dev/null || true)

echo "2/4  Building the files"
npm ci --no-audit --no-fund --silent
npm run build --silent

echo "3/4  Creating or updating the website (the first time takes about 5 minutes)"
"$helper" up "$stack" aws/dashboard.yaml ApiDomain="$address" ApiFirewall="$firewall" CloudFrontPrefixList="$prefix_list" \
  CopilotDomain="$copilot" AgentDomain="$agent"

echo "4/4  Uploading"
bucket=$(output "$stack" Bucket)
# Every file in assets/ has a fingerprint of its content in the name, so it can be cached for a year. Those go first:
# the new index.html must never point to a file that is not there yet. Old files stay for people with an open tab.
aws s3 sync dist/assets "s3://$bucket/assets" --cache-control "public,max-age=31536000,immutable" --only-show-errors
aws s3 sync dist "s3://$bucket" --exclude "assets/*" --cache-control "no-cache" --only-show-errors

url=$(output "$stack" Url)
echo "Checking $url"
page=$(curl -s -o /dev/null -w '%{http_code}' "$url/" || true)
api=$(curl -s -o /dev/null -w '%{http_code}' "$url/api/auth/me" || true)
[[ "$page" == 200 ]] && echo "  PASS  the page loads" || echo "  FAIL  the page answered $page"
[[ "$api" == 401 ]] && echo "  PASS  the API answers (401 means: please log in)" || echo "  FAIL  the API answered $api. Is the service running? See the lab's troubleshooting table."
echo "Open $url"
