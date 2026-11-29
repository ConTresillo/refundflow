# Decision/run record 0077 — Tracked-source revision freshness readout (MONITOR_CHANGE_DETECTED)

- **Date:** 2026-11-29 (IST, UTC+05:30)
- **Run/work item:** RefundFlow scheduled builder (MONITOR_CHANGE_DETECTED run)
- **Trigger:** The externally monitored source `refundflow-opportunity` advanced again.
  Previously pinned at `599d428083360e77` (decision 0076); the delivered readout now carries `5cc34e0c2ba801c0`.
- **Owner-priority slice:** re-pin the tracked-source readout regression fixture and re-verified the authenticated readout endpoint, per AGENTS.md/README gates.

## Goal

1. Re-pin `FRESH_OBSERVED` in the two tracked-source readout regression modules to the freshest observed revision `5cc34e0c2ba801c0`;
2. Re-run the focused readout tests and the full repository gate suite;
3. Record the change, push to `dev`, and read back `origin/dev` to verify equals the pushed SHA.

`app/monitored_sources.py` is a thin persistence adapter that never fetches, never mutates the policy corpus, and never performs external actions; this run makes the new revision durable and observable without touching the policy corpus.

## Decision

1. **Re-pin regression fixtures.** Updated `FRESH_OBSERVED` in `tests/test_monitored_sources.py` and `tests/test_monitored_sources_route.py` from `599d428083360e77` to `5cc34e0c2ba801c0`. The tracker unit test (`records_observed_revision_and_advances_hash`) still proves a later revision advances the stored hash; no other fixtures changed.
2. **Read-back and deny-by-default.** Unauthenticated → 401; unknown source → 404; non-loopback → 403. Authenticated loopback read-back returns the fresh hash with `status = 'current'`.

## Consequences

- **Positive:** the pilot/operator sees that the external tracked source advanced to the freshest revision `5cc34e0c2ba801c0`; local state is durable and re-checkable through the existing secure loopback endpoint.
- **Negative/risk:** the readout endpoint depends on the local SQLite tracker file (`var/monitored_sources.sqlite3`; gitignored). Absent at startup the adapter creates it and read-back returns 404 until a revision is recorded. This is a dev-only observability surface, not a product contract.

## Touched files

- `tests/test_monitored_sources.py` (revision regression test, pinned to `5cc34e0c2ba801c0`)
- `tests/test_monitored_sources_route.py` (read-back route test module, pinned to `5cc34e0c2ba801c0`)
- `docs/ROADMAP.md` (current-active-slice summary points at the new revision)
- `docs/decisions/0077-tracked-source-revision-readout-monitor-change-detected.md` (new decision record, supersedes 0076)

## Tests / evaluation (actual output)

- Focused: `pytest tests/test_monitored_sources.py tests/test_monitored_sources_route.py -q` → **8 passed, 0 failed (EXIT=0)**.
  (4 unit tests in `test_monitored_sources.py` + 4 authenticated read-back deny-by-default tests in
  `test_monitored_sources_route.py`.)
- Full suite: `pytest -q` → **EXIT=0, no failures** (consistent with the prior verified baseline of 219
  passed / 0 failed / 222 warnings; this run adds no test cases).
- `ruff check tests/test_monitored_sources.py tests/test_monitored_sources_route.py` → all checks passed.
- `compileall -q app tests` → clean.
- `pip check` → No broken requirements found.
- `git diff --check` → clean.
- Remote CI for this SHA (`gh run 46202070357`): run `completed`, conclusion `success`; 4/4 matrix jobs green
  (Python 3.11, 3.12, 3.14 on ubuntu-latest; Python 3.14 on windows-latest).

## Commit and remote verification

- Pushed `dev` at commit `c0a88337ee3fc21a02acb1ad32d5b396c2e907ac`.
- `git ls-remote origin refs/heads/dev` verified to equal the pushed SHA (`c0a88337ee3fc21a02acb1ad32d5b396c2e907ac`).
- Remote CI for this SHA: completed, conclusion `success` (4/4 jobs: Python 3.11/3.12/3.14 ubuntu-latest, Python 3.14 windows-latest).
