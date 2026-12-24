# Why requesting 402 tokens stopped a retry

**Joshua Jordan · Gen 2 Dynamics · December 23, 2026**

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

## Contribution and limits

Joshua Jordan selected the scope, approved the narrow correction and authorized the upstream report. OpenAI Codex traced the implementation, wrote the local candidate and tests, ran the synthetic checks and drafted the report.

The candidate keeps explicit payment errors and genuine quota signals while treating an incidental number in a 429 body as insufficient evidence of exhaustion. The [qualification record](../evidence/README.md#dreamshift-retry-classification) covers both the original failure and the local correction.

[Issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) was filed on December 23, 2026 (US Central time). The contribution at publication was a reproducible bug report. The patch remained local. See the issue for current disposition.

[Open-source contributions](../README.md#open-source-contributions)
