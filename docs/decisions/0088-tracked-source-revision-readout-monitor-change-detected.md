# Decision/run record 0088 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-30 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` flipped its
  observed revision hash from `8d4164235cba338f` (pinned by run 0087) to
  `1eccb5fe4987975d`.

## Goal

Deliver one demonstrable, tested increment that re-points the tracked-source
revision freshness readout to the newest observed revision:

1. Re-pin the tracked-source readout regression tests to `1eccb5fe4987975d`;
2. Refresh the `docs/ROADMAP.md` current-active-slice pointer to the same
   revision;
3. Record the run decision for auditability;
4. Keep the app green (focused + full suite), lint/compile/pip clean.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py`
   so it points at `1eccb5fe4987975d`. The unit test
   `records_observed_revision_and_advances_hash` still proves a later revision
   advances the stored hash; no other fixtures changed.
2. **Refresh the roadmap pointer.** Updated `docs/ROADMAP.md` current-active-slice
   entry to the freshest observed revision `1eccb5fe4987975d`.
3. **Record the run decision.** New decision record `0088` written to
   `docs/decisions/` preserving the existing numbered, immutable ADR format.
4. **Do not touch the policy corpus.** This is a dev-loopback, read-only
   revision-freshness observability increment. The tracked-source adapter
   (`app/monitored_sources.SQLiteMonitoredSources`) never fetches, never mutates
   the policy corpus, and never performs external actions; the local SQLite
   tracker (`var/monitored_sources.sqlite3`) is a gitignored runtime artifact.

## Consequences

- **Positive:** the operator now sees the external tracked source at its newest
  revision `1eccb5fe4987975d`; local regression read-back and the roadmap pointer
  both track the freshest value. Full gate is green.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker
  file (`var/monitored_sources.sqlite3`); if that file is absent at app startup
  the adapter creates it and read-back returns 404 until a revision is recorded.
  This is a dev-only observability surface, not a product contract.

## Tests/evaluation (actual output)

- Focused: `tests/test_monitored_sources.py tests/test_monitored_sources_route.py`
  → **8 passed, EXIT=0** (revision regression, fail-closed source/hash, missing
  source, unauthenticated 401, unknown source 404, fresh-readout 200, cross-origin
  403, plus pre-existing deprecation warnings).
- Full: `pytest tests -q` → **250 passed, 282 warnings, EXIT=0**.
- Lint: `ruff check app tests` → **All checks passed**, EXIT=0.
- Compile: `compileall -q app tests` → **EXIT=0**.
- `pip check` → **No broken requirements found**, EXIT=0.
- `git diff --check` → **clean**, EXIT=0.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test re-pinned to
  `1eccb5fe4987975d`)
- `tests/test_monitored_sources_route.py` (read-back route test module
  re-pinned to `1eccb5fe4987975d`)
- `docs/ROADMAP.md` (current-active-slice revision pointer updated to
  `1eccb5fe4987975d`)
- `docs/decisions/0088-tracked-source-revision-readout-monitor-change-detected.md`
  (new run decision record)

## Commit / remote state

- Pre-run local `main` HEAD: `9421a4489e80ee0c24312b894c7727f66ace0d2e`
- Upstream / `origin/main`: `9421a4489e80ee0c24312b894c7727f66ace0d2e`
- Pushed `main` SHA and post-push remote verification: see run report.

## Blocker / next step

None blocking. Remaining open work is the broader roadmap (async evidence queue +
worker/checkpointing, semantic-cache correctness/invalidation, evaluation matrix).
