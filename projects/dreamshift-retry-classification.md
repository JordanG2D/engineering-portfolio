# Why requesting 402 tokens stopped a retry

**Joshua Jordan · Gen 2 Dynamics · December 23–24, 2026**

In an offline test, a simulated provider returned HTTP 429 and asked Dreamshift’s native agent loop to wait 75 seconds. At 401 requested tokens, the first retry was due in 75 seconds. Requesting 402 tokens removed the retry. Requesting 403 restored it.

| Requested tokens | Classification | First retry |
| ---: | --- | --- |
| 401 | Transient | 75 seconds |
| 402 | Quota exhausted | None |
| 403 | Transient | 75 seconds |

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

[The patch](https://github.com/JordanG2D/dreamshift/commit/400a6be50880be5e2ebba0457e97a1f1fba63b90) separates the two places Dreamshift looks for quota signals. When only text is available, a bare 402 can still identify a payment error. When the HTTP status is 429, the classifier requires more evidence. It still recognizes `HTTP 402`, `402 Payment Required`, and quota, credit or budget wording. An actual HTTP 402 still takes the quota path.

The regression test checks that all three counts preserve 75,000 milliseconds of retry metadata and produce a first retry delay of 75 seconds. For this transient failure, a subscription change becomes eligible only after retries. With the patch, the example above prints `transient 75` for all three counts. The [qualification record](../evidence/README.md#dreamshift-retry-classification) shows which of 12 simulated responses changed the decision.

## Why this matters for automation

For a worker supervisor, the difference between “wait” and “change subscriptions” determines which account may handle the next attempt. The useful regression check follows the decision through to the retry delay and the point at which a switch becomes eligible. Testing the label alone would miss a lost delay.

## Independent confirmation and contribution

G2D filed [issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) on December 23, 2026 (US Central time), with a reproduction and an offer to submit the prepared correction. On December 24, [Janik Sauerbier confirmed the defect on master](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8026519498) and invited G2D to submit its original patch.

[YuvrajVerma09arch independently reproduced the failure](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8026206055) and proposed [a separate fix in #7750](https://github.com/dreamshiftdev/dreamshift/pull/7750). The [upstream review of #7750](https://github.com/dreamshiftdev/dreamshift/pull/7750#pullrequestreview-6493395765) recognized G2D’s earlier claim and held that PR to give G2D until December 27 to submit.

**Submitted December 24, 2026.** G2D opened [PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825) with the original correction and regression test and [linked it from the issue](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8027440477). At submission the defect was confirmed, the PR was open and review of the correction was pending. The PR tracks the current disposition.

## Attribution

Joshua Jordan selected the scope, reviewed the diff, tried the before-and-after classifier in an interactive reviewer and authorized submission. OpenAI Codex traced the failure, implemented the patch and tests, ran qualification and prepared and submitted the contribution under Jordan’s direction.

[Open-source contributions](../README.md#open-source-contributions)
