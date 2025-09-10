from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_create_graph():
    response = client.post("/graph", json={"name": "Test Graph", "nodes": [], "edges": []})
    assert response.status_code == 201
    assert response.json() == {"message": "Graph created successfully", "graph_id": response.json()["graph_id"]}

def test_get_graph():
    response = client.get("/graph/1")
    assert response.status_code == 200
    assert "name" in response.json()

def test_update_graph():
    response = client.put("/graph/1", json={"name": "Updated Graph"})
    assert response.status_code == 200
    assert response.json() == {"message": "Graph updated successfully"}

def test_generate_testing_steps():
    response = client.post("/testing/generate", json={"graph_id": 1, "instructions": "Test the login flow"})
    assert response.status_code == 200
    assert "steps" in response.json()