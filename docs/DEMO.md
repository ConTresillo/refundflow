# RefundFlow local demo (Phase 1)

This local demo provides a visible FastAPI UI and a development-only identity selector. It does **not** implement OIDC or production authentication. Permission-scoped RAG is exercised against local synthetic grants, but those demo identities are not a production trust boundary.

## Run on Windows

1. From the repository root, double-click `setup-demo.bat` once. It creates `.venv` on the repository drive and installs the project's declared dependencies.
2. Double-click `run-demo.bat`.
3. Open <http://127.0.0.1:8000> in a browser. Close the console window to stop the server.

Manual equivalent from the repository root:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
set REFUNDFLOW_ENV=development
.venv\Scripts\python.exe -m uvicorn app.web:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

The app defaults to `REFUNDFLOW_ENV=production`; the demo mode must be enabled explicitly. The development launcher binds to loopback and disables Uvicorn proxy-header rewriting. The app rejects non-loopback peers and standard forwarded-IP/host/proto headers; login/logout require a CSRF token and a matching `Origin` header (missing or mismatched origins are rejected). **Do not run behind a reverse proxy, tunnel, or multi-worker server**; the simulator cannot establish a trusted client address through an intermediary.

The demo launcher also enables the durable local evidence worker. Evidence runs submitted through the UI are processed from the SQLite outbox and recover in-flight rows after a normal process restart. To run the UI without the worker for development, set `REFUNDFLOW_EVIDENCE_WORKER=0` before starting the app; readiness reports not ready and evidence-run submissions return 503 while it is disabled. This remains a single-process local simulation, not a production worker deployment.

## Run the Policy Change Lab (optional)

The lab is a separate, explicitly enabled development feature. It modifies only a local synthetic policy workspace and its SQLite catalog/index. The selected seeded identity is a simulator—not real authentication or authorization. Run this from the repository root:

```bat
set REFUNDFLOW_ENV=development
set REFUNDFLOW_POLICY_LAB=1
set REFUNDFLOW_DATA_DIR=E:/RefundFlowData
.venv\Scripts\python.exe -m uvicorn app.web:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

Use an appropriate non-C: data path for `REFUNDFLOW_DATA_DIR`; omit it to use the repository-local `var` directory. Open <http://127.0.0.1:8000>, choose a seeded identity, then select **Open the local Policy Change Lab** or visit `/policies`. Choose a policy and propose a new version. Creating a draft does not change the current version. Inspect the diff, acknowledge that exact diff, then publish. The result page reports the catalog/index counts and confirms that the active SQLite chunks and FTS rows match the reviewed version. Search terms from the new clause to verify citations and evidence.

Open <http://127.0.0.1:8000/rag-lab> for the RAG workbench. The live preview uses deterministic whitespace word windows with adjustable size/overlap and shows exact word ranges. In `/policies`, use the same chunk settings on a reviewed new version; publishing writes the versioned chunks into SQLite FTS5. Retrieval is permission-scoped lexical search and displays actual BM25 ranks and citations. Embeddings and generated answers are labeled unconfigured; the workbench does not pretend either ran. User-uploaded local text is preview-only until added to a reviewed policy draft. The simulation remains loopback-only.

Published versions and drafts persist under the configured workspace and are not overwritten on restart. Do not edit workspace policy JSON directly: source drift is reported and not silently synchronized. No scheduled activation, withdrawal/expiry UI, explicit rollback, vector search, answer-generating LLM, enterprise IAM, or production authorization is included. The review step demonstrates operator confirmation, not a multi-person approval control. Keep the server loopback-only; never expose the lab publicly.


Choose Alice Chen or Bob Patel in the Northstar Retail tenant, or Dana Ross in Contoso Logistics. The page displays the selected fixture's tenant, groups, and informational demo role. `GET /api/me` returns the server-resolved identity; `/health/live` and `/health/ready` expose liveness/readiness. The browser login/logout actions use CSRF tokens. Only identities loaded from `app/dev_identities.json` can be selected; client-supplied identity, tenant, group, and role headers are ignored.

## Security and fidelity limits

- This is a *simulator*, not an OIDC login: users can choose any seeded identity. There are no passwords, external identity provider, signed JWTs, or authorization decisions.
- The identity mapping is behind an `IdentityPort`, but no OIDC adapter or issuer/client configuration exists yet. Demo roles are display-only; no document access is granted or denied by them.
- Session IDs are random opaque tokens stored server-side in process memory. Cookies are HttpOnly, SameSite=Lax, and expire after one hour. Sessions are lost on restart; use one Uvicorn worker. This local HTTP cookie is not suitable for production or multi-instance deployment.
- The fixture data is synthetic. No customer records or external service calls are used.
- Docker is not required for this slice. The current environment has no Docker executable or configured OIDC provider.

With `REFUNDFLOW_ENV=production`, the root page and readiness check report that no trusted identity provider is configured; development login and `/api/me` are disabled. Do not expose this app publicly.
