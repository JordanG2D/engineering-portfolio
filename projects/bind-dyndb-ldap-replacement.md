# Why BIND lost two addresses it had already committed

**Joshua Jordan · Gen 2 Dynamics · December 24, 2026**

When a DNS record disappears after a directory reconnect, did the replacement ever reach BIND? In our isolated test it did. **BIND committed both new addresses, then removed them 68 milliseconds later** while cleaning up the old directory entry.

We reproduced the loss in **three out of three runs** with unmodified bind-dyndb-ldap v11.11, BIND 9.16.50 and a single 389 Directory Server 2.9.0 instance. A separate instrumented run established the order of commits.

[Results and controls](../evidence/README.md#bind-dyndb-ldap-replacement) · [16 observations (CSV)](../evidence/bind-dyndb-ldap-observations.csv) · [Related upstream issue #258](https://codeberg.org/freeipa/bind-dyndb-ldap/issues/258)

## Two identities for one name

LDAP gives each new entry a unique identifier. Deleting and recreating `alias.example.test` at the same directory path changed that identifier from U to V. BIND still had one DNS name for both entries.

During refresh, the plugin [finds old entries by UUID and generation](https://codeberg.org/freeipa/bind-dyndb-ldap/raw/commit/75b13ab330f3016de55839e9009c9b80bd3db1f7/src/mldap.c) (lines 482–525). In [ldap_helper.c](https://codeberg.org/freeipa/bind-dyndb-ldap/raw/commit/75b13ab330f3016de55839e9009c9b80bd3db1f7/src/ldap_helper.c), lines 4491–4498 schedule deletion for each stale UUID. Lines 3927–3940 look up the **current DNS name** and compare its records with an empty list. By the time that deletion took effect, the name held V’s addresses.

| Time in the instrumented run | Event for `alias` |
| --- | --- |
| 04:32:15.343 | Refresh selected U for cleanup. |
| 04:32:15.579 | BIND committed the new addresses under V. |
| 04:32:15.647 | BIND committed the deletion under U. |
| 04:32:21.215 | After restart, BIND loaded V again from LDAP. |

The ordinary logs show proposed changes before BIND applies them. To distinguish proposals from completed writes, we logged the UUID and operation after `dns_db_closeversion(..., true)` returned (lines 4013–4015). The 68 ms interval comes from this one trace.

## Reproduce the comparison

Use a disposable zone and isolated test processes only. We used one `named` worker, a one-second reconnect interval, the DNS subset of the FreeIPA schema, and 389 DS Content Synchronization and Retro Changelog with `nsUniqueId` mapped to `targetUniqueId`.

1. In `example.test`, keep `ns` at `192.0.2.1` as an unchanged control. Give `alias`, `edit`, `online` and `gone` the A value `192.0.2.2`. Confirm all four in LDAP and in `rndc dumpdb -zones`.
2. While connected, delete and recreate `online` with the pair `192.0.2.20` and `192.0.2.21`. Wait for both addresses in the zone.
3. Pause the test `named` process and confirm it has stopped. Restart the test directory server to break the LDAP connection.
4. Delete and recreate `alias` at its original distinguished name with the same pair. Update `edit` in place to that pair. Delete `gone` without replacing it. Check LDAP for both values and verify that `alias` changed UUID while `edit` kept its UUID.
5. Resume `named`. Save the first zone dump showing both values for `edit`. Compare fresh dumps with LDAP about one and five seconds later. Restart only the test `named` process and compare again.

In run 1 the first dump showed both new addresses for `alias`. Just over a second later both were gone. Had we stopped at the first successful read, we would have recorded a pass.

**Regression criterion.** Both later dumps must retain the replacement and the in-place edit. A genuinely deleted name must still disappear, as required by [issue #128](https://codeberg.org/freeipa/bind-dyndb-ldap/issues/128). Skipping cleanup altogether would fail that control.

## What the finding establishes

A prior field incident prompted this investigation. LDAP held both values while one DNS authority returned NXDOMAIN. Restarting `named` restored the answers. The retained evidence lacked a UUID trace. A separate report in #258 described a brief good answer followed by NXDOMAIN with BIND 9.18.33. We measured zone contents in our fixture. Whether the same sequence caused either field incident remains open.

## Credit and reporting

**Joshua Jordan** led the investigation at **Gen 2 Dynamics**, prioritized the DNS discrepancy, personally ran the historical evidence and package checks, reviewed the findings and authorized reporting. OpenAI Codex implemented and ran the isolated tests, traced the source and commit sequence, checked the results and assisted with writing.

On December 24, 2026, we emailed the reproduction and regression proposal to the [Fedora package maintainers](https://packages.fedoraproject.org/pkgs/bind-dyndb-ldap/bind-dyndb-ldap/) for routing to the existing [issue #258](https://codeberg.org/freeipa/bind-dyndb-ldap/issues/258). Our contribution is the independent reproduction and explanation of the deletion sequence. At publication, no G2D comment appeared on that issue and no upstream fix had been accepted from this work.

[Open-source contributions](../README.md#open-source-contributions)
