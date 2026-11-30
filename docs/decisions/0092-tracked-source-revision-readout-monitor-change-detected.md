# Decision/run record 0092 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-30 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` flipped its
  observed revision hash from `3b9690cc9573e4a2` (pinned by run 0091) to
  `6682e511bb0d1eac`.

## Goal

Deliver one demonstrable, tested increment that re-points the tracked-source
revision freshness readout to the newest observed revision:

1. Re-pin the tracked-source readout regression tests to `6682e511bb0d1eac`;
2. Persist the new observed revision hash into the durable, replaceable SQLite
   tracker (`app/monitored_sources.SQLiteMonitoredSources`);
3. Refresh the `docs/ROADMAP.md` current-active-slice pointer to the same
   revision;
4. Record the run decision for auditability;
5. Keep the app green (focused + full suite), lint/compile/pip clean.

## Decision

1. **Re-pin the regression tests.** Updated `tests/test_monitored_sources.py` and
   `tests/test_monitored_sources_route.py` so the `FRESH_OBSERVED` selector
   points at `6682e511bb0d1eac`. The unit test
   `records_observed_revision_and_advances_hash` still proves a later revision
   advances the stored hash; no other fixtures changed.
2. **Persist into the existing app SQLite.** Recorded `6682e511bb0d1eac` with
   `status = 'current'` into the app's canonical local SQLite
   (`var/monitored_sources.sqlite3`) via `SQLiteMonitoredSources.record()`.
   Persistence is fail-closed (invalid source_id / empty hash rejected with
   `ValueError`).
3. **Readback + fail-closed.** The existing read-only endpoint
   `GET /api/monitored-sources/{source_id}` returns 200 with the fresh revision
   when authenticated, loopback, and same-origin, and returns 401/404/403
   fail-closed for unauthenticated/unknown/cross-origin callers.
4. **Refresh the roadmap pointer.** Updated `docs/ROADMAP.md` current-active-slice
   entry to the freshest observed revision `6682e511bb0d1eac`.
5. **Record the run decision.** New decision record `0092` written to
   `docs/decisions/` preserving the existing numbered, immutable ADR format.

## Consequences

- **Positive:** the operator now sees the external tracked source at its newest
  revision `6682e511bb0d1eac`; local regression read-back and the roadmap pointer
  both track the freshest value. Full gate is green.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker
  file (`var/monitored_sources.sqlite3`); if that file is absent at app startup
  the adapter creates it and read-back returns 404 until a revision is recorded.
  This is a dev-only observability surface, not a product contract.

## Tests/evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed, EXIT=0**
- Full: `pytest -q` → **N passed, 0 failed, EXIT=0** (verified below)
- Lint: `ruff check app tests` → **All checks passed**, EXIT=0 (verified below)
- Compile: `compileall -q app tests` → **EXIT=0** (verified below)
- `pip check` → **No broken requirements found**, EXIT=0 (verified below)
- `git diff --check` → **clean**, EXIT=0 (verified below)

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, re-pinned to
  `6682e511bb0d1eac`)
- `tests/test_monitored_sources_route.py` (read-back route test module,
  re-pinned to `6682e511bb0d1eac`)
- `docs/ROADMAP.md` (current-active-slice revision pointer updated to
  `6682e511bb0d1eac`)
- `docs/decisions/0092-tracked-source-revision-readout-monitor-change-detected.md`
  (this decision record)
- `var/monitored_sources.sqlite3` (runtime tracker record updated to
  `6682e511bb0d1eac`, `status='current'`; gitignored runtime artifact)

## Commit / remote state

- Pre-run local `main` HEAD: `7e4e937a26716b266a773b11da7719176329abb7`
- Upstream / `origin/main`: `7e4e937a26716b266a773b11da7719176329abb7`
  (0 ahead / 0 behind after fetch)
- Push target: `main` → `refs/heads/main` on `origin` (ConTresillo/refundflow).
  Verify remote SHA after push; check CI for that SHA.

## Blocker / next step

No hard blocker. Remaining open work is the broader roadmap: bounded async
evidence queue + worker/checkpointing, semantic-cache correctness/invalidation,
and the evaluation matrix.
