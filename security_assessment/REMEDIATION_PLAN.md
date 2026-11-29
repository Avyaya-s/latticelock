# Required fixes before submission

Production code was deliberately not modified during this initial assessment.

| Priority | Work | Acceptance criterion |
|---|---|---|
| P0 | SA-005: bind authority to removal ledger; persist grant-removal tombstones; reject unsafe restore | Removed grant never resurrects in supported attached/standalone recovery histories; failed test passes |
| P1 | SA-006: separate authenticated device owner from claimed actor in logs/export | Signed owner-mismatch request records Alice as authenticated device owner, Bob as claim; no victim misattribution |
| P2 | SA-002: validate affected grant scope, including own-log administrative-event mapping | Wrong-scope approval alerts; in-scope approval still works |
| P2 | SA-004: validate authorization of revocation metadata consistently | Unauthorized revoke cannot suppress suspicious events |
| P2 | SA-003: compute evidence-available/emission time honestly | No alert timestamp before any required supporting event's receipt |
| P2 | SA-001: implement documented integrity response or narrow claim with explicit full verification | Old damaged record detected before protected read if fail-closed guarantee retained |
| P2 | Qualify documentation | Single authentic state-file rollback; full prefix-pin limits; no streaming latency claim from batch; actual frontend scope |
| P2 | Recheck final submission | Official validator + independent tests on clean read-only Linux Python 3.12/pqcrypto 0.4.0; correct submission root; no secrets or state |
| P3 | Integrate read-only operator evidence UI | Authenticated export and real proof verification; no fake verification statuses; no browser authority key |
| P3 | Bound log lifecycle with external archival pins | Defined quota/rotation behavior preserves evidence and lets legitimate revocation persist |

Retain failing independent tests as failures until remediated; do not mark them xfail merely to produce green CI. Run the public validator after fixes. Do not conflate rotating an uncompromised key with revoking a compromised device. Complete brief team/tag/video placeholders and rehearse trust-boundary answers.
