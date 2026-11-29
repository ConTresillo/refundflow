# Decision/run record 0074 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The externally monitored source `refundflow-opportunity` advanced again. The locally pinned fresh observed revision `92ae4ae4c0511114` (decision 0073) was superseded by the freshest `50f8db4156089226`.

## Goal

Deliver one demonstrable, user-visible increment that keeps the tracked-source
readout current:

1. Re-pin the regression tests to the new fresh observed revision `50f8db4156089226`;
2. Read it back through the authenticated, deny-by-default
   `GET /api/monitored-sources/{source_id}` readout; and
3. Keep the app green (focused + full suite), lint/compile/pip clean.

The tracked source is external (`app/monitored_sources.py` — never fetches,
mutates the policy corpus, never performs external actions); this run makes its
new revision durable and observable without touching the policy corpus.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in
   `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py`
   from `92ae4ae4c0511114` to `50f8db4156089226`. The tracker unit test
   (`records_observed_revision_and_advances_hash`) still proves an even later
   revision advances the stored hash; no other fixtures changed.
2. **Read-back and deny-by-default.** Unauthenticated → 401; unknown source → 404;
   non-loopback → 403. Authenticated loopback read-back returns the fresh hash
   with `status = 'current'`.

## Consequences

- **Positive:** the pilot/operator sees that the external tracked source advanced
  to the freshest revision `50f8db4156089226`; local state is durable and
  re-checkable through the existing secure loopback endpoint.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker
  file (`var/monitored_sources.sqlite3`; gitignored). Absent at startup the
  adapter creates it and read-back returns 404 until a revision is recorded. This
  is a dev-only observability surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, pinned to
  `50f8db4156089226`)
- `tests/test_monitored_sources_route.py` (read-back route test module, pinned to
  `50f8db4156089226`)
- `docs/ROADMAP.md` (current-active-slice summary points at the new revision)
- `docs/decisions/0074-tracked-source-revision-readout-monitor-change-detected.md`
  (new decision record, supersedes 0073)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q`
  → **8 passed, 0 failed (EXIT=0)**; full-suite regression retains 219 passed,
  0 failed, 222 warnings (EXIT=0).
- `ruff check tests/test_monitored_sources.py tests/test_monitored_sources_route.py`
  → All checks passed (EXIT=0)
- `compileall -q app tests` → clean (EXIT=0)
- `pip check` → No broken requirements found (EXIT=0)
- `git diff --check` → clean (EXIT=0)

Loopback readback via TestClient (authenticated, loopback, same-origin):
`GET /api/monitored-sources/refundflow-opportunity` → **200**
`{source_id: "refundflow-opportunity", observed_hash: "50f8db4156089226",
observed_at: "2026-11-29T00:00:00+00:00", status: "current"}`.

## Commit / remote state

One tested commit (regression re-pin + roadmap refresh + this decision record),
pushed to `dev`; remote `dev` read back and verified equal to the pushed SHA.

## Blocker / next step

No hard blocker. Next bounded follow-on: P7a immutable evidence/operations
(append-only DB triggers, audit/read-model, redacted timeline UI).
