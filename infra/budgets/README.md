# Budgets and cost alarms (Sprint 1, Platform and DevOps)

Brief §3: the Platform and DevOps deliverables for Sprint 1 are a *repo and CI skeleton* and *budgets and cost alarms*.
Day 6 assignment: "repo README and budget alarm checked". Owner: Nirmal Kumar (M4).

| Resource | What it does | Default |
|----------|--------------|---------|
| `sdc-account-monthly` budget | Whole sandbox account; alerts at 50 / 80 / 100% actual and 100% forecast | **$500/month**: option B $392 run cost + ~25% headroom (A) |
| `sdc-bedrock-monthly` budget | Amazon Bedrock only; alerts at 80% actual and 100% forecast | **$150/month**: option B tokens ≈ $18 + dev/eval runs, incl. option C experiments at ≈ $18 per eval run (A) |
| `sdc-service-anomalies` monitor | Cost Anomaly Detection by service; immediate alert at ≥ $20 impact | optional (one SERVICE monitor per account) |
| `sdc-cost-alerts` SNS topic | Delivers all alerts to the team email | publish allowed only to Budgets / Cost Anomaly in this account |

Defaults come from the [cost model](../../docs/03-options/README.md#cost-model). Replace them with the
sponsor's **pilot budget cap** once it is set (brief Appendix C: the cap is set after the sponsor sees the cost model).

```bash
make budgets-deploy EMAIL=team@example.com      # or: infra/budgets/budgets.sh deploy <email> [limit] [bedrock_limit]
make budgets-check                              # spend vs limit, notification state, SNS subscription
```

**Notes:**
- Budgets and Cost Explorer are global services. The stack defaults to `us-east-1` and holds billing data only, no client data.
- Claude models are priced under the `AmazonBedrockFoundationModels` service code (AWS Marketplace). After the first Claude call, check in Cost Explorer that their spend appears under the "Amazon Bedrock" service filter. If it does not, add a second filter for its billing service name.
- The SNS topic is not KMS-encrypted, because AWS-managed SNS keys cannot be used by Budgets and alerts carry no sensitive data. Revisit in 3.5 (IAM, KMS, Secrets).
- Port this template into the CDK/Terraform core stack in 4.6.

**Check log** (Day 6 "budget alarm checked"):

| Date | Who | Result |
|------|-----|--------|
| _pending deploy_ | Nirmal Kumar | Template validated: `cfn-lint` clean and `aws cloudformation validate-template` OK on 2026-12-31. Not yet deployed |
