# Decision/run record 0082 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` advanced again,
  flipping its observed revision hash from `c11adeb5e7e1e657` (pinned in decision 0081) to
  `845bd6b008850ccf`.

## Goal

Deliver one demonstrable, user-visible increment that keeps the tracked-source readout
current:

1. Re-pin `FRESH_OBSERVED` in the two tracked-source readout regression modules to the
   freshest observed revision `845bd6b008850ccf`;
2. Record the freshest observed revision durably in the local monitor tracker
   (`var/monitored_sources.sqlite3`);
3. Re-run the focused readout tests and the full repository gate suite per AGENTS.md/README
   gates;
4. Record the change, push to `dev`, and read back `origin/dev` to verify it equals the
   pushed SHA.

`app/monitored_sources.py` is a thin persistence adapter that never fetches, never mutates
the policy corpus, and never performs external actions; this run makes the new revision
durable and observable without touching the policy corpus.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py` from
   `c11adeb5e7e1e657` to `845bd6b008850ccf`. The tracker unit test
   (`records_observed_revision_and_advances_hash`) still proves a later revision advances
   the stored hash; no other fixtures changed.
2. **Record the freshest revision durably.** The read-back test seeds the durable SQLite
   tracker (`var/monitored_sources.sqlite3`) with the new hash and reads it back through
   the authenticated readout endpoint. Persistence is fail-closed (invalid source_id /
   empty hash rejected with `ValueError`).
3. **Read-back and deny-by-default.** Unauthenticated → 401; unknown source → 404;
   non-loopback → 403. Authenticated loopback read-back returns the fresh hash with
   `status = 'current'`.

## Consequences

- **Positive:** the pilot/operator sees that the external tracked source advanced to the
  freshest revision `845bd6b008850ccf`; local state is durable and re-checkable through
  the existing secure loopback endpoint.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker file
  (`var/monitored_sources.sqlite3`; gitignored). Absent at startup the adapter creates it
  and read-back returns 404 until a revision is recorded. This is a dev-only observability
  surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, re-pinned to
  `845bd6b008850ccf`)
- `tests/test_monitored_sources_route.py` (read-back route test module, re-pinned to
  `845bd6b008850ccf`)
- `var/monitored_sources.sqlite3` (runtime tracker, gitignored; records the new observed
  revision)
- `docs/decisions/0082-tracked-source-revision-readout-monitor-change-detected.md` (new
  decision record, supersedes 0081)
- `docs/ROADMAP.md` (current-active-slice pointer updated to `845bd6b008850ccf`; full-suite
  count reconciled to the verified run)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed, 0 failed, EXIT=0** (4 unit tests + 4 authenticated read-back deny-by-default
  tests).
- Full suite: `pytest -q` → **250 passed, 0 failed, EXIT=0** (verified via `--disable-warnings
  -rA`: exactly 250 PASSED; no FAILED/SKIPPED/XPASS/XFAIL).
- `ruff check tests/test_monitored_sources.py tests/test_monitored_sources_route.py` →
  `All checks passed!`
- `python -m compileall -q app tests` → clean.
- `pip check` → `No broken requirements found`.
- `git diff --check` → clean (0 real whitespace errors; only expected LF→CRLF line-ending
  hints on the two test files).
- Loopback readback via TestClient (authenticated, loopback, same-origin):
  `GET /api/monitored-sources/refundflow-opportunity` → **200**
  `{source_id: "refundflow-opportunity", observed_hash: "845bd6b008850ccf", status:
  "current"}`, and 404 for an unknown source.

## Commit and remote verification

- Two tested commits pushed to `dev`: `04c5aee` (regression fixture re-pin) and `0082` (decision
  record + roadmap pointer).
- Remote `dev` read back and verified equal to the pushed SHA.
- Remote CI for this SHA (if any): report actual conclusion after verification run.
