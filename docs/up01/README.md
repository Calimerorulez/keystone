# UP01 | Upstream maintenance and UNVR stability

**Status on 8 December 2026 (CET): production gate closed.** UP01-C selects upstream v0.1.11 at `714708de48aff328ab8c4706e5e2c11ace8779ac` on `maintenance/upstream-v0.1.11-up01`. The branch fast-forwards fork main and carries this dossier. The release already contains the Dutch Find Anything changes, including the later daypart boundary fix and shutdown ordering.

| Phase | Evidence |
| --- | --- |
| A · Inventory and upstream | [Upstream analysis](UPSTREAM_ANALYSIS.md). Source history confirmed. Installed baseline requires a host check. |
| B · Resource analysis | [UNVR resource analysis](UNVR_RESOURCE_ANALYSIS.md) and [open findings](OPEN_FINDINGS.md). Cause of the original incident remains unresolved. |
| C · Integration | Fast-forward only. LPR01 remains independent. No LPR02 work or speculative fixes. |
| D · Regressions | [Test results](TEST_RESULTS.md). See the limits of fixture and hardware coverage. |
| E · Backup and rollback | [Rollback runbook](ROLLBACK_RUNBOOK.md). Production artifacts, consistency and restore drill require target access. |
| F · UNVR baseline | [UNVR resource analysis](UNVR_RESOURCE_ANALYSIS.md). Current read-only sample pending an authenticated route. |
| G · Staging and deployment | [Deployment runbook](DEPLOYMENT_RUNBOOK.md). Run production-equivalent staging and resolve all open checks before requesting `UP01_DEPLOY_APPROVED`. |
| H–I · Production and observation | [Monitoring plan](MONITORING_PLAN.md) and [results](MONITORING_RESULTS.md). Observation begins at first approved activation. |

Resume at E/F host inventory and G production-equivalent staging once the existing authenticated route is restored. Preserve the old installation and the post-reboot baseline. At handoff record the candidate SHA, exact host command, protected backup manifest and measured preflight status. An earlier approval for issue #187 applies to that task only.
