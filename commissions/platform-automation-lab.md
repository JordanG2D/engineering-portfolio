# Commission | Platform Automation Lab

**Status:** Authorized and implemented; integrated hosted lab qualification passed December 1, 2026. See the [case study](../projects/platform-automation-lab.md) and [qualification evidence](../evidence/README.md#platform-automation-lab-integrated-qualification). Founder hands-on exercises remain unqualified.

The original commission requirements below are retained as historical acceptance criteria, not individual experience claims.

## Objective

Deploy and operate a synthetic workflow workload in an isolated platform lab. Demonstrate a repeatable path from a reviewed source revision to a running container, a controlled operational job, and verified recovery from a failed deployment.

| Component | Proposed responsibility | Learning objective |
| --- | --- | --- |
| OpenShift | Deploy a pinned image to an isolated project with resource limits, health probes, a route and scoped service accounts | Exercise workload rollout, security constraints and rollback |
| Ansible | Apply versioned configuration against lab inventory with credentials supplied at runtime | Show idempotent configuration and explain any expected second-run changes |
| Rundeck | Expose a scoped operational job with validated inputs, bounded retries and reviewable execution logs | Demonstrate job permissions, controlled execution and failure reporting |
| GitHub Actions | Run lint and tests, build the image, record its digest and drive an approved lab rollout | Trace the source revision to the deployed image and the release evidence |

Use a small, synthetic workload derived from the public Durable Policy Workflow if the container fits OpenShift's runtime constraints. Keep the lab isolated from proprietary G2D systems, production credentials and real applicant or provider data. Select the OpenShift distribution, lab capacity and budget before implementation.

## Acceptance evidence

1. A clean runbook produces a reachable workload and a successful synthetic smoke test in the designated OpenShift project. The CI image digest matches the running workload.
2. Two consecutive Ansible runs converge. The second produces no unexplained changes.
3. Rundeck records a successful permitted job and a denied unprivileged invocation. An injected operational failure yields a bounded, visible failure.
4. A deliberately unhealthy rollout is detected and the last known-good digest is restored. A repeat smoke test records service recovery.
5. The evidence packet identifies source and image revisions, tool versions, assumptions, observed results, any manual interventions and teardown disposition.

The original deliverables were a repository, deployment and automation definitions, an operator runbook, and an evidence packet. Joshua’s future exercise remains to personally run the rollout and rollback and explain the permission and recovery choices. No production or dedicated Proxmox qualification is claimed.
