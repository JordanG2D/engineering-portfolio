# K3s on one node

A network check stopped the workload before the first calculation. The client reported failure, but that was also what a successful block could look like. The useful question was whether the same client workload could exchange a known payload with the same receiver before, during and after a policy change.

This was the second of two attended lab exercises. Both finished **PASS WITH CORRECTIONS**.

## K3s-01 · Establishing the baseline

On December 12, 2026, the team verified service discovery and HTTP responses, replaced a Pod, scaled a Deployment from one replica to three and back, and recovered the original data through the same persistent volume. One node made the experiment small enough to inspect each transition. It also put compute and local storage in one failure domain. The recovery evidence ends at replacement on that node.

The first cold start missed the 150-second limit. Image acquisition took about 230 of the 231 seconds to reach Running. A fresh probe using the cached image became ready in 0.648 seconds. The cold case remained open. An invalid test Pod also failed before the intended security check. A corrected server dry run reached the restricted admission policy and was rejected.

## K3s-02 · What counted as a block

The original check accepted only a timeout as evidence of denial. The client instead recorded three connection refusals. Its exit code alone was ambiguous because the same code could also mean the receiver returned the payload. A refusal by itself cannot identify the rejecting component or rule.

The correction kept the probe unchanged and examined every attempt. For ingress, the test removed only the ingress allowance, then restored it. It repeated the sequence for egress while holding the opposite allowance fixed. The receiver kept its identity and address with zero restarts. Each allowed step required three exact replies. During denial, only timeouts or explicit connection refusals qualified. A matching reply or any other error failed the check.

| Direction | Before removal | Allowance removed | After restoration |
| --- | --- | --- | --- |
| Ingress | 3 matches | 3 refusals | 3 matches |
| Egress | 3 matches | 3 refusals | 3 matches |

## Four shards and a replay

On December 16, 2026, four Kubernetes Jobs each processed 100 consecutive integers from 1 through 400. A two-Pod quota and pairwise submission bounded concurrent work. Each shard stayed active for at least 20 seconds so overlap was observable. The four pairs across both runs overlapped for at least 19 seconds each. These timings measure concurrency under a deliberate delay.

A separate Job aggregated the four actual outputs after an independent formula check. The result was **400 values, sum 80,200 and sum of squares 21,413,400**. A second run with fresh Job and Pod identities reproduced all four shard outputs and the aggregate byte for byte.

A deliberate failure exited with code 42. The team retained its log and events and verified that three shards could not trigger an aggregate Job. The temporary submission rights were revoked, and the team verified cleanup and baseline health.

## Contribution and limits

Joshua Jordan set the scope, reviewed failures, approved the targeted corrections and attended the privileged steps. AI agents implemented the workload, operated the checks and reviewed the records. A separate agent independently checked the corrected source and results.

The evidence covers a synthetic workload on one node. It establishes neither general Kubernetes administration experience nor unattended operation, production capacity, throughput, high availability or recovery after node loss.

[Qualification evidence and earlier failures](../evidence/README.md#single-node-k3s) · [Portfolio](../README.md)
