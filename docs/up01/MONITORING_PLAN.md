# UP01 | UNVR monitoring plan

## Current baseline and reference

Capture one read-only batch with the Keystone unit confirmed inactive, immediately before first approved start another batch, and timestamp all observations with UTC offset. Keep the measurements after the 8 December reboot as a historical comparator. Capture the date, uptime, kernel, OS/Protect packages, `MemAvailable`, swap use and active si/so, blocked tasks, CPU and I/O-wait, load and per-disk rates. Use PSS from `smaps_rollup` so shared PostgreSQL memory is not repeatedly counted. Limit journal output and record whether a query had zero matches or whether logging was inaccessible. Confirm camera recording continuity in the existing Protect UI.

```sh
date -Is
uname -r
dpkg-query -W -f='${Package} ${Version}\n' unifi-os unifi-core unifi-protect 2>/dev/null || :
uptime
free -m
cat /proc/swaps /proc/mdstat
vmstat 1 10
iostat -xz -y 1 10
ps -eo pid,comm,rss,%mem,%cpu --sort=-rss | head -25
```

If `iostat` is unavailable, compare two `/proc/diskstats` snapshots 10 s apart. Derive md0/md3 read/write IOPS from completed-I/O deltas/time. Derive read/write `await` from corresponding time deltas/completed operations, and average queue size from weighted I/O time delta/elapsed milliseconds. Observe LXC CPU/RSS and Keystone status on the LXC. Do not interpret the first `vmstat` rate row as an interval sample.

## Cadence after approved activation

Directly before start, after 1, 5, 15, 30 and 60 minutes, then at 6, 24, 48 and 72 hours, with 7- and 10-day samples where available. Record first-start time as T0. Assess the 72-hour minimum checkpoint and record whether the 7/10-day extension was agreed and achieved. Stay open through the agreed observation period.

Use existing collectors where they already have authenticated access. Verify metrics and retention before activation. Reuse disk, system and process counters already collected by InfluxDB/Splunk or an equivalent service. Reuse Keystone's existing dashboard/status and journal on the LXC for queue depth, active ai-requests, reconnect, timeout and retry count. Keep network traffic and log ingest low. Aggregate locally when possible, retain deltas and timestamps and alert on meaningful changes. If collection gaps are demonstrated, use an existing collector on a separate host with read-only SSH and bounded sampling. Capture expensive PSS reads only at scheduled intervals or an incident checkpoint. Establish persistence and stopping date on existing infrastructure before deployment. This does not depend on keeping a Codex session open.

| Signals | Correlation |
| --- | --- |
| Available RAM, swap occupancy, swap-in/out, reclaim, blocked tasks, load and CPU (usr/sys/iowait/idle) | Compare time-aligned intervals before and after the activation and against the historical reboot. |
| md0/md3 IOPS, all HDD read/write latency, queue depth and busy time | Separate swap and video operations logically while noting physical disk sharing. Preserve per-disk extremes. |
| Relevant Protect processes RSS/PSS/swap, reconnect/disconnect/search and Slow Storage logs, camera continuity | Mark capture interval and event timestamp, and redact identifiers from shared findings. |
| Keystone queue sizes, active jobs, reconnects, timeouts, retries, CPU/RSS, actual providers and search DB status | Collect on the LXC. Evaluate alongside the workload and recorder telemetry. |

Treat multiple successive samples with available RAM below 250 MB, above 500 MB swap with active swap, I/O-wait above 30%, load above 8, disk saturation, repeated Slow Storage, a growing AI queue, or reconnect/timeout storms as signals to inspect. Missing or delayed camera recordings warrant immediate inspection even when counters look ordinary. Duration, workload, disk latency and multiple concurrent signals determine severity.

## Shutdown, pending work and recorder-side correlation

Keep LXC and UNVR observations on the same UTC timeline. Record reconnects per channel from `keystone_controller_connections_total`, search and AI Port state changes, and bounded journal counts for reconnect, timeout and retry. Track `keystone_jobs_queued`, `keystone_jobs_active` and success/failure counter deltas. Account for process restarts before comparing counters. On the UNVR record matching time windows in `aiprocessors.log`, `aiprocessors.db.log` and `nvr.storage.log` alongside swap-in/out, I/O wait, blocked tasks and recording continuity. Correlate job or camera IDs only inside the protected operator logs.

| Signal | Evidence to collect |
| --- | --- |
| Accepted jobs without a terminal callback | On the LXC compare the pre-disconnect queue and active jobs with `Admitted` lines and callbacks observed for the same job. Separate success, explicit failure, cancellation and missing evidence. The completed-job counter and a callback delivery do not independently prove a row landed in Protect’s search database. |
| Work abandoned at shutdown | On a separately planned stop record systemd’s SIGTERM timestamp, both socket disconnects, active/queued counts, final callback and process exit. On Protect compare subsequent retries or redispatch with recorder storage and swap. Preserve enough evidence before seeing counters reset. |
| Control-frame tasks and pending requests | Control-frame task concurrency and AI Port pending time-sync IDs are internal state without existing production gauges. Use exact counts only in isolated fixture runs. On production correlate command arrival rate, process CPU/PSS, queued jobs, messages that time out, and channel state. Record these as proxies. |
| Find Anything backpressure | Watch search-channel uptime and query elapsed time. The release serializes replies and admits up to four outstanding requests per connection. If a slow head is suspected, compare bounded fixture data and existing Protect latency evidence. Avoid burst queries on production. |
| AI Port time-sync | Production runs with AI Port disabled. Record this as inapplicable for current activation. If later enabled under separate approval, compare send/reply counts and count outstanding/lost IDs in a fixture with a controlled disconnect. |
| Protect retries and search-host election | Record the elected search host read-only when available. Check recent disconnect/retry and election logs first. In issue #141 the maintainer describes a four-hour grace and five-minute rechecks on Protect 7.4.114. Verify actual behavior from the target logs. Keep the four-hour point and the subsequent check interval in existing collector retention if a natural or separately approved disconnect spans it. |

Consider direct LXC pressure when queue growth, CPU, RSS or device errors rise there while the recorder remains steady. Consider indirect recorder effects only when a time-aligned change in Protect retry/dispatch/election or recording state accompanies worsening UNVR counters. Persistent activity on the UNVR while Keystone is stopped is a necessary comparator. These observations require no new runtime instrumentation or debug logging by default. See [issue #141](https://github.com/seeARMS/keystone/issues/141).

## Containment

At serious deviations stop additional tests and AI load, preserve timestamped lightweight evidence, and keep normal recordings under observation. Assess whether continued service, a controlled drain/stop, or the prevalidated rollback is safest with the operator. Prior observations after stop make automatic stop an unsafe default. No automatic UNVR reboot. Record the proposed containment, decision and follow-up measurement in [MONITORING_RESULTS.md](MONITORING_RESULTS.md).
