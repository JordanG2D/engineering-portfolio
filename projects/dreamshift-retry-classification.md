# Why requesting 402 tokens stopped a retry

**Joshua Jordan · Gen 2 Dynamics · December 23–24, 2026**

On December 24, 2026, **Dreamshift merged [PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825)** into `master`. The [TypeScript fix and regression test](https://github.com/dreamshiftdev/dreamshift/commit/a1e79946bc726e1a47bdf4c0285eda00f09bb5b8) closed [issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695).

In an offline test, a simulated provider returned HTTP 429 and asked Dreamshift’s agent to wait 75 seconds. Changing just the requested token count from 401 to 402 made the agent treat a temporary rate limit as exhausted quota. With the fix, all three counts preserve the requested delay.

| Requested tokens | First retry before the fix | First retry with the fix |
| ---: | --- | --- |
| 401 | 75 seconds | 75 seconds |
| 402 | **No retry** | **75 seconds** |
| 403 | 75 seconds | 75 seconds |

## What changed the decision

The [classifier](https://github.com/dreamshiftdev/dreamshift/blob/6f5c59a434e9fbb759115672503011809a2a4053/server/turnfailure.ts#L283-L294) uses a provider's response body to distinguish a short rate limit from exhausted credits. Both can arrive with HTTP 429. Its [quota expression](https://github.com/dreamshiftdev/dreamshift/blob/6f5c59a434e9fbb759115672503011809a2a4053/server/turnfailure.ts#L62-L72) also recognizes the standalone number 402, a useful clue in plain-text errors where the HTTP status may be missing.

In this response the status was known. The number appeared in the token count. Treating it as a payment status sent the turn down the quota path, where the task could wait for quota or move to another provider. We measured the policy decision in isolation.

## Reproduce the decision

Run this from the root of [Dreamshift at `6f5c59a4`](https://github.com/dreamshiftdev/dreamshift/tree/6f5c59a434e9fbb759115672503011809a2a4053) with Node.js 24.24.0. The example uses synthetic inputs and needs no model account.

```bash
node --input-type=module <<'JS'
import { httpFailure, retryDelay } from './server/turnfailure.ts'

for (const n of [401, 402, 403]) {
  const body = JSON.stringify({ error: {
    message: `Tokens per min: Limit 10000, Used 9800, Requested ${n}.`,
    type: 'tokens', code: 'rate_limit_exceeded'
  } })

  const failure = httpFailure(429, body, 75000)
  console.log(n, failure.kind, retryDelay(failure, body, 1, 3))
}
JS
```

The middle line prints `402 quota null`. The other two print `transient 75` after the count. The test holds the status, provider delay, error code and retry budget constant.

## Correction and regression test

The [merged fix](https://github.com/dreamshiftdev/dreamshift/commit/a1e79946bc726e1a47bdf4c0285eda00f09bb5b8) distinguishes a known HTTP 429 from an error that arrives as text alone. With a 429, Dreamshift looks for evidence such as exhausted quota, credit or budget wording. The number 402 alone no longer changes that decision. An actual HTTP 402 still takes the quota path. When the only evidence is text, the classifier still recognizes a bare 402.

The regression test varies the requested count across 401, 402 and 403. Each result must be transient with a first retry in 75 seconds. A separate [12-response experiment](../evidence/README.md#dreamshift-retry-classification) checked retry timing and when a subscription change becomes eligible.

## Why this matters for automation

For a worker supervisor, the difference between “wait” and “change subscriptions” determines which account may handle the next attempt. The useful regression check follows the decision through to the retry delay and the point at which a switch becomes eligible. Testing the label alone would miss a lost delay.

## Independent confirmation and contribution

G2D filed [issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) on December 23, 2026 (US Central time), with a reproduction and an offer to submit the prepared correction. On December 24, [Dreamshift confirmed the defect on master](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8026519498) and invited G2D to submit its original patch.

[YuvrajVerma09arch independently reproduced the failure](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8026206055) and proposed [a separate fix in #7750](https://github.com/dreamshiftdev/dreamshift/pull/7750). The [upstream review of #7750](https://github.com/dreamshiftdev/dreamshift/pull/7750#pullrequestreview-6493395765) recognized G2D’s earlier claim and held that PR to give G2D until December 27 to submit.

G2D opened [PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825) with the original correction and regression test and [linked it from the issue](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8027440477). The [upstream review](https://github.com/dreamshiftdev/dreamshift/pull/7825#pullrequestreview-6498390378) selected G2D’s PR for continued work and requested a narrower change. G2D removed two special cases for payment phrases inside a 429 response, kept one regression test and [reported the results](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8040643547).

After [approval](https://github.com/dreamshiftdev/dreamshift/pull/7825#pullrequestreview-6499204665), a cancelled check blocked the merge. I [flagged two scans on the same commit](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8041449821) and asked the team to requeue it. Dreamshift [confirmed the cancellation was a duplicate](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8041645070) and requeued the reviewed commit without another code change.

## Attribution

I set the scope, personally compared the original classifier’s behavior before and after the fix, and approved the narrower revision. OpenAI Codex traced the failure, implemented and tested both versions, and prepared and submitted the changes under my direction.

[Open-source contributions](../README.md#open-source-contributions)
