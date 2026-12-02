# Platform Automation Lab

The commission tested whether a synthetic policy service could move from reviewed source to an identified running container, repeatable configuration, a permission-scoped operational job and recovery from a bad release. Integrated hosted qualification passed on December 1, 2026.

## Architecture and tradeoff

GitHub Actions builds healthy and deliberately unhealthy OCI images and checks the release archives. A kind cluster provides an isolated Kubernetes validation path; disposable CRC runs native OKD, the community OpenShift distribution, for Route and security context constraint (SCC) checks. Ansible reconciles deployment resources and the Route. Rundeck exercises scoped operational access and the recovered TLS endpoint. Digest pinning makes release identity explicit; API-server dry-run comparison avoids unnecessary configuration changes. Disposable hosted capacity limits cost and exposure, but single-node CRC cannot establish production availability or multi-node behavior.

## Integrated results

[Run 18](https://github.com/JordanG2D/platform-automation-lab/actions/runs/46696211655) passed all four jobs at [tested source revision](https://github.com/JordanG2D/platform-automation-lab/tree/8b89201bea187c4dab8feffc4dd227e1b8a41949) `8b89201bea187c4dab8feffc4dd227e1b8a41949`. The native job used CRC 2.63.0, OKD 4.22.0-okd-scos.6, Kubernetes v1.35.5, Ansible Core 2.20.5 and Rundeck 5.20.1.

| Check | Recorded outcome |
| --- | --- |
| OCI build and smoke | Passed archive checksums, registry digest verification and arbitrary non-root UID smoke; ready OKD pod matched the healthy manifest digest |
| Native OKD | Restricted SCC observed; synthetic policy returned through the TLS Route |
| Ansible | First reconciliation changed resources; second recorded zero changes for the Deployment bundle and Route |
| Scoped authority | Observer could read the named deployment but not list secrets; Rundeck viewer received HTTP 403 and created no execution |
| Failure and recovery | Live but unready image exceeded the progress deadline; reapplying the healthy digest restored readiness and the expected synthetic policy response over TLS |
| Integrated Rundeck | Operator reached the recovered OKD Route and recorded `POLICY_READY`; injected execution failed with `INJECTED_FAILURE` |
| Cleanup | Namespace absence verified; CRC reported instance deletion. Pre-delete status could not query libvirt; deletion completed successfully and the hosted runner ended |

## Failed gates and corrections

Earlier attempts exposed startup socket resets, a shell argument-parsing defect, Rundeck login readiness and job-ID assumptions, non-idempotent Ansible change detection, a CRC setup timeout and an overly short healthy rollout deadline. Corrections included bounded startup retries, authenticated readiness, server-assigned job identity, API-server dry-run comparison, returning to CRC 2.63 and longer convergence with diagnostic capture.

[Run 16](https://github.com/JordanG2D/platform-automation-lab/actions/runs/46690729370) passed native OKD rollout and recovery but the integrated Rundeck harness stopped before container startup. The subsequent CA readability and TLS destination verification correction enabled the full integrated check in run 18. The cleanup diagnostic limitation remains disclosed rather than treated as an independent libvirt inventory check. No manual founder intervention is established by the qualification record.

## Contribution and limits

Joshua Jordan authorized the commission and its acceptance requirements. AI-assisted engineering implemented and exercised the lab; the recorded CI results are project-level evidence. They do not establish that Joshua personally performed rollout, rollback, Ansible reconciliation or Rundeck operation. Those exercises remain separate future learning objectives. Commercial Red Hat OpenShift production operation, multi-node failure, dedicated Proxmox placement and production experience are outside the qualified boundary.

The workload used synthetic data and disposable infrastructure. Workflow artifacts expire after two days; a rebuild must record newly generated identities rather than assume byte-identical output.

[Original commission](../commissions/platform-automation-lab.md) · [Evidence index and image identities](../evidence/README.md#platform-automation-lab-integrated-qualification) · [Pinned qualification record](https://github.com/JordanG2D/platform-automation-lab/blob/55bc56697425226e0ba33f9457620f36b8fe32e0/docs/qualification.md) · [Integrated workflow run](https://github.com/JordanG2D/platform-automation-lab/actions/runs/46696211655)
