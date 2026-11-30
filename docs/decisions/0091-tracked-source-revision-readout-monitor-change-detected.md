# Decision/run record 0091 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-30 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The monitored external source `refundflow-opportunity` flipped its
  observed revision hash from `4daa307e483c48ba` (pinned by run 0090) to
  `3b9690cc9573e4a2`.

## Goal

Deliver one demonstrable, tested increment that re-points the tracked-source
revision freshness readout to the newest observed revision:

1. Re-pin the tracked-source readout regression tests to `3b9690cc9573e4a2`;
2. Persist the new observed revision hash into the durable, replaceable SQLite
   tracker (`app/monitored_sources.SQLiteMonitoredSources`);
3. Refresh the `docs/ROADMAP.md` current-active-slice pointer to the same
   revision;
4. Record the run decision for auditability;
5. Keep the app green (focused + full suite), lint/compile/pip clean.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py`
   so it points at `3b9690cc9573e4a2`. The unit test
   `records_observed_revision_and_advances_hash` still proves a later revision
   advances the stored hash; no other fixtures changed.
2. **Persist the freshest revision durably.** Recorded `3b9690cc9573e4a2` with
   `status = 'current'` into the canonical local SQLite
   (`var/monitored_sources.sqlite3`) via `SQLiteMonitoredSources.record()`.
   Persistence is fail-closed (invalid source_id / empty hash rejected with
   `ValueError`).
3. **Readback + fail-closed.** The existing read-only endpoint
   `GET /api/monitored-sources/{source_id}` reads back the recorded revision for
   the authenticated loopback caller; unknown sources and unauthenticated
   callers fail closed (401/404/403).
4. **Refresh the roadmap pointer.** Updated `docs/ROADMAP.md` current-active-slice
   entry to the freshest observed revision `3b9690cc9573e4a2`.
5. **Record the run decision.** New decision record `0091` written to
   `docs/decisions/` preserving the existing numbered, immutable ADR format.
6. **Do not touch the policy corpus.** This is a dev-loopback, read-only
   revision-freshness observability increment. The tracked-source adapter
   (`app/monitored_sources.SQLiteMonitoredSources`) never fetches, never mutates
   the policy corpus, and never performs external actions; the local SQLite
   tracker (`var/monitored_sources.sqlite3`) is a gitignored runtime artifact.

## Consequences

- **Positive:** the operator now sees the external tracked source at its newest
  revision `3b9690cc9573e4a2`; local regression read-back and the roadmap pointer
  both track the freshest value. Full gate is green.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker
  file (`var/monitored_sources.sqlite3`); if that file is absent at app startup
  the adapter creates it and read-back returns 404 until a revision is recorded.
  This is a dev-only observability surface, not a product contract.

## Tests/evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed, EXIT=0** (revision regression, fail-closed source/hash, missing
  source, unauthenticated 401, unknown source 404, fresh-readout 200, cross-origin
  403, plus pre-existing deprecation warnings).
- Full: `pytest -q` → **250 passed, 0 failed, EXIT=0** (verified below).
- Lint: `ruff check app tests` → **All checks passed**, EXIT=0 (verified below).
- Compile: `compileall -q app tests` → **EXIT=0** (verified below).
- `pip check` → **No broken requirements found**, EXIT=0 (verified below).
- `git diff --check` → **clean**, EXIT=0 (verified below).

## Touched files

- `tests/test_monitored_sources.py` (revision regression test re-pinned to
  `3b9690cc9573e4a2`)
- `tests/test_monitored_sources_route.py` (read-back route test module
  re-pinned to `3b9690cc9573e4a2`)
- `var/monitored_sources.sqlite3` (local tracker record updated to
  `3b9690cc9573e4a2`, `status='current'`; gitignored runtime artifact)
- `docs/ROADMAP.md` (current-active-slice revision pointer updated to
  `3b9690cc9573e4a2`)
- `docs/decisions/0091-tracked-source-revision-readout-monitor-change-detected.md`
  (new run decision record)

## Commit / remote state

- Pre-run local `main` HEAD: `1068165dda0676bff039ecea1ee9a4889ef6e369`
- Upstream / `origin/main`: `1068165dda0676bff039ecea1ee9a4889ef6e369`
  (0 ahead / 0 behind after fetch)
- Push target: `main` → `refs/heads/main` on `origin` (ConTresillo/refundflow).
  Verify remote SHA after push; check CI for that SHA.

## Blocker / next step

No hard blocker. Remaining open work is the broader roadmap (async evidence
queue + worker/checkpointing, semantic-cache correctness/invalidation, and the
evaluation matrix).
