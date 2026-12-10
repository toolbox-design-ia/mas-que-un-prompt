"""Chapter 19 project: a local notes app in two layers.

notes.py keeps the notes; this file is the web layer: the JSON API that
the page in templates/ and static/ calls with fetch(). Errors inform:
400 when the request is wrong, 404 when the note does not exist, and 500
only when the server fails, with the details in the log.
"""
import logging
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request

from notes import MAX_TEXT_LENGTH, NoteStore, NotFound


def validate_text(data):
    # Returns (text, None) or (None, error message for the user)
    if not isinstance(data, dict):
        return None, 'Send a JSON object like {"text": "..."}.'
    text = data.get("text")
    if not isinstance(text, str):
        return None, 'The field "text" is required and must be text.'
    text = text.strip()
    if not text:
        return None, "The note cannot be empty."
    if len(text) > MAX_TEXT_LENGTH:
        return None, f"The note cannot be longer than {MAX_TEXT_LENGTH} characters."
    return text, None


def create_app(notes_file=None):
    app = Flask(__name__)
    store = NoteStore(notes_file or os.environ.get("NOTES_FILE", "notes.json"))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/notes")
    def list_notes():
        try:
            return {"notes": store.list()}
        except (OSError, ValueError):
            app.logger.exception("Could not read %s", store.path)
            return {"error": "The notes could not be read."}, 500

    @app.post("/api/notes")
    def create_note():
        # silent=True: invalid JSON gives None (a 400 below), not an exception
        text, error = validate_text(request.get_json(silent=True))
        if error:
            return {"error": error}, 400
        try:
            note = store.add(text)
        except (OSError, ValueError):
            app.logger.exception("Could not save a note in %s", store.path)
            return {"error": "The note could not be saved. Try again."}, 500
        return {"ok": True, "note": note}, 201

    @app.delete("/api/notes/<note_id>")
    def delete_note(note_id):
        try:
            store.delete(note_id)
        except NotFound:
            return {"error": f"There is no note with id {note_id}."}, 404
        except (OSError, ValueError):
            app.logger.exception("Could not delete a note in %s", store.path)
            return {"error": "The note could not be deleted. Try again."}, 500
        return {"ok": True}

    return app


def main():
    from waitress import serve

    load_dotenv()
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"),
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    # 127.0.0.1: only this computer can reach the app (Docker sets 0.0.0.0)
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    serve(create_app(), host=host, port=port)


if __name__ == "__main__":
    main()
