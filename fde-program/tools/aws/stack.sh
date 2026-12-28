#!/usr/bin/env bash
# One small helper for every CloudFormation lab, so "up" and "down" always work the same way.
#
#   ./stack.sh up   STACK_NAME TEMPLATE [Key=Value ...]   create or update the stack, then print its outputs
#   ./stack.sh out  STACK_NAME                            print the outputs again
#   ./stack.sh down STACK_NAME                            delete everything the stack created
#   ./stack.sh list                                       show every stack from this program that still exists
#
# Every resource is tagged Project=fde-program, so tools/aws/leftovers.py can find anything you forget.
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"

usage() { sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }

# A bucket must be empty before CloudFormation can delete it, so "down" empties the stack's own buckets first.
empty_buckets() {
  local bucket
  for bucket in $(aws cloudformation list-stack-resources --region "$REGION" --stack-name "$1" \
      --query "StackResourceSummaries[?ResourceType=='AWS::S3::Bucket' && ResourceStatus!='DELETE_COMPLETE'].PhysicalResourceId" --output text); do
    [[ "$bucket" == "None" ]] && continue
    echo "Emptying bucket $bucket ..."
    aws s3 rm "s3://$bucket" --recursive --only-show-errors
    for kind in Versions DeleteMarkers; do   # only versioned buckets have these
      while :; do
        batch=$(aws s3api list-object-versions --bucket "$bucket" --max-items 500 \
          --query "{Objects: ${kind}[].{Key: Key, VersionId: VersionId}}" --output json | jq -c 'select(.Objects != null and (.Objects | length) > 0) | {Objects, Quiet: true}')
        [[ -n "$batch" ]] || break
        aws s3api delete-objects --bucket "$bucket" --delete "$batch" >/dev/null
      done
    done
  done
}

outputs() {
  aws cloudformation describe-stacks --region "$REGION" --stack-name "$1" \
    --query 'Stacks[0].Outputs[].[OutputKey,OutputValue]' --output table
}

case "${1:-}" in
  up)
    [[ $# -ge 3 ]] || usage
    name="$2"; template="$3"; shift 3
    aws cloudformation deploy --region "$REGION" --stack-name "$name" --template-file "$template" \
      --capabilities CAPABILITY_NAMED_IAM --no-fail-on-empty-changeset \
      --tags Project=fde-program Lab="$name" ${1:+--parameter-overrides "$@"}
    outputs "$name"
    echo "Remember: when you finish, run  $0 down $name"
    ;;
  out)  [[ $# -eq 2 ]] || usage; outputs "$2" ;;
  down)
    [[ $# -eq 2 ]] || usage
    empty_buckets "$2"
    aws cloudformation delete-stack --region "$REGION" --stack-name "$2"
    echo "Deleting $2 (this can take a few minutes) ..."
    aws cloudformation wait stack-delete-complete --region "$REGION" --stack-name "$2"
    echo "Deleted $2. Nothing from this stack can cost you money now."
    ;;
  list)
    aws cloudformation describe-stacks --region "$REGION" \
      --query "Stacks[?Tags[?Key=='Project' && Value=='fde-program']].[StackName,StackStatus,CreationTime]" --output table
    ;;
  *) usage ;;
esac
