# Actual local measurements

Environment: Python 3.12.10, Windows 11 build 26300, AMD64 Family 23 Model 96, 12 logical CPUs, pqcrypto 0.4.0, cffi 2.1.1, pycparser 3.12. Measurements captured 2026-11-26. Exact environment and unrounded results: evidence/benchmarks.json. Reproduce: `.venv/Scripts/python.exe -B tests/security/measure.py` from workspace.

Each adapter request starts a fresh process against one disposable persistent state. Forty samples per operation; nearest-rank percentiles, so p99 is the maximum in this small sample. OS filesystem cache is not flushed; repeated setup uses existing initialized keys. Empty Python startup measured separately. Some suite/check work overlapped the campaign; results are local observations, not isolated-hardware performance guarantees. No fabricated benchmark values or inference from prior team's Linux evidence.

| Operation | n | Median ms | p95 ms | p99/max ms | Audit JSONL bytes/op |
|---|---:|---:|---:|---:|---:|
| setup | 40 | 142.53 | 345.64 | 459.98 | 315.60 |
| read_allow | 40 | 134.86 | 146.40 | 151.48 | 293.75 |
| read_deny | 40 | 128.22 | 143.42 | 149.64 | 348.90 |
| audit | 40 | 115.61 | 120.72 | 129.35 | 0.00 |
| protected_read | 40 | 153.06 | 166.03 | 181.44 | 408.00 |
| revoke | 40 | 163.00 | 326.04 | 417.47 | 307.27 |

All observed operation medians <200 ms and p95 <1 second, meeting PRD targets in this environment. Audit growth column excludes checkpoint JSONL/signature storage, state files and keys; it is not total disk overhead. Logs have no bounded lifecycle. Setup's first-ever key creation is not separately benchmarked.

| Crypto / recovery | n | Median ms | p95 ms | p99/max ms |
|---|---:|---:|---:|---:|
| kem_keygen | 80 | 0.1767 | 0.2425 | 0.2595 |
| kem_encapsulation | 80 | 0.3938 | 0.4667 | 0.5238 |
| kem_decapsulation | 80 | 0.0846 | 0.1001 | 0.1187 |
| dsa_keygen | 80 | 0.4363 | 1.0094 | 1.4296 |
| dsa_sign | 80 | 0.8479 | 1.6611 | 2.9982 |
| dsa_verify | 80 | 0.2167 | 0.2903 | 0.4563 |
| cold_empty_python | 40 | 48.5298 | 61.1701 | 63.5829 |
| verified_backup_restore | 20 | 7.9377 | 11.6451 | 14.5756 |
| backup_verification_only | 40 | 1.1026 | 1.3756 | 1.7695 |
| prepared_rotation_recovery | 20 | 8.3334 | 9.7133 | 14.7201 |

Recovery timing measures prepared-journal recovery only, without process startup; restore includes authentication, removal merge and atomic write. Backup-only measurement invokes the verifier on synthetic backup data. External termination recovery correctness is separately checked at five durable rotation stages. No claim of measured arbitrary crash-downtime distribution.

Peak process memory: **NOT MEASURED**. No suitable process RSS sampler installed. No benchmark claim made from Python allocations.

## Revocation

Three delivery scenarios, each repeated at node clock offsets -2/0/+2 seconds using real signatures, independent directories and supplied synthetic clocks. T=10,s=2, bound T+s=12. Probes at one-second intervals (plus final 12.01-second check); these are first observed denial delays, not exact continuous enforcement instants or network measurements.

| Delivery | Min simulated s | Median simulated s | Max simulated s |
|---|---:|---:|---:|
| immediate | 0 | 0 | 0 |
| delayed | 4 | 4 | 4 |
| never | 8 | 10 | 12 |

No tested allow after the bound. Never-delivery expires policy and denies legitimate peers too; availability is deliberately sacrificed. Clock trust, authority integrity and persistent state that has not been rolled back are necessary assumptions. This is no measured production distribution.

## Independent detector challenge corpus

300 explicitly labelled synthetic events; written during review, **not a blind held-out corpus** or estimate of real traffic prevalence. Includes routine access, benign maintenance outside static baseline, approved and wrong-scope changes, privilege use, multi-service probes, session-changing probes, revocation denials, delayed delivery and source clock offset. Corpus saved in evidence/detector_corpus.json; algorithm and truth generation in tests/security/measure.py.

| Category | Support | Precision | Recall | F1 | FPR | FNR |
|---|---:|---:|---:|---:|---:|---:|
| approved_change | 20 | 0.500 | 1.000 | 0.667 | 0.071 | 0.000 |
| isolated_denial | 20 | 0.333 | 1.000 | 0.500 | 0.143 | 0.000 |
| lateral_movement_candidate | 100 | 1.000 | 0.600 | 0.750 | 0.000 | 0.400 |
| review_after_role_change | 20 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| routine | 40 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| routine_clock_offset | 20 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| routine_delayed_delivery | 20 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| routine_denial | 20 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| unexpected_role_change | 40 | 1.000 | 0.500 | 0.667 | 0.000 | 0.500 |

Processing latency: 7.61 ms for 300 events (one batch). 80 alerts, 20 false alerts, 140 benign events; **142.86 false alerts per 1,000 benign events on this constructed corpus**. Benign maintenance accesses are deliberately included to expose static-baseline sensitivity. Correct routine label can still carry a low-severity unexpected-edge alert; label accuracy and alert accuracy differ.

Median evidence-available delay across alerts: 1.00 seconds. This is max receipt time minus first occurrence among cited events, not a per-incident streaming SLA. Product's own emitted_at cannot be trusted for general causal latency until SA-003 is fixed. Per-class FPR/FNR are one-versus-rest label metrics, not alert-rate metrics. Session evasion is documented behavior; its 40 misses are not a separately invented authorization vulnerability.

Concurrency: four workers, 12 reads plus one revoke, final read denied, chain valid; correctness measured in test_bounded_concurrency_revocation. No throughput, saturation, deadlock-freedom proof or concurrent-rotation latency claim.
