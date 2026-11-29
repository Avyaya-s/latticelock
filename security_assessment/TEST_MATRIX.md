# Executed test matrix

All independent cases use generated synthetic keys and OS temporary state. Production code unchanged. Exact assertions, expected responses and field mutations are in `../tests/security/test_independent.py`; raw stdout/stderr assertions and failures in evidence/independent.txt and independent.xml. A passing case can contain several related checks. These are 56 pytest cases, not 56 exhaustively covered requirements.

Reproduce from workspace:

```powershell
.venv/Scripts/python.exe -B -m pytest tests/security -v --tb=short -p no:cacheprovider
.venv/Scripts/python.exe -B tests/security/measure.py
```

| Case | Expected | Observed | Status |
|---|---|---|---|
| `test_adapter_policy[alice-a-True]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_policy[bob-b-True]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_policy[bob-a-False]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_policy[missing-a-False]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_policy[alice-missing-False]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_policy[disabled-d-False]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_revoke_duplicate_and_reset` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_kem_proof_independent_client` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[[]]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[null]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":"read","op":"setup"}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":NaN}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":Infinity}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":1e999}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":{}}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":"read","actor":null,"asset":"a","request_id":"r"}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":"protected_read","actor":"alice","asset":"a","challenge":"c","public_key":"!"}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[{"op":"read","actor":"\ud800","asset":"a","request_id":"r"}]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[[[[[[[[[[[[[[[[[[[0]]]]]]]]]]]]]]]]]]]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_adapter_invalid_inputs[\xff]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_opaque_identifiers_and_log_injection[]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_opaque_identifiers_and_log_injection[a\n{"decision":"allow"}\r\u2028]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_opaque_identifiers_and_log_injection[../x\x00]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_opaque_identifiers_and_log_injection[\u2603]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_opaque_identifiers_and_log_injection[name4]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_state_corruption_denies` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_bounded_concurrency_revocation` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_node_authentication_replay_and_binding` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_node_revocation_grants_and_replacement` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_forged_old_future_stale_policy` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_rotation_cutoff` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_backup_keeps_revocations_and_grant_removals` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[edit]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[delete]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[reorder]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[truncate]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[partial]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_pinned_audit_detects_damage[checkpoint]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_live_append_must_reject_earlier_log_damage` | Required invariant asserted in test | AssertionError: damaged history still permits a protected read assert (0 != 0 or {'decision': ...'synthetic-A'} == {'decision': 'deny'}  +  where 0 = CompletedProcess(args=['C:\\Users\\Madhu\\OneDrive\\Desktop\\Projects\ | FAIL |
| `test_detector_approval_scope_required` | Required invariant asserted in test | AssertionError: {'wrong-scope': 'approved_change'} assert 'approved_change' == 'unexpected_role_change'      - unexpected_role_change   + approved_change | FAIL |
| `test_detector_cannot_emit_before_evidence_arrives` | Required invariant asserted in test | AssertionError: alert timestamp predates receipt of necessary evidence assert '2026-01-01T00:00:03.000Z' >= '2026-01-01T00:00:30.000Z' [+2 more lines; full report in element text] | FAIL |
| `test_detector_unauthorized_revoke_does_not_suppress_alert` | Required invariant asserted in test | AssertionError: {'e1': 'routine_denial', 'e2': 'routine_denial'} assert False  +  where False = any(<generator object test_detector_unauthorized_revoke_does_not_suppress_alert.<locals>.<genexpr> at 0x000002075CF6D490>) | FAIL |
| `test_backup_removal_survives_authority_without_attached_vault` | Required invariant asserted in test | AssertionError: removed grant restored assert {'decision': ...'synthetic-A'} == {'decision': 'deny'}      Differing items:   {'decision': 'allow'} != {'decision': 'deny'}   Left contains 1 more item:   {'body': 'syntheti | FAIL |
| `test_owner_mismatch_not_attributed_to_victim` | Required invariant asserted in test | AssertionError: denied impersonation is attributed to the victim assert 'bob' != 'bob' | FAIL |
| `test_external_process_kill_rotation[prepared-1]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_external_process_kill_rotation[committed-2]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_external_process_kill_rotation[applied-2]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_external_process_kill_rotation[published-2]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_external_process_kill_rotation[acknowledged-2]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_backup_corruption_fallback` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_single_state_rollback_is_documented_limit` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_disconnected_revocation_bound[-2]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_disconnected_revocation_bound[0]` | Required invariant asserted in test | Assertions satisfied | PASS |
| `test_disconnected_revocation_bound[2]` | Required invariant asserted in test | Assertions satisfied | PASS |

## Other executed checks

| Check | Expected | Observed | Status |
|---|---|---|---|
| Official validator, actual c5/track4_service.py | Lost-device JSON contract and no key-marker output | All public checks passed | PASS |
| Existing pytest excluding pre-existing untracked fuzz/differential module | Existing suite green | Completed successfully; 18 Windows/POSIX skips; initial sandbox temp permission error resolved by approved rerun | PASS with skips |
| Existing project check_all --skip-tests | Static, history regex, layout, validator gates | ALL CHECKS PASSED (evidence/project-gates.txt) | PASS |
| frontend npm test | Parser/view data invariants | 10/10 passed | PASS |
| frontend npm run check | TypeScript checks | Exit 0 | PASS |
| npm audit | Advisory lookup | Zero returned advisories; evidence/npm-audit.json | PASS for returned database |
| Actual demo/run_demo.py | Real log export -> detector -> signed alerts | ALL CHECKS PASSED, 2.1 seconds, evidence/demo.txt | PASS |
| Independent measurement campaign | Bounded samples, actual times | benchmarks.json, detector_metrics.json, revocation.json | EXECUTED |
| Independent detector corpus | Scenario labels, not implementation output as truth | 300 labelled events, 60 mismatches; two classes intentionally stress known gaps | PARTIAL |
| Immediate/delayed/never policy delivery | Enforcement within T+s, with clock allowance | Three real persisted nodes per skew run; offsets -2/0/+2; never-delivery first denial 8/10/12 simulated s | PASS |

## Not performed / limits

Daybreak cloud scan (tools unavailable), Gitleaks/Bandit/Semgrep/pip-audit/Hypothesis/ZAP (not installed), independent final Linux read-only run, organizer sandbox, live browser regression, production header review, arbitrary-instruction/power-loss crash testing, comprehensive concurrent-rotation campaign and every public CLI malformed-input combination. The existing untracked differential/fuzz module was read but excluded from the completed baseline suite. No claim it passed is made. Peak RSS not measured. No unrelated infrastructure tested.

Adapter malformed-input cases include missing fields/type confusion, invalid UTF-8/JSON, duplicate keys, NaN/Infinity/overflow numeric op, null, nested data, invalid Base64 and lone surrogate. Opaque identifiers test Unicode, empty, length 4096, newline/CR/U+2028, path-like text and null. Existing tests supply broader crypto size/error checks, but those are not independent coverage. The user-requested full property-based campaign remains unperformed.
