"""
Unit tests for FastAPI routes.
"""
def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Coding Exam Evaluation System is running."}

def test_submit_endpoint(client):
    payload = {
        "student_id": "std123",
        "exam_id": "ex456",
        "code_snippet": "print('hello')"
    }
    response = client.post("/api/v1/evaluation/submit", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "submission_id" in data
    assert data["status"] == "processing"

def test_get_results_not_found(client):
    response = client.get("/api/v1/evaluation/results?submission_id=invalid_id")
    assert response.status_code == 404
