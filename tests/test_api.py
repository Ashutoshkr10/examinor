def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "WBCS MCQ Examiner API is running"}

def test_db_connection_endpoint(client):
    # This assumes the override in conftest.py works and allows DB access
    response = client.get("/db-test")
    assert response.status_code == 200
    assert response.json()["status"] == "connected"
