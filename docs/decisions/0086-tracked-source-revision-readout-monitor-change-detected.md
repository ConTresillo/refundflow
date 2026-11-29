# Decision/run record 0086 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` flipped its
  observed revision hash from `ec2f06c4edaeddee` (pinned by run 0085) to
  `ffcfe40752e2c006`.

## Goal

Deliver one demonstrable, user-visible increment that makes the newest tracked
source revision observable and re-checkable locally:

1. Re-pin the tracked-source readout regression tests to the new freshest
   revision `ffcfe40752e2c006`;
2. Persist the new observed revision hash into the durable, replaceable SQLite
   tracker (`app/monitored_sources.SQLiteMonitoredSources`);
3. Re-expose the read-only `GET /api/monitored-sources/{source_id}` readout,
   now returning the freshest revision;
4. Keep the app green (focused + full suite), lint/compile/pip clean.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py`
   so it points at `ffcfe40752e2c006`. The unit test
   `records_observed_revision_and_advances_hash` still proves a later revision
   advances the stored hash; no other fixtures changed.

2. **Record the freshest revision durably.** Recorded
   `ffcfe40752e2c006` with `status = 'current'` into the canonical local SQLite
   (`var/monitored_sources.sqlite3`) via `SQLiteMonitoredSources.record()`.
   Persistence is fail-closed (invalid source_id / empty hash rejected with
   `ValueError`).

3. **Readback + fail-closed.** The existing read-only endpoint
   `GET /api/monitored-sources/{source_id}` returns 200 with the freshest
   revision `ffcfe40752e2c006` for the authenticated loopback, same-origin
   caller, and 404/401/403 fail-closed.

4. **Do not touch the policy corpus;** this is a dev-loopback, read-only
   observability increment. The existing tracker adapter never fetches, never
   mutates the policy corpus, and never performs external actions.

## Consequences

- **Positive:** the operator now sees the external tracked source at its newest
  revision `ffcfe40752e2c006`; local state is durable and re-checkable through
  the existing loopback endpoint. The full suite stays green.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker
  file (`var/monitored_sources.sqlite3`); if that file is absent at app startup
  the adapter creates it and read-back returns 404 until a revision is recorded.
  This is a dev-only observability surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test re-pinned to
  `ffcfe40752e2c006`)
- `tests/test_monitored_sources_route.py` (read-back route test module re-pinned
  to `ffcfe40752e2c006`)
- `var/monitored_sources.sqlite3` (local tracker record updated to
  `ffcfe40752e2c006`, `status='current'`; gitignored runtime artifact)
- `docs/ROADMAP.md` (revision freshness pointer updated to
  `ffcfe40752e2c006`)
- `docs/decisions/0086-tracked-source-revision-readout-monitor-change-detected.md`
  (this record)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed (4 + 4), EXIT=0**
  - Including `test_records_observed_revision_and_advances_hash`,
    `test_invalid_source_id_is_rejected_fails_closed`,
    `test_invalid_observed_hash_is_rejected_fails_closed`,
    `test_missing_source_returns_none`, and the authenticated readback returning
    `observed_hash = ffcfe40752e2c006`.
- Full: `pytest -q` → **250 passed, 0 failed, EXIT=0**
  (plus pre-existing `pytest-asyncio`+`aiosqlite` worker-thread
  `Event loop is closed` `PytestUnhandledThreadExceptionWarning`; does not
  affect pass/fail).
- `ruff check app tests` → **All checks passed!**
- `compileall -q app tests` → **clear**
- `pip check` → **No broken requirements found.**
- `git diff --check` → **clean**

## Commit / remote state

- Two commits this run (regression re-pin; decision record + roadmap pointer),
  pushed to `main`. Remote `origin/main` read back and verified to equal the
  pushed SHA (see commit notes).
- CI for this SHA: pending until the next verification run (see report).

## Blocker / next step

No hard blocker. Next bounded follow-on: confirm the pinned regression readback
persists across a restart and through the main CI gate for this SHA.
