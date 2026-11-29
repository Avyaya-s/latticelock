# Submission readiness

Public validator passes. Current independent tests: **50 passed, 6 failed**. Production code unchanged. Backend assessed at c5 commit e1be53e; frontend is a separate static snapshot viewer.

Most important unresolved issue: an authentic restore from a separately configured vault can resurrect a removed permission and return protected content to its former grantee (High, SA-005). A signed request claiming another owner is denied correctly but attributed to the victim in exported evidence (Medium, SA-006). The detector ignores approval scope (SA-002), accepts unauthorized revocation metadata as an explanation for denials (SA-004), and can backdate alerts before required evidence arrives (SA-003). Live audit append misses earlier damaged records even though full forensic verification detects them (SA-001).

Passing evidence includes real KEM interoperability, node signatures and ownership enforcement, persistent replay rejection, bounded stale-node lockout, five external rotation termination stages and six pinned-log damage checks. No general claim of security follows from these passes.

Estimated score: **64/100**, not an official score. Four of twelve technical goals independently verified within stated assumptions; four partial; four unsupported. Fix recovery and attribution first. Keep actor-trust, rollback, unencrypted backups, trusted clocks and unsupported messaging limitations explicit. Frontend has no live backend integration.

Daybreak skill installed, but its scan tools were unavailable; no Daybreak result exists for this run. See REPORT.md and TEST_MATRIX.md for executed evidence and untested work.
