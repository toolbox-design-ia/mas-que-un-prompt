"""Tests for the notes API with Flask's test client: no server, no network."""
import json

import pytest

from app import create_app
from notes import MAX_TEXT_LENGTH


@pytest.fixture
def notes_file(tmp_path):
    return tmp_path / "notes.json"


@pytest.fixture
def client(notes_file):
    app = create_app(notes_file)
    app.config["TESTING"] = True
    return app.test_client()


def test_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"/static/app.js" in response.data


def test_starts_with_no_notes_and_no_file(client, notes_file):
    assert client.get("/api/notes").get_json() == {"notes": []}
    assert not notes_file.exists()


def test_create_list_and_persist(client, notes_file):
    response = client.post("/api/notes", json={"text": "  Revisar el plano 010  "})
    assert response.status_code == 201
    note = response.get_json()["note"]
    assert note["text"] == "Revisar el plano 010"
    assert set(note) == {"id", "text", "created_at"}
    client.post("/api/notes", json={"text": "Segunda"})
    texts = [n["text"] for n in client.get("/api/notes").get_json()["notes"]]
    assert texts == ["Segunda", "Revisar el plano 010"]  # newest first
    # The file is readable JSON and keeps accents as they are
    saved = json.loads(notes_file.read_text(encoding="utf-8"))
    assert len(saved) == 2
    assert "Revisar el plano 010" in notes_file.read_text(encoding="utf-8")


def test_notes_survive_a_new_app(client, notes_file):
    client.post("/api/notes", json={"text": "Persistente"})
    restarted = create_app(notes_file).test_client()
    assert restarted.get("/api/notes").get_json()["notes"][0]["text"] == "Persistente"


@pytest.mark.parametrize("body", [
    '{"text": ',          # malformed JSON: was a 500 in the old version
    "not json at all",
    '["a list"]',         # valid JSON, but not an object
    '"just a string"',
    "null",
])
def test_invalid_json_is_a_400(client, body):
    response = client.post("/api/notes", data=body, content_type="application/json")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_body_without_json_content_type_is_a_400(client):
    response = client.post("/api/notes", data='{"text": "hola"}', content_type="text/plain")
    assert response.status_code == 400


@pytest.mark.parametrize("payload, message", [
    ({}, '"text" is required'),
    ({"text": 5}, '"text" is required'),
    ({"text": "   "}, "cannot be empty"),
    ({"text": "x" * (MAX_TEXT_LENGTH + 1)}, "longer than"),
])
def test_invalid_text_is_a_400_with_a_message(client, payload, message):
    response = client.post("/api/notes", json=payload)
    assert response.status_code == 400
    assert message in response.get_json()["error"]


def test_delete(client):
    note_id = client.post("/api/notes", json={"text": "Borrar"}).get_json()["note"]["id"]
    assert client.delete(f"/api/notes/{note_id}").get_json() == {"ok": True}
    assert client.get("/api/notes").get_json() == {"notes": []}


def test_delete_unknown_id_is_a_404(client):
    response = client.delete("/api/notes/nothere")
    assert response.status_code == 404
    assert "nothere" in response.get_json()["error"]


def test_broken_notes_file_is_a_500_without_details(client, notes_file):
    notes_file.write_text("{ broken", encoding="utf-8")
    response = client.get("/api/notes")
    assert response.status_code == 500
    assert response.get_json() == {"error": "The notes could not be read."}
    response = client.post("/api/notes", json={"text": "Nueva"})
    assert response.status_code == 500
