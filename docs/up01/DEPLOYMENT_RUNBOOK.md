# UP01 | Deployment runbook

**NO-GO.** The repo requires the fork's `origin/main`, successful CI and a locked `keystone-deploy`. No `keystone-deploy` was found in the target or hypervisor PATH, the native application paths, or the repository implementation. The observed production layout uses the native 0.1.10 venv and unit, with no immutable `current` layout. Issue #187 used `scripts/install.sh` against a pinned source checkout. That installer resolves dependencies, can reconcile PostgreSQL and starts the service. It does not establish a compliant production path for this candidate wheel.

## Verified candidate install

The validated application-only staging command, run against a copy of the native venv in the same Debian 13 LXC, is below. The wheel is built from upstream v0.1.11 at `714708de48aff328ab8c4706e5e2c11ace8779ac`. Native ONNX Runtime OpenVINO stays installed. Package metadata and the before/after environment check are in [TEST_RESULTS.md](TEST_RESULTS.md).

```bash
printf '%s  %s\n' \
  aa30933f6175b07399492fe1ba607bc43a0c5ae2205aacf71528f4e0cc6245bf "$UP01_WHEEL" | sha256sum -c
"$UP01_STAGING_VENV/bin/python" -I -m pip install \
  --no-index --no-deps --force-reinstall "$UP01_WHEEL"
```

The staged 0.1.10 → 0.1.11 → 0.1.10 test ran with loopback only, inaccessible production paths and unique fixture state. The target backup and real DB restore were verified. Three current UNVR baseline windows were collected. The stage checked effective OpenVINO, CLIP and Ollama settings. Retroactive processing stays off with target 50. AI Port stays off despite the upstream substream default.

## Outstanding before approval

1. Locate or provision the authorized locked deployer and verify its documented invocation on the native layout. Demonstrate that it fetches the exact reviewed fork-main revision, checks the pinned wheel hash, preserves the Intel venv, indexes and effective configuration, and can revert to an independently preserved 0.1.10 release. Rehearse that exact deployer and rollback in the isolated environment. The temporary staging upgrade above is the tested package step only.
2. Confirm recording continuity per camera and identify the existing search host if multiple AI Keys are present. Verify which existing collector can carry the full monitoring window. A read-only Prometheus target check found no direct UNVR or Keystone targets. Confirm relayed metrics or a separate read-only collector before relying on them.
3. Refresh the immediately pre-start UNVR baseline, including swap, per-disk rates and relevant Protect logs. Verify that the application and database backup receipts remain valid at the time of the upgrade.
4. Present the verified deployer command and its tested rollback command. Wait for fresh `UP01_DEPLOY_APPROVED` before an action that can deploy or start Keystone. If the deployment path remains absent, the gate stays closed.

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
