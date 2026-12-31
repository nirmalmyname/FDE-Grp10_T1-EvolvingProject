#!/usr/bin/env bash
# Sprint 1 budgets and cost alarms (Platform and DevOps).
#   ./budgets.sh deploy you@example.com [monthly_limit_usd] [bedrock_limit_usd]
#   ./budgets.sh check        # "budget alarm checked" (Day 6): list budgets, spend vs limit, alert state
# Uses the caller's AWS credentials (Studio execution role / profile). No keys in this repo.
set -euo pipefail
STACK=sdc-budgets
REGION=${AWS_REGION:-us-east-1}   # Budgets and Cost Explorer are global; billing data only, no client data
HERE=$(cd "$(dirname "$0")" && pwd)

case "${1:-}" in
  deploy)
    email=${2:?usage: budgets.sh deploy <alert-email> [monthly_limit_usd] [bedrock_limit_usd]}
    aws cloudformation deploy --region "$REGION" --stack-name "$STACK" \
      --template-file "$HERE/sdc-budgets.yaml" --no-fail-on-empty-changeset \
      --parameter-overrides AlertEmail="$email" MonthlyLimitUsd="${3:-500}" BedrockLimitUsd="${4:-150}" \
      --tags Project=sdc Owner=platform-devops
    echo "Deployed. Confirm the SNS subscription email sent to $email, then run: $0 check"
    ;;
  check)
    account=$(aws sts get-caller-identity --query Account --output text)
    aws budgets describe-budgets --account-id "$account" --region "$REGION" \
      --query "Budgets[?starts_with(BudgetName, 'sdc-')].[BudgetName, BudgetLimit.Amount, CalculatedSpend.ActualSpend.Amount, CalculatedSpend.ForecastedSpend.Amount]" \
      --output table
    for b in sdc-account-monthly sdc-bedrock-monthly; do
      echo "== $b notifications"
      aws budgets describe-notifications-for-budget --account-id "$account" --budget-name "$b" \
        --region "$REGION" --query "Notifications[].[NotificationType, Threshold, NotificationState]" --output table
    done
    topic=$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK" \
      --query "Stacks[0].Outputs[?OutputKey=='AlertTopicArn'].OutputValue" --output text)
    echo "== SNS subscriptions (PendingConfirmation means the email link was not clicked yet)"
    aws sns list-subscriptions-by-topic --region "$REGION" --topic-arn "$topic" \
      --query "Subscriptions[].[Protocol, SubscriptionArn]" --output table
    ;;
  *)
    sed -n '2,5p' "$0"; exit 2 ;;
esac
