import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine

import main

#creates a connection to a diff database
test_engine = create_engine("sqlite:///test.db")
main.engine = test_engine

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def fresh_database():
    SQLModel.metadata.create_all(test_engine)
    yield
    SQLModel.metadata.drop_all(test_engine)


def test_home():
    response = client.get("/")
    assert response.status_code == 200

def test_add_session():
    response = client.post("/sessions", json={"subject": "Math", "hours": 5})
    assert response.status_code == 200

    data = response.json()["data"]
    assert data["subject"] == "Math"
    assert data["hours"] == 5
    assert data["id"] == 1

def test_get_missing_session():
    response = client.get("/sessions/999")
    assert response.status_code == 404

def test_bad_data():
    response = client.post("/sessions", json = {"subject": "Math", "hours" : 0})
    assert response.status_code == 422

def test_delete():
    response = client.post("/sessions", json = {"subject": "Math", "hours": 2})
    assert response.status_code == 200

    response = client.delete("/sessions/1")
    assert response.status_code == 200

    response = client.get("/sessions/1")
    assert response.status_code == 404

def test_edit():
    # 1. Create a session
    response = client.post("/sessions", json={"subject": "Math", "hours": 2})
    assert response.status_code == 200

    # 2. Edit it with new values
    response = client.put("/sessions/1", json={"subject": "History", "hours": 5})
    assert response.status_code == 200

    # 3. Check the new values
    data = response.json()["data"]
    assert data["subject"] == "History"
    assert data["hours"] == 5

def test_filter_by_subject():
    client.post("/sessions", json={"subject": "Math", "hours": 2})
    client.post("/sessions", json={"subject": "History", "hours": 3})

    response = client.get("/sessions?subject=math")
    assert response.status_code == 200

    data = response.json()
    assert data["total_sessions"] == 1
    assert data["logs"][0]["subject"] == "Math"

def test_stats():
    client.post("/sessions", json={"subject": "Math", "hours": 2})
    client.post("/sessions", json={"subject": "Math", "hours": 3})
    client.post("/sessions", json={"subject": "History", "hours": 2})

    #call the stats route
    response = client.get("/stats")
    assert response.status_code == 200

    #check the totals
    data = response.json()
    assert data["math"] == 5
    assert data["history"] == 2