
import backend.main as main
from fastapi.testclient import TestClient

client = TestClient(main.app)


# Mock AI-generated content
def mock_generate_content(topic, audience, tone):
    return {
        "topic": topic,
        "research": "Research findings for the topic.",
        "strategy": "Content strategy for the topic.",
        "article": "This is the generated article.",
        "editing": "Editorial review completed.",
        "seo": "SEO title and keywords.",
        "final_output": "Final generated content."
    }


# Test 1: Homepage
def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


# Test 2: Health check
def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test 3: Successful content generation
def test_generate_content_success(monkeypatch, tmp_path):
    monkeypatch.setattr(
        main,
        "generate_content",
        mock_generate_content
    )

    monkeypatch.setattr(main, "OUTPUT_DIR", tmp_path)

    response = client.post(
        "/api/generate",
        json={
            "topic": "Artificial Intelligence",
            "audience": "Students",
            "tone": "Professional"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["topic"] == "Artificial Intelligence"

    required_fields = [
        "research",
        "strategy",
        "article",
        "editing",
        "seo",
        "final_output"
    ]

    for field in required_fields:
        assert field in data
        assert data[field].strip() != ""

    assert "report_filename" in data
    assert "report_markdown" in data

    # Verify Markdown report was saved
    report_path = tmp_path / data["report_filename"]

    assert report_path.exists()

    report_content = report_path.read_text(encoding="utf-8")

    assert "Artificial Intelligence" in report_content
    assert "Research Findings" in report_content
    assert "Content Strategy" in report_content
    assert "SEO Optimization" in report_content


# Test 4: Invalid topic
def test_invalid_topic():
    response = client.post(
        "/api/generate",
        json={
            "topic": "AI"
        }
    )

    assert response.status_code == 422


# Test 5: Missing agent output
def test_missing_agent_output(monkeypatch):
    def incomplete_generation(topic, audience, tone):
        result = mock_generate_content(topic, audience, tone)
        result["research"] = ""
        return result

    monkeypatch.setattr(
        main,
        "generate_content",
        incomplete_generation
    )

    response = client.post(
        "/api/generate",
        json={
            "topic": "Artificial Intelligence"
        }
    )

    assert response.status_code == 502

    data = response.json()

    assert "missing_agents" in data["detail"]
    assert "research" in data["detail"]["missing_agents"]


# Test 6: AI generation failure
def test_generation_failure(monkeypatch):
    def failed_generation(topic, audience, tone):
        raise RuntimeError("Mock AI provider failure")

    monkeypatch.setattr(
        main,
        "generate_content",
        failed_generation
    )

    response = client.post(
        "/api/generate",
        json={
            "topic": "Artificial Intelligence"
        }
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Content generation failed. Please try again."
    )
