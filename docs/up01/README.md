# UP01 | Upstream maintenance and UNVR stability

**Status after the 8 December 2026 continuation (CET): production NO-GO.** UP01-C selects upstream v0.1.11 at `714708de48aff328ab8c4706e5e2c11ace8779ac` on `maintenance/upstream-v0.1.11-up01`. The branch fast-forwards fork main and carries this dossier. The release already contains the Dutch Find Anything changes, including the later daypart boundary fix and shutdown ordering.

| Phase | Evidence |
| --- | --- |
| A · Inventory and upstream | [Upstream analysis](UPSTREAM_ANALYSIS.md). Source history confirmed. Installed native baseline is 0.1.10. |
| B · Resource analysis | [UNVR resource analysis](UNVR_RESOURCE_ANALYSIS.md) and [open findings](OPEN_FINDINGS.md). Cause of the original incident remains unresolved. |
| C · Integration | Fast-forward only. LPR01 remains independent. No LPR02 work or speculative fixes. |
| D · Regressions | [Test results](TEST_RESULTS.md). See the limits of fixture and hardware coverage. |
| E · Backup and rollback | [Rollback runbook](ROLLBACK_RUNBOOK.md). Root-only backup verified. Actual PostgreSQL and SQLite were tested in isolation. |
| F · UNVR baseline | [UNVR resource analysis](UNVR_RESOURCE_ANALYSIS.md). Three read-only stopped-baseline windows collected. |
| G · Staging and deployment | [Deployment runbook](DEPLOYMENT_RUNBOOK.md). Debian 13 staging passed. The repository-mandated locked production deployer was absent on the target and its host. |
| H–I · Production and observation | [Monitoring plan](MONITORING_PLAN.md) and [results](MONITORING_RESULTS.md). Observation begins at first approved activation. |

The load-tested runtime is ready for the outstanding deployment check. Resume by locating or provisioning an approved locked deployment path, verifying its wheel input and rehearsing its production-style rollback on the validated staging layout. Confirm camera recording continuity and refresh the pre-start baseline. Present that evidence before requesting `UP01_DEPLOY_APPROVED`. Approval from issue #187 applies to that task only.
