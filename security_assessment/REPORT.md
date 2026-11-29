# Independent security assessment

Assessment date: 2026-11-26. Backend: `c5/`, commit `e1be53ed24c75a7a7590b3bcdc90575d7ca5d6d9`, with pre-existing untracked fuzz tests. Frontend: `frontend/`, outer repository commit `91b20b1c444a88d3cfaec41480fd3ceb2cd18586`. No production files changed. Tests and evidence are in the outer workspace. Do not submit the outer workspace as the backend repository: its submission adapter lives in the nested `c5/` repository.

## Assessment result

**Ready for the narrow public validator; not ready for an unqualified live-security claim.** The public validator passes. Independent suite: **56 cases, 50 passed, 6 failed**. Each failure below is reproducible. The node layer denied tested unauthorized reads, forged requests, replays, wrong-node requests, inactive keys, revoked actors/devices and stale policies. One recovery configuration restored a removed grant and disclosed a synthetic protected body to the formerly permitted actor.

Scope: local synthetic data and temporary directories only. No live targets, organizer services, unrelated systems, production state, commits or deployments were touched. Read-only public documentation and the npm advisory lookup were used. The official adapter specification and root PRD were read. The external rules page failed to load; no original tracks/problem-statement PDF was supplied (the discovered PDF is the team's brief). Consequently, current organizer-rule compliance is assessed against the supplied contract and PRD, not independently authenticated organizer rules.

Daybreak: its installed skill was read, but no `defense_factory_*` tools were exposed in this session. **No Daybreak scan was launched or read.** These findings are local source review and executed regression results. Tool availability must not be confused with a clean cloud scan.

## Actual architecture and boundaries

```mermaid
flowchart LR
 Caller["Trusted adapter caller"] --> Adapter["JSON adapter and validation"]
 Adapter --> Policy["Ownership and revocation policy"]
 Policy --> State["Locked HMAC state"]
 Policy --> Audit["Chained logs and checkpoints"]
 Device["Device key holder"] --> Node["Signature and policy checks"]
 Authority["Trusted local operator"] --> Lists["Signed numbered policy lists"]
 Lists --> Node
 Node --> NodeState["Node state and replay cache"]
 Node --> Audit
 Audit --> Export["Verified log export and detector"]
 File["Untrusted snapshot file"] --> Viewer["Independent React viewer"]
```

| Component / entry point | Actual behavior / boundary |
|---|---|
| `c5/track4_service.py:main` -> `team_app.dispatch` -> `validate_in.validate_request` | One bounded UTF-8 JSON object per process; duplicate JSON keys, non-finite constants, wrong types and excess nesting rejected. Unknown operation returns unsupported_operation. Generic stderr errors. |
| `t4/service.py:VaultService` | Exactly setup/read/revoke/audit/protected_read. Caller supplies actor without credentials. Setup and revoke are trusted provisioning/control operations. Permissions checked in backend `policy.decide`; frontend is uninvolved. |
| `t4/identity.py`, `t4/store.py` | JSON documents: assets, actors, requests, guard, metadata; exclusive process lock; HMAC over common state version; atomic replace and fsync. No database. Request index bounded to 10,000; revocations retained. |
| `t4/crypto/{kem,sig,proof}.py` | pqcrypto 0.4.0 ML-KEM-768/ML-DSA-65, stdlib HMAC-SHA256. Strict wrapper lengths and KEM coefficient validation. No encrypted file transport. |
| `t4/node/authority.py` | Enrollment, rotation publication, actor/device revocation, grant/ungrant, policy signing. Local operator is trusted and is not authenticated by these methods. Authority owns independent signing key and optional vault reference. |
| `t4/node/request.py` | Signed canonical fields include actor, asset, node, device, key version, timestamp, nonce, action, type. Checks policy freshness, signature, owner, revocation, activation, time, replay, then resource permission. |
| `t4/node/freshness.py` | Signed policy accepted only if sequence rises and date is sufficiently current; seen actor/device revocations unioned persistently. Offline nodes deny all after freshness timeout, including legitimate users. |
| `t4/node/cli.py` | init-authority, init-device, provision-node, enroll, revoke-device, revoke-actor, grant, ungrant, issue-list, deliver, request, handle, owners, rotate. Operator-selected paths and JSON files are trusted local CLI inputs. No HTTP service. |
| `t4/rotation.py`, `t4/backup.py`, `t4/cli.py` | Journaled device rotation; authenticated unencrypted backups and independent removal ledger; init-vault, backup, restore, rotate CLI commands. See SA-005. |
| `t4/audit/{log,verify,cli}.py` | Canonical escaped JSONL, SHA-256 chain, signed checkpoints, externally pinnable key/head. CLI head/verify-log/explain/alerts. Full verification detects tested tampering; live append only examines tail. |
| `t4/detect/{ingest,rules,engine,export,metrics,cli}.py` | CSV/approval inputs, role/service baselines, rule-based privilege/movement classifications; verified own-log export; explicit configured thresholds; no ML. CLI analyze/evaluate/export. |
| Frontend `main.tsx`, `Console.tsx`, `snapshot.ts` | Routes `#/`, `#/console`, `#/console/overview`, `/devices`, `/nodes`, `/verification`, `/audit` under console hash prefix. Static React UI, local file import, filtering, pagination, inspection, JSON download. No backend calls, cookies, sessions, tokens, enrollment API, live alert integration or cryptographic verification. |
| Dependencies / deployment | Python stdlib + pinned pqcrypto/cffi/pycparser. React/Vite/TypeScript frontend with npm lockfile. Vite binds loopback. No supplied production HTTP deployment or reverse-proxy policy. Tools/demo/tests are separate from submitted runtime. |

Untrusted boundaries: stdin JSON -> typed adapter request; device envelope -> signature/ownership checks; courier envelope -> authority signature/freshness/sequence checks; disk -> HMAC/chain checks; CSV/approval files -> detector; snapshot file/hash route/search -> React rendering. Paths and environment variables (`TRACK4_STATE_DIR`, OS temp variables, operator CLI paths) are privileged deployment inputs, not claimed-actor identifiers. No resource identifier is used as a filesystem path. Browser imports remain escaped text, with no observed raw HTML execution sink or secret storage.

Sensitive read trace: stdin -> parse_request_bytes -> validate_request -> dispatch -> VaultService.read -> locked state load -> policy.decide -> audit append -> state commit -> exact body or bare deny. Protected read follows the same policy, then KEM encapsulation and HMAC. Device trace: signed JSON -> _parse -> _evaluate_rule -> signature and owner checks -> policy -> node audit -> durable replay state -> response. Evidence export takes a separate path; identity attribution there is defective (SA-006).

## Confirmed unresolved findings

### SA-005 — Restore can resurrect a removed grant

- **Severity:** High. **Confidence:** High. **Priority:** P0 for recovery demonstrations/configurations. **Deduction estimate:** 6.
- **Location:** `c5/t4/backup.py:211` (`_apply_removals`), especially line 221; supported standalone-vault workflow in `c5/t4/cli.py`.
- **Component / requirement:** backup restore; M-A8 requires preserving newer access removals. The implementation claims to merge removals from both the ledger and readable current state.
- **Preconditions:** authority created without attached vault; operator subsequently creates a separate vault and backs it up using supported operations; a grant is removed after backup; operator restores that old valid backup. A formerly authorized synthetic identity still holds its device key. No forged backup, stolen authority key or state edit is needed.
- **Reproduction:** `test_backup_removal_survives_authority_without_attached_vault` in `tests/security/test_independent.py`. Creates Alice's resource, grants Bob, backs up, removes Bob's grant, restores, issues a new signed list, and sends Bob's signed read.
- **Expected:** removed grant remains absent and response is exactly `{"decision":"deny"}`.
- **Observed:** `{"decision":"allow","body":"synthetic-A"}`. The ledger has no removal because this authority was never attached to it. Restore merges actor/device/key revocations from current state but does not reconcile current missing grants or retain grant-removal tombstones there.
- **Impact:** previously removed access returns through an authentic recovery operation. This is a demonstrated resource disclosure after policy removal, bounded to this restore configuration.
- **Detection / response:** no security rejection; normal grant authorization allows the read. Restore reports success.
- **Remediation:** require a bound, validated removal ledger before backing up/recovering an authority; persist grant tombstones with state and merge them on restore. Reject unsafe recovery configurations. Handle re-grants explicitly rather than treating every absence as a tombstone.
- **Regression:** keep the failing test; cover attached and standalone vaults, loss of live state, remove/re-grant/remove histories and corrupt-backup fallback. The attached-vault positive preservation and corrupt-backup tests already pass.

### SA-006 — A valid device can cause denied impersonation to be attributed to the victim

- **Severity:** Medium. **Confidence:** High. **Priority:** P1. **Deduction:** 3.
- **Location:** `c5/t4/node/request.py:82` returns owner mismatch with signature-verified flag true; line 122 logs that flag; `c5/t4/detect/export.py:193` trusts it to attribute the supplied actor.
- **Requirement:** authenticated attribution; M-C11 and docs promise unproven requests are not assigned to the named actor.
- **Preconditions:** enrolled synthetic device belonging to Alice; Alice signs a request claiming Bob. No Bob key required.
- **Reproduction:** `test_owner_mismatch_not_attributed_to_victim`; export the node's real signed log using run_export.
- **Expected:** attribute to Alice's verified device with a separate claimed-actor Bob field, or mark the actor unverified.
- **Observed:** node correctly denies with owner mismatch, but exported denial has `actor == 'bob'`. The flag means signature validity, not authenticated actor ownership.
- **Impact:** misleading forensic records and possible alerts against an innocent actor; concealed activity by the actual device holder. **No tested authorization bypass or protected-body disclosure.**
- **Detection / response:** the node detects and logs the ownership violation, but downstream export misattributes it.
- **Remediation:** log authenticated owner independently of claimed actor; propagate actor_authenticated separately from signature_verified; export based on the authenticated binding.
- **Regression:** the failing test plus multi-node impersonation attempts must retain actual device/owner and claimed victim as distinct values.

### SA-002 — Approval scope is ignored when approving privilege changes

- **Severity:** Medium. **Confidence:** High. **Priority:** P2. **Deduction:** 3.
- **Location:** `c5/t4/detect/rules.py:96` (`match_grant`), success at line 134.
- **Requirement:** M-C6 requires subject, scope, valid time and authorized approver matching.
- **Preconditions:** detector receives a role-change event targeting reports-west referencing an otherwise valid approval scoped only to reports-east. This is a detector-input boundary, not a way to execute an authority grant.
- **Reproduction:** `test_detector_approval_scope_required`.
- **Expected:** unexpected_role_change.
- **Observed:** approved_change. Subject, role, approver and time match; scope is never compared to the affected resource/service.
- **Impact:** out-of-scope privilege change can avoid its intended alert. This test uses direct CSV-model events; actual authority grant events export target `identity`, so a correct fix needs explicit affected-resource fields rather than blindly comparing that administrative target.
- **Detection / response:** no unexpected-change alert for the tested event.
- **Remediation:** carry the affected scope in the event model and require coverage by the approval; validate direct events and own-log exports consistently.
- **Regression:** same subject/role/time but wrong scope denied; matching scope approved; export administrative target distinguished from affected scope.

### SA-004 — Unauthorized revocation metadata suppresses suspicious-denial detection

- **Severity:** Medium. **Confidence:** High. **Priority:** P2. **Deduction:** 3.
- **Location:** `c5/t4/detect/rules.py:182` (`revocation_for_denial`); inconsistent trust validation also at `_revocation_time:62`.
- **Requirement:** authorized approval/revocation interpretation and meaningful distinction between post-revocation denials and suspicious probing.
- **Preconditions:** operator-supplied approvals input contains revoke_role approved_by an unauthorized intruder. This is not evidence a device can edit the approvals file remotely.
- **Reproduction:** `test_detector_unauthorized_revoke_does_not_suppress_alert`; two denied unexpected service edges and the unauthorized revocation metadata.
- **Expected:** lateral-movement candidate or explicit rejection of unauthorized revocation evidence.
- **Observed:** both edges become routine_denial; no lateral-movement alert. revocation_for_denial does not check authorized_approvers.
- **Impact:** bad or compromised change-register input can silence a detection category. Backend permissions are unaffected.
- **Detection / response:** no alert for the two input events. An accompanying administrative event may independently alert, but the tested input need not contain one.
- **Remediation:** validate all approval operations once, including approver, subject, scope and effective time; use the validated register in every rule.
- **Regression:** unauthorized revoke cannot suppress; legitimate effective revocation can explain expected denials.

### SA-001 — Live audit append does not reject earlier damaged records

- **Severity:** Low. **Confidence:** High. **Priority:** P2. **Deduction:** 1.
- **Location:** `c5/t4/audit/log.py:523`, `_head_of_complete_log` reads only two tail records; live read uses append without full history verification.
- **Requirement:** M-C5 / implementation documentation says damaged logs fail closed when appending. The narrower externally pinned forensic verification guarantee still works.
- **Preconditions:** earlier on-disk log entry corrupted/modified, with last two entries unchanged. This requires disk corruption or local write access; full directory compromise is already a documented stronger limitation.
- **Reproduction:** `test_live_append_must_reject_earlier_log_damage`; modify an old decision, observe verify_log fail, then send a normal owner read through actual adapter.
- **Expected:** damaged audit history causes refusal or integrity alert under stated live guarantee.
- **Observed:** read succeeds and returns synthetic-A, stderr empty; full verifier still reports the old damage.
- **Impact:** live integrity response does not match the documentation. No unauthorized actor gains access in this reproduction; forensic tampering remains detectable offline.
- **Detection / response:** offline verifier detects; serving append does not.
- **Remediation:** define an explicit verification interval and startup integrity check, or use a trusted authenticated index anchored outside mutable log data; fail closed when a verification reports corruption. Qualify tail-only checks if retained for performance.
- **Regression:** the failing test plus old edits/deletions under recent signed checkpoints; ensure performance remains measured.

### SA-003 — Alert timestamps can precede arrival of required evidence

- **Severity:** Low. **Confidence:** High. **Priority:** P2. **Deduction:** 1.
- **Location:** `c5/t4/detect/engine.py:130` and follow-up selection at line 193.
- **Requirement:** M-C8/M-C9 receipt-order semantics and honest time-to-alert measurements.
- **Preconditions:** allowed privileged use received at second 3; its causally earlier unexpected role-change event arrives late at second 30.
- **Reproduction:** `test_detector_cannot_emit_before_evidence_arrives`.
- **Expected:** follow-up alert emitted no earlier than second 30, with both supporting events cited and ordering uncertainty assessed.
- **Observed:** follow-up alert cites both events but emitted_at is second 3. Batch analysis discovers future-arriving evidence while assigning the earlier use's receipt time.
- **Impact:** misleading forensic timeline and optimistic detection latency. The suspicious activity is still detected in the completed batch.
- **Detection / response:** alert exists, but records an impossible emission time.
- **Remediation:** record actual analysis/emission time, or simulated streaming availability as maximum receipt time among all required evidence; keep occurred_at separate.
- **Regression:** delayed and reordered evidence must never produce an alert dated before its latest required supporting record.

## Verified controls and important limits

- Real adapter tested for owner/peer isolation, unknown actor/asset, disabled/revoked identities, repeated setup, unknown operation, duplicate request IDs and persistence across fresh processes. Every tested negative authorization result contains no body. Duplicate request IDs retain the first audit result and do not freeze later policy decisions; setup resets revocation/index by documented trusted provisioning contract.
- KEM proof independently checked using pqcrypto decapsulation and stdlib HMAC over UTF-8 challenge+body. Changed challenge/body invalidates proof; repeated challenge uses a different ciphertext. Secret bytes were not found in persisted synthetic test state. ML-DSA request field mutation tests fail safely.
- KEM ciphertext is an encapsulated-secret artifact, **not encrypted file content**. Anyone can encapsulate to a public key; this protocol does not authenticate the server. No E2E encryption, forward secrecy, encrypted-message replay guarantee, message delivery or session resumption is implemented. Contract's challenge/body concatenation has no framing; do not change it incompatibly in the adapter.
- Real device signatures, persistent nonce rejection after reopening, node/actor/resource binding, key cutoff, grants/removals, replacement devices, forged/old/future policy rejection, stale lockout and actor/device revocation passed independent checks.
- External termination at PREPARED, COMMITTED, applied, published and acknowledged rotation steps recovered consistently with real ML-DSA. This tests explicit durable step boundaries on Windows, not arbitrary instructions, Linux signals, power failure or fsync guarantees of every filesystem.
- Six pinned-audit damage variants detected: edit, delete, reorder, truncate, incomplete trailing record, invalid checkpoint signature. Canonical JSON keeps injected newlines/nulls/U+2028 from creating second events. A compromised logger can still sign false facts; consistency cannot prove event truth. Pins protect only the prefix they anchor; local checkpoints/keys can be replaced together by a full directory writer.
- **Single old state.json rollback also succeeds while state.key stays unchanged.** This was independently observed. Thus the limitation is broader than restoring the entire directory: an old authentic state file alone can undo revocations with the same key. Treat restore/rollback prevention as requiring an independent monotonic anchor; audit pins reveal lost/changed history only if the associated log is compared and do not automatically block state rollback.
- Authority operator, deployment filesystem, authority public-key provisioning, and node clocks are trusted. No web wrapper is supplied. Exposing setup/revoke/authority CLI to untrusted users would break the trust model; this is an architectural deployment constraint, not an adapter contract vulnerability.
- Unbounded audit growth and monotonic revocation growth remain documented availability limits. No uncontrolled exhaustion was attempted. Local 4-worker/13-operation concurrency test retained revocation and a valid chain.
- Frontend is a local unsigned snapshot viewer, not a live operator console. Importing `valid` does not prove anything cryptographically. It makes no backend authorization decisions. No observed localStorage, sessionStorage, API credentials, raw HTML sinks, cookie/session auth or network API calls. CSRF/CORS/authenticated endpoint testing is not applicable to the supplied static UI. Production headers and passive ZAP scan were not tested; ZAP was unavailable.

## Evidence, dependencies and limitations of completeness

Public validator passes; project static/tree+history regex gates pass; npm audit returns zero advisories (121 dependency inventory entries). These tools are not proofs of safety. No Gitleaks, Bandit, Semgrep, pip-audit, Hypothesis or ZAP was installed; none was represented as run. No Python vulnerability-database audit completed. Runtime source imports showed no ML components or custom cipher. Cryptographic validation wraps standard primitives, not a custom cipher. NIST reference: [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final); installed API/version was inspected locally and exercised, not inferred from newest pqcrypto API.

The existing suite excluding pre-existing untracked fuzz/differential module completed successfully, with 18 Windows/POSIX skips. Its successful run is corroborative, not independent proof. Its initial sandboxed attempt had temporary-directory access errors; rerun outside sandbox completed. Existing collected counts are in evidence/existing-collection.txt. Frontend has 10 passing tests and a passing typecheck. Demo completed with real signed logs feeding alerts. That CLI demo does not establish browser integration.

Independent tests are bounded; assertions expressing unresolved invariants deliberately fail. See `evidence/independent.txt`, XML and TEST_MATRIX.md. One original crash-test assertion wrongly retried an already acknowledged rotation, correctly rejected by the application; that test was corrected and all five crash cases pass. It is excluded from findings.

Not completed: independent clean read-only Linux evaluation, organizer sandbox, full OS ACL review, comprehensive arbitrary-point crash/concurrent-rotation campaign, every possible malformed node/list/CLI input, dependency advisory verification for Python, peak process RSS, browser interaction and passive ZAP. This report is a broad implemented-code assessment with reproduced defects, not exhaustive assurance of every requested phase. No claim of zero undiscovered vulnerabilities is justified.

## Final judgment and demo preparation

1. **Automated evaluation:** narrow public validator ready when submitted from c5; independent hidden tests remain uncertain.
2. **Live assessment:** conditional/no for broad security claims until SA-005/SA-006 are resolved and detector claims corrected.
3. **Five most important weaknesses:** SA-005 permission restoration, SA-006 attribution, SA-002 scope validation, SA-004 revocation validation, SA-001 live damaged-history handling. SA-003 also undermines timing claims.
4. **Supported differentiators:** real PQ device signatures; authenticated courier policies; bounded disconnected-node fail-closed behavior under trusted clocks; pinned audit-prefix verification; journaled rotation at tested durable stages.
5. **Qualify/remove claims:** universal recovery preserving all permissions; every append detecting all log damage; every signed actor being authenticated; scope-correct approvals; streaming detection timestamps; live frontend integration; full rollback resistance. Continue explicitly excluding goals 9–12.
6. **Estimated score:** 64/100 conservative scenario; see JUDGE_SCORE_ESTIMATE.md. Not an official result.
7. **Goals independently VERIFIED:** 4/12 (1, 2, 3, 5), with scope/assumptions documented. Goals 4, 6, 7, 8 partial; 9–12 unsupported.
8. **Priority:** recovery configuration and grant tombstones; authenticated attribution; approval validation; timing evidence; accurate docs and final clean Linux submission run.
9. **Five-minute demo:** normal owner read, wrong-owner denial, KEM proof checked by an independent client; device revocation on current/delayed/stale nodes with legitimate-user availability trade-off; rotation recovery; externally pinned audit tampering; real-log suspicious grant/movement alert with honest limitations. Use the CLI demo as actual integration evidence.
10. **Prepare answers:** Why is adapter actor trusted? Who authorizes enrollment/rotation? Why does KEM proof not authenticate the server? What happens to legitimate offline users? What bounds clocks? Can old authentic state restore access? Where is the backup ledger and can it be lost? Which key authenticates checkpoints? Can the logger lie? Are timing results streaming or batch? Why does changing session evade movement grouping? What does the browser actually verify?
