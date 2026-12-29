"""
test_api.py
Verification suite for the GATE CS 2027 Mastery Platform:
- 12 subjects, 22 chapters, 3,823 real PYQs (1987-2026) + 2,183 solver-verified practice Qs = 6,006 total
- 12 handwritten-feel notebook notes (/api/notebook/{id}) + legacy study pages (/api/notes/{id})
- 10-test full-length mock series (/api/mocks, blind /api/mocks/{id}, /api/mocks/{id}/evaluate)
- Exact NAT range & MSQ/MCQ/SUBJ grading, security controls, offline vendor bundle, and google-genai RAG
"""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from server.main import _grade_answer, app
from server.rag_engine import rag_engine

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "online"
    assert data["total_subjects"] == 12
    assert data["total_chapters"] == 22
    assert data["total_pyqs"] == 3823
    assert data["total_practice"] == 2183
    assert data["total_questions"] == 6006
    assert data["notebook_subjects"] == 12
    assert data["total_mocks"] == 10
    assert "questions_per_chapter" not in data
    assert data["avg_questions_per_chapter"] > 200
    assert data["gemini_model"] == rag_engine.model_name
    assert data["rag_chunks_indexed"] >= 6000
    assert set(data["token_usage"].keys()) == {
        "requests",
        "input_tokens",
        "output_tokens",
        "thought_tokens",
        "total_tokens",
    }


def test_security_headers_and_cors():
    resp = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert "Content-Security-Policy" in resp.headers
    assert "access-control-allow-origin" not in {k.lower() for k in resp.headers}

    local_resp = client.get("/api/health", headers={"Origin": "http://127.0.0.1:8000"})
    assert local_resp.headers.get("access-control-allow-origin") == "http://127.0.0.1:8000"
    assert local_resp.headers.get("access-control-allow-credentials") != "true"


def test_subjects_endpoint():
    resp = client.get("/api/subjects")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_subjects"] == 12
    assert len(data["subjects"]) == 12
    assert data["total_pyqs"] == 3823
    assert data["total_practice"] == 2183
    assert data["total_questions"] == 6006
    assert sum(s["pyq_count"] for s in data["subjects"]) == 3823
    assert sum(s["practice_count"] for s in data["subjects"]) == 2183
    assert sum(s["question_count"] for s in data["subjects"]) == 6006
    assert sum(s["chapter_count"] for s in data["subjects"]) == 22
    by_id = {s["id"]: s for s in data["subjects"]}
    assert by_id["discrete_mathematics"]["tier"] == "tier1"
    assert by_id["computer_organization"]["tier"] == "high_yield"
    assert by_id["digital_logic"]["tier"] == "high_yield"


def test_notebook_and_notes_endpoints():
    # New standalone handwritten-feel notebook notes
    nb_resp = client.get("/api/notebook/discrete_mathematics")
    assert nb_resp.status_code == 200
    nb = nb_resp.json()
    assert nb["subject_id"] == "discrete_mathematics"
    assert nb["tier"] == "tier1"
    assert len(nb["chapters"]) == 4
    first_formula = nb["chapters"][0]["formulas"][0]
    assert first_formula["variables"]
    assert first_formula["twists"]
    assert first_formula["partial_uses"]

    assert client.get("/api/notebook/nonexistent_subject").status_code == 404
    assert client.get("/api/notebook/invalid-name!").status_code == 400
    assert client.get("/api/notebook/..%2F..%2F.env").status_code in (400, 404)

    # Filter-vols reference study sheets
    resp = client.get("/api/notes/discrete_mathematics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["subject_id"] == "discrete_mathematics"
    assert len(data["chapters"]) == 4
    first_page = data["chapters"][0]["study_pages"][0]
    assert client.get(first_page).status_code == 200

    assert client.get("/api/notes/nonexistent_subject").status_code == 404
    assert client.get("/api/notes/invalid-name!").status_code == 400
    assert client.get("/api/notes/..%2F..%2F.env").status_code in (400, 404)


def test_filters_and_questions_endpoints():
    # Default source=pyq
    f_resp = client.get("/api/filters/digital_logic")
    assert f_resp.status_code == 200
    f_data = f_resp.json()
    assert f_data["total_questions"] == 313
    assert len(f_data["chapters"]) == 1
    assert len(f_data["chapters"][0]["subtopics"]) >= 10
    assert f_data["years"][0] >= 2025

    # Combined source=all returns normalized difficulty labels only
    f_all = client.get("/api/filters/discrete_mathematics?source=all")
    assert f_all.status_code == 200
    fa_data = f_all.json()
    assert fa_data["total_questions"] == 610
    assert set(fa_data["difficulties"].keys()).issubset({"easy", "normal", "hard"})

    # Practice-only query
    p_resp = client.get("/api/questions/computer_networks?source=practice&limit=500")
    assert p_resp.status_code == 200
    p_data = p_resp.json()
    assert p_data["total_available"] == 280
    assert all(q["source_type"] == "Practice" for q in p_data["questions"])

    # Invalid source / q_type return 400
    assert client.get("/api/questions/algorithms?source=bogus").status_code == 400
    assert client.get("/api/questions/algorithms?q_type=BOGUS").status_code == 400

    # Combined source=all
    a_resp = client.get("/api/questions/computer_networks?source=all&limit=1000")
    assert a_resp.status_code == 200
    assert a_resp.json()["total_available"] == 506

    # PYQ NAT image check
    q_resp = client.get("/api/questions/algorithms?page=1&limit=100&q_type=NAT")
    assert q_resp.status_code == 200
    q_data = q_resp.json()
    assert q_data["total_available"] == 53
    assert all(q["type"] == "NAT" for q in q_data["questions"])
    assert all(q["images"] for q in q_data["questions"])
    assert client.get(q_data["questions"][0]["images"][0]).status_code == 200

    # Search by ref_code
    s_resp = client.get("/api/questions/programming_data_structures?search=4.1.1")
    assert s_resp.status_code == 200
    matches = [q for q in s_resp.json()["questions"] if q["id"] == "PDS-4-1-1"]
    assert len(matches) == 1
    assert matches[0]["type"] == "MSQ"
    assert matches[0]["correct_answer"] == ["A", "B", "D"]


def test_mocks_endpoints_blind_and_evaluate():
    idx_resp = client.get("/api/mocks")
    assert idx_resp.status_code == 200
    idx = idx_resp.json()
    assert idx["total_mocks"] == 10
    assert len(idx["mocks"]) == 10

    # Blind blueprint strictly omits answers & solutions
    m_resp = client.get("/api/mocks/mock_01")
    assert m_resp.status_code == 200
    m_data = m_resp.json()
    assert m_data["duration_minutes"] == 180
    assert m_data["total_questions"] == 65
    assert m_data["total_marks"] == 100
    secs = {s["code"]: s["items"] for s in m_data["sections"]}
    assert len(secs["GA"]) == 10
    assert len(secs["CS"]) == 55
    assert sum(i["marks"] for i in secs["GA"]) == 15
    assert sum(i["marks"] for i in secs["CS"]) == 85

    forbidden = {
        "correct_answer",
        "detailed_solution",
        "pitfall_warning",
        "answer_min",
        "answer_max",
        "answer_raw",
        "textbook_ref",
        "tolerance",
    }
    for item in secs["GA"] + secs["CS"]:
        assert not (forbidden & set(item.keys())), f"Leaked answer field in {item['id']}"
        assert item["type"] in {"MCQ", "MSQ", "NAT"}

    # Evaluate endpoint rejects unknown/traversal mock IDs and computes exact marks
    assert client.get("/api/mocks/mock_99").status_code == 404
    assert client.get("/api/mocks/..%2Fsecret").status_code in (400, 404)

    eval_resp = client.post("/api/mocks/mock_01/evaluate", json={"answers": {}})
    assert eval_resp.status_code == 200
    ev = eval_resp.json()
    assert ev["total_questions"] == 65
    assert ev["unattempted"] == 65
    assert ev["total_score"] == 0.0
    assert ev["max_marks"] == 100.0


def test_quiz_evaluation_and_grading_edge_cases():
    resp = client.post(
        "/api/quiz/evaluate",
        json={
            "subject_id": "programming_data_structures",
            "answers": {
                "PDS-4-1-1": ["d", "a", "B"],  # MSQ order/case-insensitive
            },
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["correct"] == 1
    assert data["incorrect"] == 0

    assert client.post("/api/quiz/evaluate", json={"subject_id": "../bad", "answers": {}}).status_code == 422

    # NAT exact range grading
    assert _grade_answer("NAT", "11.85", "11.85", 0.01, answer_min=11.83, answer_max=11.87) is True
    assert _grade_answer("NAT", "11.83", "11.85", 0.01, answer_min=11.83, answer_max=11.87) is True
    assert _grade_answer("NAT", "11.88", "11.85", 0.01, answer_min=11.83, answer_max=11.87) is False
    assert _grade_answer("NAT", "nan", "3.15", 0.05) is False
    assert _grade_answer("NAT", "inf", "3.15", 0.05) is False
    assert _grade_answer("NAT", True, "1", 0.05) is False

    # MSQ edge cases
    assert _grade_answer("MSQ", ["c", "A"], ["A", "C"], 0.0) is True
    assert _grade_answer("MSQ", ["A"], ["A", "C"], 0.0) is False
    assert _grade_answer("MSQ", [], ["A", "C"], 0.0) is False

    # SUBJ returns None (never auto-marked wrong)
    assert _grade_answer("SUBJ", "my essay", None, 0.0) is None


def test_offline_pages_and_vendor_assets_served():
    for path in (
        "/index.html",
        "/notes.html",
        "/study.html",
        "/pyqs.html",
        "/workout.html",
        "/mocks.html",
        "/assets/css/style.css",
        "/assets/js/shared.js",
        "/assets/js/app.js",
        "/assets/js/notes.js",
        "/assets/js/mocks.js",
        "/assets/js/study-redirect.js",
        "/assets/js/calculator.js",
        "/assets/vendor/katex/katex.min.css",
        "/assets/vendor/katex/katex.min.js",
        "/assets/vendor/katex/contrib/auto-render.min.js",
        "/assets/vendor/dompurify/purify.min.js",
    ):
        resp = client.get(path)
        assert resp.status_code == 200, f"Missing asset: {path}"


def test_rag_query_uses_interactions_api_and_tracks_tokens():
    fake_interaction = SimpleNamespace(
        output_text="Core concept explanation with $O(n \\log n)$.",
        usage=SimpleNamespace(
            total_input_tokens=120,
            total_output_tokens=45,
            total_thought_tokens=10,
            total_tokens=175,
        ),
    )
    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.interactions.create.return_value = fake_interaction

    before = rag_engine.get_token_stats()
    with patch.object(rag_engine, "api_keys", ["TEST_KEY_NOT_REAL"]), patch(
        "server.rag_engine.genai.Client", return_value=mock_client
    ):
        result = rag_engine.query_gemini(
            user_query="Explain Master Theorem Case 2",
            subject_id="algorithms",
            chapter_title="Algorithms",
        )

    assert "O(n \\log n)" in result["answer"]
    assert result["usage"]["total_tokens"] == 175
    call_kwargs = mock_client.interactions.create.call_args.kwargs
    assert call_kwargs["store"] is False
    assert call_kwargs["model"] == rag_engine.model_name
    after = rag_engine.get_token_stats()
    assert after["total_tokens"] == before["total_tokens"] + 175


def test_notes_modules_endpoints():
    idx_resp = client.get("/api/notes-index")
    assert idx_resp.status_code == 200
    subs = idx_resp.json()["subjects"]
    assert len(subs) == 12
    assert all(6 <= s["module_count"] <= 7 for s in subs)
    assert sum(s["module_count"] for s in subs) == 81
    assert sum(s["topic_count"] for s in subs) == 229

    # Verify every single subject's module index and every single module page API resolves cleanly
    for s in subs:
        sub_id = s["id"]
        sm = client.get(f"/api/notes-modules/{sub_id}")
        assert sm.status_code == 200, f"Failed subject modules: {sub_id}"
        mods = sm.json()["modules"]
        assert len(mods) == s["module_count"]
        for m in mods:
            one = client.get(f"/api/notes-modules/{sub_id}/{m['module_id']}")
            assert one.status_code == 200, f"Failed module: {sub_id}/{m['module_id']}"
            payload = one.json()
            assert payload["module_id"] == m["module_id"]
            assert len(payload["textbook_topics"]) >= 1
            assert len(payload["all_modules"]) == s["module_count"]

    # Security / validation checks
    assert client.get("/api/notes-modules/discrete_mathematics/bad-id!").status_code == 400
    assert client.get("/api/notes-modules/discrete_mathematics/mod-99").status_code == 404
    assert client.get("/api/notes-modules/..%2F.env/mod-1").status_code in (400, 404)
    assert client.get("/module.html").status_code == 200
    assert client.get("/assets/js/module.js").status_code == 200
