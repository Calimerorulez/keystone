# UP01 | Deployment runbook

**Gate closed.** This runbook proposes the command path and lists the facts needed for an executable payload. The repo requires `origin/main`, passing GitHub Actions and the target's locked `keystone-deploy`. The branch is prepared separately. Keep the routine signed-off release identity at v0.1.11 with the UP01 documentation commit on top.

## Before requesting deployment approval

1. Verify the stopped service, executable and unit paths, source/installed bytes, effective YAML plus environment overrides, model/cache artifacts, PostgreSQL and runtime. Reconcile the historical native installer layout with the repo-mandated deployer. Confirm that the deployer consumes the validated package and can lock the exact tested Git revision, preserve an Intel venv and reliably roll back. The previous #187 workflow has a different start and PostgreSQL reconciliation behavior. Confirm the installed deployer's invocation and executable path on this host.
2. Complete [production backup inventory and recovery drill](ROLLBACK_RUNBOOK.md). Record the baseline index/data and hashes without emitting secrets.
3. Use a disposable Debian 13 staging environment with the same Python architecture/version, OpenVINO packages, mapped render device and representative redacted legacy YAML and database restore. Block outbound production controller access at the staging boundary. Use its own test device identity, keys, state and test DB. Reuse the #187 staged package, exact artifacts, fixed clock/parsing cases, encoded UCP4 request and correlation checks. Rehearse systemd startup and stop, reconnect to fixture Protect, resource use and automatic rollback. Upgrade the staging fixture from the old wheel, handle search database health and prove existing vector rows/indexes. Prestage wheels and allow only cached or synthetic models.
4. Compare resolved CLIP model, provider/dtype, vision provider/model, accelerated execution and FFmpeg behavior. Check both `pip check` and actual imported runtime and execution provider. Native Intel packaging replaces the standard ONNX Runtime wheel for its shared module. A missing distribution warning from `pip check` requires explicit reconciliation against the validated deployer and baseline. Installing the CPU wheel over an existing Intel import path is unsafe. Check whether retroactive work and AI Port substream discovery can activate; verify the approved effective settings before start.
5. Obtain the current read-only [UNVR baseline](MONITORING_PLAN.md) with Keystone stopped. Check camera timelines and concurrent legitimate load. If multiple AI Keys exist, record the current elected search host and separate identities using read-only evidence before activation. Validate existing telemetry access and set the cadence to start on approved activation.
6. Present the exact release and branch commit, stage results, verified backup/rollback evidence, and exact operator command. Wait for fresh `UP01_DEPLOY_APPROVED`. Any action that could start production belongs after the gate.

## Approved invocation, conditional on validated preflight

The exact repository-mandated production entry point is `keystone-deploy`. The following command block assumes the verified unit name and confirmed deployer interface. It is intentionally conditional until target access proves those assumptions and the package/deployer checks above pass.

On the deployment-operator side after approval, publish the reviewed maintenance result to fork `main` through the repository's approved merge workflow, and wait on the CI run for the actual merged SHA. Verify that branch protection and deployment automation will not start the service earlier than the agreed window. Record the exact Git SHA known to the target. For example, from a workstation with authorized GitHub CLI access:

```bash
set -euo pipefail
: "${UP01_APPROVED_SHA:?Set reviewed and approved fork-main SHA}"
: "${UP01_CI_RUN_ID:?Set CI run ID for that SHA}"
test "$(git ls-remote https://github.com/Calimerorulez/keystone.git refs/heads/main | cut -f1)" = "$UP01_APPROVED_SHA"
test "$(gh run view "$UP01_CI_RUN_ID" --repo Calimerorulez/keystone --json headSha --jq .headSha)" = "$UP01_APPROVED_SHA"
gh run watch "$UP01_CI_RUN_ID" --repo Calimerorulez/keystone --exit-status
```

From the authenticated operator shell on the validated LXC, repeat the backup and baseline pre-check and use the confirmable locked entry point. The repository instructions state that deployment includes starting the unit. Do not separately restart it.

```bash
set -euo pipefail
test "$(systemctl show keystone.service -p ActiveState --value)" = inactive
deployer=$(command -v keystone-deploy)
test -x "$deployer"
"$deployer"
systemctl is-active --quiet keystone.service
systemctl show keystone.service -p ActiveState -p SubState -p MainPID
```

Immediately verify the deployed revision, upstream release and dependencies, effective providers, one device identity, adopted/connected and search DB status, and a limited Dutch search against a retained event. Check for extra processes, repeated connections, unwanted media or index work, and retained recordings. Recheck at 1, 5, 15, 30 and 60 min. If health degrades, freeze added workloads and use [monitoring and containment](MONITORING_PLAN.md) before considering rollback.
