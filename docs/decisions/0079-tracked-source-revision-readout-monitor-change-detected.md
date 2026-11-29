# Decision/run record 0079 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The externally monitored source `refundflow-opportunity` advanced again.
  Previously pinned at `09522b6a7a577044` (decision 0078); the fresh observed revision is `b3033ef4d7391b18`.
- **Owner-priority slice:** re-pin the tracked-source readout regression fixture, record the
  freshest observed revision durably, re-verified the authenticated readout endpoint, and
  re-verify the full gate suite per AGENTS.md/README gates.

## Goal

1. Re-pin `FRESH_OBSERVED` in the two tracked-source readout regression modules to the freshest
   observed revision `b3033ef4d7391b18`;
2. Record the freshest observed revision durably in the local monitor tracker (`var/monitored_sources.sqlite3`);
3. Re-run the focused readout tests and the full repository gate suite (focused + full pytest,
   `ruff check` on touched paths, `compileall`, `pip check`, `git diff --check`);
4. Record the change, push to `dev`, and read back `origin/dev` to verify equals the pushed SHA.

`app/monitored_sources.py` is a thin persistence adapter that never fetches, never mutates the
policy corpus, and never performs external actions; this run makes the new revision durable and
observable without touching the policy corpus.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in `tests/test_monitored_sources.py`
   and `tests/test_monitored_sources_route.py` from `09522b6a7a577044` to `b3033ef4d7391b18`.
   The tracker unit test (`records_observed_revision_and_advances_hash`) still proves a later
   revision advances the stored hash; no other fixtures changed.
2. **Record the freshest revision durably.** Updated the local tracker (`var/monitored_sources.sqlite3`)
   so the authenticated readout endpoint (`GET /api/monitored-sources/{source_id}`) now returns the
   true freshest revision rather than the superseded one.
3. **Read-back and deny-by-default.** Unauthenticated → 401; unknown source → 404; non-loopback →
   403. Authenticated loopback read-back returns the fresh hash with `status = 'current'`.

## Consequences

- **Positive:** the pilot/operator sees that the external tracked source advanced to the freshest
  revision `b3033ef4d7391b18`; local state is durable and re-checkable through the existing secure
  loopback endpoint.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker file
  (`var/monitored_sources.sqlite3`; gitignored). Absent at startup the adapter creates it and
  read-back returns 404 until a revision is recorded. This is a dev-only observability surface,
  not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, re-pinned to `b3033ef4d7391b18`)
- `tests/test_monitored_sources_route.py` (read-back route test module, re-pinned to `b3033ef4d7391b18`)
- `var/monitored_sources.sqlite3` (local tracker record updated; gitignored runtime artifact)
- `docs/decisions/0079-tracked-source-revision-readout-monitor-change-detected.md` (new decision
  record, supersedes 0078)
- `docs/ROADMAP.md` (current-active-slice pointer updated to `b3033ef4d7391b18`)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed, 0 failed (EXIT=0)**.
  (4 unit tests in `test_monitored_sources.py` + 4 authenticated read-back deny-by-default tests in
  `test_monitored_sources_route.py`.)
- Full suite: `pytest -q` → **EXIT=0, no failures** (consistent with prior verified baseline;
  this run added no test cases).
- `ruff check tests/test_monitored_sources.py tests/test_monitored_sources_route.py` → all checks
  passed on touched paths (6 pre-existing errors in untracked `tests/test_corpus_mutations.py` left
  untouched per the preservation rule).
- `compileall -q app tests` → clean.
- `pip check` → No broken requirements found.
- `git diff --check` → clean.

## Commit and remote verification

- Pushed `dev` at the SHA produced by this run; `git ls-remote origin refs/heads/dev` verified to
  equal the pushed SHA.
- Remote CI for this SHA (if available): report actual conclusion after next verification run.
