from __future__ import annotations

from pathlib import Path

from tests.test_policy_admin_web import make_client


def test_rag_lab_preview_chunks_without_writing_and_query_returns_scored_evidence(tmp_path: Path):
    client, headers = make_client(tmp_path)
    from app.iam import Document, DocumentGrant
    from app.iam_store import SQLiteIAMStore

    SQLiteIAMStore(tmp_path / "refundflow.sqlite3").put_document(
        Document(
            id="billing-refunds", tenant_id="northstar-retail", owner_user_id="alice.chen",
            category="billing-policy", scope="department:billing",
            grants=(DocumentGrant(subject_type="user", subject_id="alice.chen", permission="document.read"),),
        ),
        occurred_at="test",
    )
    page = client.get("/rag-lab")
    assert page.status_code == 200
    assert "not configured" in page.text
    assert "SQLite FTS5" in page.text

    preview = client.post(
        "/api/rag-lab/chunk-preview",
        headers=headers,
        json={
            "text": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen",
            "size_words": 8,
            "overlap_words": 2,
        },
    )
    assert preview.status_code == 200
    body = preview.json()
    assert [chunk["text"] for chunk in body["chunks"]] == [
        "one two three four five six seven eight",
        "seven eight nine ten eleven twelve thirteen fourteen",
        "thirteen fourteen fifteen sixteen seventeen",
    ]

    search = client.get(
        "/api/policy-search",
        params={"policy_id": "billing-refunds", "query": "legacyclaim", "as_of": "2026-06-02"},
    )
    assert search.status_code == 200
    evidence = search.json()
    assert len(evidence) == 1
    assert isinstance(evidence[0]["rank_score"], float)
    assert evidence[0]["rank_score"] <= 0
    assert evidence[0]["citation"].startswith("billing-refunds@1.0#")
