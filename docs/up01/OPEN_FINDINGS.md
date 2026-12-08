# UP01 | Open findings

| Finding | Evidence needed / next step |
| --- | --- |
| Production package, platform and deployer preflight | Compare package bytes and effective values against the previously tested 0.1.9 build. Read service unit, actual wheels, PostgreSQL version and runtime paths locally with secrets redacted. Confirm `keystone-deploy` and approved rollback behavior. |
| Effective defaults and workload | Confirm AI Port pairing and whether the new substream default has any effect. Check retroactive setting and work admission, VLM/CLIP settings, flags and model cache. Resolve unfavorable deltas before activating. |
| OpenVINO package compatibility | Match Python minor, OS, driver and runtime versions in the Debian 13 LXC. Record package metadata and instantiate a tiny existing/synthetic ONNX test with the expected OpenVINO provider before and after deployment. Confirm device rather than relying solely on provider availability. |
| Search availability after disconnection | Correlate timestamps for AI Key disconnect, Protect pending jobs, available workers and search-host election. Track media fetch, callback, active swap and I/O using identical windows. Issue #141 documents search-host election. |
| Control task fan-out and pending AI Port clock IDs | Record passive task/queue and socket observations under normal workload or on existing staging fixtures. Inspect cancellation behavior after slow or unanswered operations. Changes belong in a separate, evidence-based follow-up. |
| End-to-end query time | Compare bounded UCP4 parser/handler time with the controller’s actual front-end search latency, which includes DB and result retrieval. Preserve the pre-upgrade index and compare an eligible retained event by ID locally. |
| Cleanup under a partial shutdown | Confirm systemd stop timeout and note APP, WSS, callback and Protect timestamps. A planned stop is a distinct follow-up after the initial stability window if the operator chooses it. |
| Production backup, baseline and staging | Resume after authenticated access is available. Record checkpoints from [rollback](ROLLBACK_RUNBOOK.md), [baseline](MONITORING_PLAN.md) and [deployment](DEPLOYMENT_RUNBOOK.md). |
