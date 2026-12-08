# UP01 | Upstream analysis

## Source inventory, 8 December 2026 (CET)

| Ref | Tip or tag target | Treatment |
| --- | --- | --- |
| Fork `origin/main` | `4cdc3448326cb6a44ffa4b927a1b75181ae39a7f` | Ancestor of candidate. #268 already upstream. |
| Fork `feature/multilingual-search` | `a4b0c73` | Preserved on its branch. |
| Fork `integration/multilingual-search` | `eb5f8e6` | Preserved on its branch. |
| Fork `submission/multilingual-search-187` | `f1cbf59ba8036124cc32db6537d2e6d013776059` | Range-end fix present in source and tests at v0.1.11. |
| Actual production 0.1.10 | `4cdc3448326cb6a44ffa4b927a1b75181ae39a7f` | Native package identified during resumed preflight. v0.1.11 is 20 commits ahead. |
| Previously validated 0.1.9 build | `e91db80dc3c94333c77478859811e968dae50d93` | Historical #187 comparison baseline. Production now runs the newer native build listed above. |
| LPR01 local `feature/lpr-dutch-plate-formats` | `31c33411366f68f02fe8d3ec481f4830f3d3d96f` | Separate clean worktree. Not present among fork remote branches. No changes were made to it. |
| Local `tools/protect-live-search-validation` | `f0bf83d19a2f66f6a53b59527261fa7adb867998` | Independent opt-in test tooling. Runtime branch does not require the tool. |
| Upstream `main` | `6ebdb322f4e32b20f77bed5a690a3884baf63698` | One post-release commit with README and metadata changes. |
| Upstream v0.1.9 / v0.1.10 | `7945e12dfab604fdabc5f3c5bb9ce826cb3ba0b7` / `29732e0533e911b6fdba8701f54e6959cad4c3fc` | 57 release-range commits from the v0.1.9 tag through v0.1.11. |
| Upstream v0.1.11 | Tag object `97401325364382035bf7ad1317715aaf55554aee`, commit `714708de48aff328ab8c4706e5e2c11ace8779ac` | GitHub Latest, verified independently with `git ls-remote`. Selected. |

The old diagnostics worktree contains uncommitted changes in config, control, search, semantic search and worker code, plus untracked diagnostics and an alternate UI file. Its baseline and branch were inspected without modifying or importing that experiment. The historical fork and research worktrees retain their refs and artifacts. The independent country-aware LPR research checkout was clean at `76bb27b`. The new UP01 checkout was clean at release integration. `git merge --ff-only v0.1.11` advanced 20 commits from the current fork main, with zero conflicts.

The earlier multilingual branch commits have different identities from upstream's squash merge. The v0.1.11 tree contains dictionary translation, language auto-detection, Ollama opt-in, temporal/daypart aliases, protected names, correlation and ordering tests, and config/environment support. The submitted branch and v0.1.11 have identical Dutch parser, translation and temporal module contents. The release includes the `f1cbf59` range-end fix, both regressions, and adoption disarm behavior from `6551030`. Keep the older branch commits as history. The deployed languages and Dutch wire behavior are checked in [test results](TEST_RESULTS.md). See [#187](https://github.com/seeARMS/keystone/issues/187), [#268](https://github.com/seeARMS/keystone/pull/268), [#297](https://github.com/seeARMS/keystone/pull/297) and [#300](https://github.com/seeARMS/keystone/pull/300).

## Confirmed upstream fixes

| Change | Effect and applicability |
| --- | --- |
| `84641a1`, #201 | AI Port control WebSocket handshake has a 30 s limit. The AI Key has a separate, pre-existing 15 s handshake and 20 s WebSocket heartbeat. |
| `59422f2`, #313 / issue #312 | AI Port FFmpeg shutdown cancels/joins pending waits. This addresses a Keystone-side timeout, with no established recorder-side effect. |
| `e2ef728`, #290 / issue #286 | Idle queue advertisement no longer pretends that the retroactive queue is occupied. Clears a reported live-job starvation issue on a G2 Pro with Built-in AI Controller. The default retroactive queue target also changes 32 to 50. |
| `42f685b`, #319 | Read-only PostgreSQL session/write statistics surface a search pipeline that never connected or stopped writing. Local stats are a health signal and do not prove specific detections were indexed. |
| `b41cb5d`, #317 / issue #316 | One retry for the vision provider's stale pooled connection. Scope is the caption HTTP backend. |
| `5053c97`, #320; `b118cc7`, #314; `ead3071`, #309 | Correct recorded timestamps under AI Port analysis lag, expose delayed/stalled analysis, and recover from no-frame VA-API decode via the documented fallback. |
| `201c4a3`, #299 | Fix nested search environment override load. |
| `03fa6ab`, #301 | Native Debian 13 installer can supply the Intel compute runtime. Upstream installer behavior alone cannot verify the installed drivers or justify a driver change on the target. |

See the complete [v0.1.10 notes](https://github.com/seeARMS/keystone/releases/tag/v0.1.10), [v0.1.11 notes](https://github.com/seeARMS/keystone/releases/tag/v0.1.11) and [source comparison](https://github.com/seeARMS/keystone/compare/v0.1.9...v0.1.11).

## Potentially relevant behavior

- #230 reuses one main RTSP pull for AI Port analysis and relay. #294 can add a second pull for an ONVIF H.264 substream. It can reduce the recorder's medium/low ingest bitrate, while increasing camera session count. Validate the effective AI Port configuration and pairing topology first. If AI Port is off, the path is inactive. If on, preserve the pre-upgrade behavior or obtain agreement on an explicit setting before the first start.
- Retroactive indexing remains off by default. If production differs, preflight must demonstrate that UP01 starts without retroactive jobs. Evaluate the queue target and effective environment overrides together. See [#286](https://github.com/seeARMS/keystone/issues/286).
- Default CLIP remains `openai-vit-l-14`. #248 adds an opt-in LAION profile, and #261 adds built-in OpenVINO VLM with first-use downloads. Compare effective config and execution providers across the same test. #257 changes fallback behavior when no OpenVINO accelerator is available. See [#246](https://github.com/seeARMS/keystone/issues/246) and [#189](https://github.com/seeARMS/keystone/issues/189).
- #247 narrows the PostgreSQL runtime role. The historical native installer can reconcile database configuration and role settings. Check ownership, memberships, grants and password sync in staging and through the locked deployment path before any production change.
- Open issues #96 and #291 describe Protect search-host/indexing and post-adoption routing behavior. #141 is closed as a Protect failover behavior. #142 covers delayed first search during cold semantic-index build. These reports do not establish UNVR memory pressure. See [#96](https://github.com/seeARMS/keystone/issues/96), [#291](https://github.com/seeARMS/keystone/issues/291), [#141](https://github.com/seeARMS/keystone/issues/141) and [#142](https://github.com/seeARMS/keystone/issues/142).

See [UNVR resource analysis](UNVR_RESOURCE_ANALYSIS.md) for shutdown hypotheses and [open findings](OPEN_FINDINGS.md) for the evidence required to evaluate them.


## Scope against actual production

The current 0.1.10 source contains Dutch Find Anything, the v0.1.10 AI Port handshake fix, and the 50-slot retroactive target. The remaining 20 commits add the other languages and operational changes listed above. The release has no change to the packaged native search DB schema SQL from the actual installed revision. The isolated production-dump restore confirmed current extensions and indexes. Effective retroactive processing is off and its target stays 50. Substream discovery becomes true by default in v0.1.11 while the installed configuration leaves AI Port disabled. The candidate kept the local Ollama model and OpenAI CLIP model with GPU OpenVINO.
