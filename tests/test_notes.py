import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.database import get_session

@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_create_and_get_note(client):
    r = client.post("/notes", json={"title": "Hello", "content": "World", "tag": "test"})
    assert r.status_code == 201
    note_id = r.json()["id"]
    assert client.get(f"/notes/{note_id}").json()["title"] == "Hello"

def test_empty_title_rejected(client):
    assert client.post("/notes", json={"title": ""}).status_code == 422

def test_get_missing_note_404(client):
    assert client.get("/notes/999").status_code == 404

def test_filter_by_tag(client):
    client.post("/notes", json={"title": "A", "tag": "work"})
    client.post("/notes", json={"title": "B", "tag": "home"})
    r = client.get("/notes", params={"tag": "work"})
    assert [n["title"] for n in r.json()] == ["A"]

def test_update_and_delete(client):
    note_id = client.post("/notes", json={"title": "Old"}).json()["id"]
    assert client.patch(f"/notes/{note_id}", json={"title": "New"}).json()["title"] == "New"
    assert client.delete(f"/notes/{note_id}").status_code == 204
    assert client.get(f"/notes/{note_id}").status_code == 404