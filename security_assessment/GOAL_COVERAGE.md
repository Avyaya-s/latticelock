# Twelve-goal coverage

VERIFIED means reproduced within listed assumptions, not universal security. Tests live in ../tests/security/test_independent.py; raw run in evidence/independent.txt.

| # | Goal | Status | Reproducible evidence / limit |
|---|---|---|---|
| 1 | Key rotation | VERIFIED | test_rotation_cutoff and five test_external_process_kill_rotation cases; real ML-DSA; old key rejected at cutoff, new accepted |
| 2 | Revocation across nodes | VERIFIED | test_disconnected_revocation_bound and measure.py revocation; current/delayed/never delivery at offsets −2/0/+2, T=10,s=2; assumptions: trusted clock and unrolled-back node state |
| 3 | Crash recovery | VERIFIED | Parent externally terminates child after prepared/committed/applied/published/acknowledged durable steps, then checks recovered version and actual node read; not arbitrary instruction/power-failure proof |
| 4 | Backup integrity | PARTIALLY IMPLEMENTED | Authenticated corrupted-backup fallback and attached-ledger revocation preservation pass; SA-005 standalone-vault grant restoration fails |
| 5 | Log integrity | VERIFIED | test_pinned_audit_detects_damage, six mutations with pinned head/key; protects pinned prefix, not event truth; live append gap SA-001 remains |
| 6 | Routine vs suspicious | PARTIALLY IMPLEMENTED | Independent 300-event corpus, real-log demo; SA-002 and SA-004 validation gaps |
| 7 | Lateral movement | PARTIALLY IMPLEMENTED | Real-log demo plus 60/100 relevant corpus events detected; session changes escape grouping; unauthorized revoke can suppress |
| 8 | Clock differences | PARTIALLY IMPLEMENTED | ±2-second node skew/freshness and 20 clock-offset/20 delayed corpus events handled; SA-003 impossible alert time under delayed causal evidence |
| 9 | Encrypted-message replay and recipient binding | NOT SUPPORTED | Signed request replay/node binding passes separately; no encrypted messaging implementation |
| 10 | Forward secrecy | NOT SUPPORTED | No encrypted session protocol; ephemeral encapsulation alone is insufficient |
| 11 | Delivery under loss/reordering | NOT SUPPORTED | Policy courier simulation is not reliable encrypted message delivery |
| 12 | Session resumption | NOT SUPPORTED | No session protocol |

Count: **4 VERIFIED, 4 PARTIALLY IMPLEMENTED, 4 NOT SUPPORTED.** This scoring gives goal 5 its actual pinned-verification scope, while reporting live-integrity response failure separately.

## Novelty claims

| Claim | Location / evidence | Demonstrable? | Assumptions / limits |
|---|---|---|---|
| Bounded disconnected-node revocation | node/freshness.py, node/request.py; revocation.json | Yes | T+s bound, trusted clocks/state/authority; disconnect denies legitimate users too |
| Authenticated policy courier | authority.issue_list, Node.accept_list; forged/older/future tests | Yes | Pinned provisioning authority key; no reliable delivery promise |
| PQ device authentication | crypto/sig.py, node/request.py; altered signed fields, owner mismatch tests | Yes for authorization | Export attribution defect SA-006 must be explained/fixed |
| Verifiable audit evidence | audit/verify.py; six tamper tests | Yes for pinned prefix | External key/head pins; logger can lie; live append checks tail only |
| Context-aware detection without ML | detect/rules.py, engine.py, export.py | Partially | Static context/baselines and synthetic evidence; scope/revoke/timing flaws, session evasion |
| Crash-resilient rotation | rotation.py; external kill tests | Yes at tested stages | Local filesystem semantics, trusted state; no arbitrary-power-cut proof |
| Recovery preserves revocations | backup.py; attached-ledger tests | Partially | SA-005 removed grant restored without attached ledger; rollback needs separate anchor |
| Measurable security guarantees | measure.py + evidence | Yes with qualifications | Simulation time versus wall time distinct; sample sizes small; no population accuracy claim |
