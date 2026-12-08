# UP01 | Test results

8 December 2026 (CET). Release under test `714708de48aff328ab8c4706e5e2c11ace8779ac`. Comparison baseline `e91db80dc3c94333c77478859811e968dae50d93` (0.1.9, previously validated in issue #187 work). The local tests below were on macOS arm64 with CPython 3.12.16 and 3.13.18, FFmpeg and loopback Protect fixtures. No production device identity or model files were used.

## Unit, integration and protocol

| Run | Previously validated 0.1.9 source | v0.1.11 source |
| --- | --- | --- |
| Python 3.12, full | 1,997 passed, 44 skipped | 3,541 passed, 46 skipped |
| Python 3.13, initial concurrent runs | 1,996 passed, 44 skipped, one failure | 3,540 passed, 46 skipped, same failure |
| Python 3.13, isolated repeat | 1,996 passed, 44 skipped, same FFmpeg failure | 3,541 passed, 46 skipped |
| Ruff, release | — | `ruff check src tests` passed |
| Dashboard | — | Typecheck, lint, 69 tests and build passed. Generated HTML matched the tracked bundle. |

The initial Python 3.13 mismatch was `test_flv_relay_skips_audio_retry_within_cooldown` in both revisions. The fixture got an initial missing-audio result where it expected audio. The standalone rerun on an offloaded workspace generated additional failures/stalls. The isolated repeat used a fresh Git archive, interpreters, venvs and filesystem staging outside the cloud-backed Documents folder. On macOS, skip reasons include platform-gated installer tests and five opt-in real-model checks. For Linux, the upstream CI job on the exact candidate SHA passed both Linux Python versions (3,581 passed and six skipped each), the dashboard, macOS integration, Compose and both Home Assistant package architectures. See [CI run 47983633703](https://github.com/seeARMS/keystone/actions/runs/47983633703).

Run `HF_HUB_OFFLINE=1 PYTHONPATH=src python -m pytest -q -rs` in independent source checkouts and use a venv for each Python minor. Dedicated CI/fixture coverage includes control, AI Port and search WebSockets, reconnect, shutdown/FFmpeg cancellation, worker requests and backpressure, multilingual search, and search DB health. Use `ruff check src tests`. The dashboard used `npm ci`, `npm run typecheck`, `npm run lint`, `npm test` and `npm run build` with official Node v24.22.3. The app-embedded Node process denied the native lint binding. Official Node resolved that toolchain issue.

## Wheel and local staging

Build `python -m build --wheel` from separate pinned export directories. The two wheels produced the same SHA-256 `aa30933f6175b07399492fe1ba607bc43a0c5ae2205aacf71528f4e0cc6245bf`. In separate fresh venvs, install the wheel, confirm import from site-packages, version 0.1.11, and verify ZIP integrity and all 73 RECORD entries, including the dashboard, vocabulary and Dutch module. `pip check` passed on both macOS venvs.

With representative legacy YAML, explicit CLIP backend/model, disabled vision, OpenVINO setting, FFmpeg setting, translation mode and retroactive options survived load on both versions. Untouched defaults exposed substream discovery enabled and retro queue target 50 at v0.1.11. Production effective config, runtime and model cache remain outstanding.

The same disposable Python 3.12 venv ran the MockProtect lifecycle and multilingual smoke suite at each step of 0.1.9 → 0.1.11 → 0.1.9. Results were 253, 255 and 253 passed, with a clean `pip check` at each step. The test process peaked at approximately 107, 110 and 107 MiB RSS, including pytest, mocked services and dependencies. These process peaks cannot estimate recorder load.

### Dutch Find Anything

Encode one `NL_PARSE` UCP4 request per query with fixture CLIP text embeddings. Check request/response ID, error code, expected normalized visual string, 768 dimensions and exact epoch bounds corresponding to the table. Both Python interpreters passed all four cases with `nl` and `auto`/English fallback using dictionary translation. The fixed reference time was 8 December 2026 17:00 Europe/Amsterdam.

| Query | Visual string | Window (CET) |
| --- | --- | --- |
| rode auto gisteren tussen 14 en 16 uur | red car | 7 Dec 14:00–16:00 |
| witte Tesla vorige week | white Tesla | 30 Nov 00:00–7 Dec 00:00 |
| persoon met blauwe jas vandaag | person wearing a blue jacket | 8 Dec 00:00–17:00 |
| zwarte auto afgelopen maandag | black car | 7–8 Dec 00:00 |

### Recovery and OpenVINO

Synthetic PostgreSQL 17.9 with pgvector 0.8.2 ran over a private Unix socket. A custom `pg_dump` restored into an empty database with matching rows, HNSW index, read permissions and nearest-neighbor result. The installed v0.1.11 wheel detected a real local PostgreSQL role connection via `SearchDbMonitor`. SQLite WAL online backup passed `PRAGMA integrity_check` and restored the expected fixture row. See [rollback runbook](ROLLBACK_RUNBOOK.md). This exercise used no production snapshot.

Both CPython minors resolved Linux x86_64 wheels for `onnxruntime-openvino 1.24.1`, OpenVINO 2026.5.0 and OpenVINO GenAI 2026.5.0.0. Archive inspection found 314 shared module paths between the standard ONNX Runtime 1.32.0 and the OpenVINO wheel on both minors. The native installer intentionally replaces the distribution supplying the import. These checks cover packaging availability only. The local archive checks alone could not verify the physical LXC or Intel acceleration. The resumed target-equivalent checks below supply additional evidence.


## Resumed validation on target-equivalent Debian 13

The stopped production baseline was Keystone 0.1.10 from `4cdc3448326cb6a44ffa4b927a1b75181ae39a7f`, Debian 13 x86_64 in LXC and Python 3.13.5. This supplements the historical 0.1.9 comparison. The production venv restored from backup served as the preserved prior runtime. Only the exact v0.1.11 wheel was installed in a staging copy using `pip --no-index --no-deps`. All other distribution names and versions matched. Both venvs returned the same expected metadata discrepancy on `pip check`: the native Intel installation supplies the `onnxruntime` import via `onnxruntime-openvino` instead of the standard distribution. No new dependency error was observed.

| Check | Result |
| --- | --- |
| Native OpenVINO | 1.24.1 `onnxruntime-openvino`, OpenVINO 2026.5.0 and both OpenVINO/CPU execution providers visible. The same mapped Intel render device was available to the systemd service user. |
| Actual inference | Both versions passed the small ONNX Add fixture through the OpenVINO EP with known output and recorded EP execution. The native OpenVINO `EXECUTION_DEVICES` confirmed GPU. Cached CLIP text produced finite 768-dimensional output with `OpenVINOExecutionProvider(GPU)` on both versions. |
| Configuration | Effective local Ollama vision provider/model, OpenAI CLIP model/FP32, OpenVINO GPU, Find Anything settings, PostgreSQL sync and no retroactive work preserved. Retroactive queue target stays 50 and AI Port remains disabled. No model was downloaded or switched. |
| Protocol | Two existing MockProtect lifecycle tests passed from the installed candidate inside a loopback-only unit. |
| Systemd startup and shutdown | 0.1.10, v0.1.11 and the restored 0.1.10 each reached ready state and stopped cleanly via SIGTERM. These CLI smoke tests used blank state and no inference workload. |
| Actual backup restore | The real PostgreSQL and SQLite backups passed the comparisons in [ROLLBACK_RUNBOOK.md](ROLLBACK_RUNBOOK.md). |

GPU/CLIP/protocol tests peaked around 3 GiB in their staging cgroup and used no swap in the final run. Production execution through a locked deployer remains untested because the deployer was absent. The exact candidate SHA-256 and wheel content are known. Test sessions used separate state and no route to Protect.
