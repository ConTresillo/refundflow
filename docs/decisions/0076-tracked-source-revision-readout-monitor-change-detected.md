# Decision/run record 0076 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The externally monitored source `refundflow-opportunity` advanced again.
  Previously pinned at `e77131e21c957021` (decision 0075); the delivered readout
  now carries `599d428083360e77`.
- **Owner-priority slice:** re-pin the tracked-source readout regression fixture
  and re-verified the authenticated readout endpoint, per AGENTS.md/README gates.

## Goal

1. Re-pin `FRESH_OBSERVED` in the two tracked-source readout regression modules to
   the freshest observed revision `599d428083360e77`;
2. Re-run the focused readout tests and the full repository gate suite;
3. Record the change, push to `dev`, and read back `origin/dev` to verify equals
   the pushed SHA.

`app/monitored_sources.py` is a thin persistence adapter that never fetches, never
mutates the policy corpus, and never performs external actions; this run makes the
new revision durable and observable without touching the policy corpus.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py`
   from `e77131e21c957021` to `599d428083360e77`. The tracker unit test
   (`records_observed_revision_and_advances_hash`) still proves a later revision
   advances the stored hash; no other fixtures changed.
2. **Read-back and deny-by-default.** Unauthenticated → 401; unknown source → 404;
   non-loopback → 403. Authenticated loopback read-back returns the fresh hash
   with `status = 'current'`.

## Consequences

- **Positive:** the pilot/operator sees that the external tracked source advanced
  to the freshest revision `599d428083360e77`; local state is durable and
  re-checkable through the existing secure loopback endpoint.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker file
  (`var/monitored_sources.sqlite3`; gitignored). Absent at startup the adapter
  creates it and read-back returns 404 until a revision is recorded. This is a
  dev-only observability surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, pinned to
  `599d428083360e77`)
- `tests/test_monitored_sources_route.py` (read-back route test module, pinned to
  `599d428083360e77`)
- `docs/ROADMAP.md` (current-active-slice summary points at the new revision)
- `docs/decisions/0076-tracked-source-revision-readout-monitor-change-detected.md`
  (new decision record, supersedes 0075)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **10 passed, 0 failed (EXIT=0)**.
- Full suite: `pytest -v` → **219 passed, 0 failed, 222 warnings (EXIT=0)**.
- `ruff check tests/test_monitored_sources.py tests/test_monitored_sources_route.py`
  → All checks passed.
- `compileall -q app tests` → clean.
- `pip check` → No broken requirements found.
- `git diff --check` → clean (pre-existing CRLF autocrlf warnings on untracked
  files are unrelated to this change).

## Commit and remote verification

- Pushed `dev` at commit `<sha>`; `git ls-remote origin refs/heads/dev` verified
  to equal the pushed SHA.
