# Conservative judge-score scenario

These are estimates against the user's rubric, not official judge scores or a prediction of hidden tests.

| Category | Estimate | Max | Basis |
|---|---:|---:|---|
| Security Correctness | 18 | 25 | Real crypto, policy and replay positives; recovery and evidence semantics defective |
| Live / Automated Assessment | 8 | 25 | Public validator passes; six confirmed findings remain |
| Functionality & Reliability | 16 | 20 | Normal 5/5; controls 4/5; interruption/recovery 3/5; verifiable outcomes 4/5 |
| Threat Model & Honesty | 8 | 10 | Strong existing exclusions; several overbroad guarantees need correction |
| Performance & Overhead | 8 | 10 | Measured latency meets PRD on Windows; memory and final Linux run unverified |
| Usability & Documentation | 6 | 10 | Runnable CLI/demo; static frontend lacks integration; brief still has placeholders |
| Total | **64** | **100** | Conservative current-state scenario |

Live deduction arithmetic: 25 − 6 (SA-005 High) − 3 (SA-006 Medium) − 3 (SA-002 Medium) − 3 (SA-004 Medium) − 1 (SA-001 Low) − 1 (SA-003 Low) = 8. All confidence High. Judges may group related detector issues or treat some trusted-input behaviors differently. Arithmetic is a scenario, not automatic official deductions. No deduction restoration assumed: failures were not effectively remediated. Successful denial of impersonation does not fix erroneous exported attribution.

No penalties invented for unsupported stretch goals, adapter actor trust, cryptographic protocol limitations mandated by the contract, or scanners that were unavailable. Those affect applicable completeness/claim judgments only.
