
from fastapi.testclient import TestClient
from app.main import app
from app.analyzer import extract_skills

client = TestClient(app)


def test_skill_extraction():

    result = extract_skills("Python FastAPI SQL")

    assert "python" in result
    assert "fastapi" in result
    assert "sql" in result


def test_invalid_resume():

    result = extract_skills("I have no technical skills")

    assert result == []


def test_empty_resume():

    result = extract_skills("")

    assert result == []


def test_alias_extraction():

    result = extract_skills("I know ML, JS and Fast API")

    assert "machine learning" in result
    assert "javascript" in result
    assert "fastapi" in result
