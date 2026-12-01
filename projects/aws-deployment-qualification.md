# AWS Deployment Qualification

This disposable cloud demo exercised the hand-built Durable Policy Workflow on AWS using synthetic applicants and providers. The qualification covered deployment, migration replay, policy delivery, HTTP request replay, queue redrive, alarms and resource teardown.

## Architecture

AWS CDK in TypeScript defines an IAM-authorized HTTP API, Node.js Lambda functions, private RDS PostgreSQL, SQS with a dead-letter queue, EventBridge Scheduler and CloudWatch monitoring. The scheduler invokes the outbox publisher, which sends events to SQS for the worker. The workflow retains PostgreSQL state and the lease fence at the worker boundary. GitHub Actions uses OIDC for AWS access. The Temporal implementation remains part of local and CI qualification.

## Live results

| Check | Recorded outcome |
| --- | --- |
| Deployment and migration replay | Passed in the retained cloud qualification |
| Synthetic policy delivery and semantic idempotent replay | Passed in both smoke runs |
| SQS poison-message redrive and monitoring | Native redrive observed. The second run captured the DLQ alarm transition after the injected failure |
| Automatic cleanup | Failed in both runs. Both Actions runs have a failed conclusion |
| Runtime cleanup after recovery | Verified after manual recovery and a CloudFormation deletion retry. Bootstrap resources and other documented support resources were intentionally retained |

The recovery checked that Lambda functions and mappings were gone and waited for the demo-owned network interface to become detached and available before it was removed. Follow-up inventory supported the teardown claim at the time of the runs. The public cost record was provisional and the workload was a disposable demonstration.

## Contribution

Joshua commissioned the cloud demonstration and set the deployment, budget, teardown and evidence requirements. AI-assisted engineering contributed implementation and verification work. The public project history records the delivered changes and run outcomes. The record does not reliably attribute each recovery action or code change to an individual.

[Qualification and recovery PR](https://github.com/JordanG2D/durable-policy-workflow/pull/8) · [First run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43336057606) · [Second run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43348718597) · [CloudWatch DLQ alarm](https://github.com/JordanG2D/durable-policy-workflow/blob/5b45b36b62f98b12cd91cbbf7315299b40b74551/docs/evidence/aws-run-43348718597-dlq-alarm.jpg)
