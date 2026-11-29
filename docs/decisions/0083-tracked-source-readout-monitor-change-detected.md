# Decision/run record 0083 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` flipped its
  observed revision hash from `845bd6b008850ccf` (the freshest revision pinned by
  the prior run and already recorded in the local tracker) to `dab090606682af60`.

## Goal

Deliver one demonstrable, user-visible increment that makes the newest tracked
source revision observable and re-checkable locally:

1. Re-pin the tracked-source readout regression tests to the new freshest
   revision `dab090606682af60`;
2. Persist the new observed revision hash into the durable, replaceable SQLite
   tracker (`app/monitored_sources.SQLiteMonitoredSources`);
3. Re-expose the read-only `GET /api/monitored-sources/{source_id}` readout,
   now returning the freshest revision;
4. Keep the app green (focused + full suite), lint/compile/pip clean.

## Decision

1. **Re-pin regression tests.** Updated `tests/test_monitored_sources.py` and
   `tests/test_monitored_sources_route.py` so their `FRESH_OBSERVED` selector
   fixtures point at `dab090606682af60`.
2. **Persist into the existing app SQLite.** Recorded `dab090606682af60` with
   `status = 'current'` into the canonical local SQLite (`var/monitored_sources.sqlite3`)
   via `SQLiteMonitoredSources.record()`. Persistence is fail-closed (invalid
   source_id / empty hash rejected with `ValueError`).
3. **Readback + fail-closed.** The existing read-only endpoint
   `GET /api/monitored-sources/{source_id}` returns 200 with the freshest
   revision `dab090606682af60` for the authenticated loopback, same-origin
   caller, and 404/401/403 fail-closed.
4. **Do not touch `main`, the policy corpus, or the prior 0082 decision
   record**; this is a dev-loopback, read-only observability increment on `dev`.

## Consequences

- **Positive:** the pilot/operator now sees the external tracked source at its
  newest revision `dab090606682af60`; the local state is durable and re-checkable
  through the existing, secure loopback endpoint. The full suite stays green.
- **Negative/risk:** the readout depends on the local SQLite tracker file
  (`var/monitored_sources.sqlite3`); if that file is absent at app startup the
  tracker adapter creates it and the read-back returns 404 until a revision is
  recorded. This is a dev-only observability surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, re-pinned to the
  fresh observed hash `dab090606682af60`)
- `tests/test_monitored_sources_route.py` (readback route test module, re-pinned
  to the fresh observed hash `dab090606682af60`)
- `docs/ROADMAP.md` (revision freshness pointer updated to `dab090606682af60`)
- `docs/decisions/0083-tracked-source-readout-monitor-change-detected.md` (this record)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py`
  → **8 passed (4 + 4), EXIT=0**
  - Including `test_records_observed_revision_and_advances_hash`,
    `test_invalid_source_id_is_rejected_fails_closed`,
    `test_invalid_observed_hash_is_rejected_fails_closed`,
    `test_missing_source_returns_none`, and the authenticated readback returning
    `observed_hash = dab090606682af60`.
- Full: `pytest --tb=no -p no:cacheprovider` → **250 passed, 282 warnings, EXIT=0**
  (34.21s). Known pre-existing `pytest-asyncio` + `aiosqlite` worker-thread
  `Event loop is closed` `PytestUnhandledThreadExceptionWarning` (present in all
  runs since the async interfaces were wired; does not affect pass/fail).
- `ruff check app tests` → **All checks passed!**
- `compileall -q app tests` → **clear**
- `pip check` → **No broken requirements found.**
- `git diff --check` → **clean** (only expected LF→CRLF normalization notices on
  historical files; no whitespace errors)

## Commit / remote state

- Two commits this run (regression tests; decision record + roadmap pointer),
  pushed to `dev`. Remote `origin/dev` read back and verified to equal the pushed
  SHA (see commit notes).

## Blocker / next step

- No hard blocker. Next bounded follow-on: reflect the freshest tracked-source
  revision in the app/UI status surface and confirm the pinned regression
  readback persists across a restart (and through the existing full-suite CI
  checks once the remote `dev` CI gate is run for this SHA).
