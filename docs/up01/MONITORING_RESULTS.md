# UP01 | Monitoring results

Status recorded 8 December 2026 (CET). Production activation and the post-activation observation window have not started.

## Stopped baseline

The production unit was verified inactive from both its native shell and the hypervisor. Three read-only windows at 08:57, 09:00 and 09:06 CET found low I/O wait and no marked disk queue buildup. Available memory stayed in a narrow range while swap occupancy increased and sampled swap-in/out continued intermittently. This happened with Keystone stopped. Both RAID arrays were online. The current bounded Protect file logs had no Slow Storage or search-election matches and one AI-processor message matching the retry/timeout filter. Attribution to an AI Key requires more evidence. Confirm camera-by-camera recording continuity before approval. Exact values and log window limits are in the private operator report.

| Checkpoint | Status |
| --- | --- |
| Historical pre/post-reboot | Retained in the private incident record |
| Current stopped baseline | Three samples collected and compared |
| Immediately before start | Pending deployment authorization |
| T+1 / +5 / +15 / +30 / +60 min | Pending |
| T+6 / +24 / +48 / +72 h | Pending |
| T+7 / +10 days if feasible | Pending |

Record sample duration, workload, recorder and LXC states, alerts, recording continuity and any missing sources or counter reset at each checkpoint. Close UP01 only after the agreed observation period.
