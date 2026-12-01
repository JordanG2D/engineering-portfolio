# Crystal | Packaged Paper-Execution Qualification

Crystal is a proprietary execution system. This case study covers one historical release candidate for manual paper execution and the verification of the artifact that an operator would load.

## Engineering decision

When external order state conflicts with the local ledger, unlocking can admit new risk on an incorrect view of open orders. The candidate treats contradictory state as unresolved and preserves the blocks on new activity. The qualification reopened the container archive, checked its layer and file integrity, and executed its packaged entry points in a read-only, unprivileged Linux compartment with loopback only. The test inputs and broker responses were synthetic.

## Results

Two builds produced byte-identical archives. Six packaged regressions exercised order reconciliation, contradictory position direction, terminal and partial fills, session boundary timing, recovery after a processing gap, and the whole-cycle deadline. In the conflicting-order test, unlock was refused, both blocks stayed set, and the fake broker received zero writes. A separate later receipt recorded a dormant import without selecting the candidate or starting a paper session.

## Contribution and boundary

Joshua directed the work toward reconciliation and retained manual operation as the release scope. AI-assisted engineering performed audit, repair, packaging and qualification work. The case study claims bounded offline behavior and a dormant import. Account-connected execution, live trading and strategy performance are outside the qualification.

[Sanitized qualification record](../evidence/README.md#crystal-packaged-qualification)
