# notes — chapter 19 project

A personal notebook that runs on your computer and is used from the browser.
Two layers: `notes.py` keeps the notes in a JSON file, and `app.py` is the web
layer, a Flask JSON API that the page in `templates/` and `static/` calls with
`fetch()`. Errors inform: 400 when the request is wrong (including invalid
JSON), 404 when the note does not exist, and 500 only when the server fails.

| Method | Route | Body | Answer |
|---|---|---|---|
| GET | `/api/notes` | | `{"notes": [{id, text, created_at}, ...]}`, newest first |
| POST | `/api/notes` | `{"text": "..."}` | 201 `{"ok": true, "note": {...}}` |
| DELETE | `/api/notes/<id>` | | `{"ok": true}` |

## Run with Python

Python 3.13 or later.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
cp .env.example .env             # optional; PowerShell: Copy-Item .env.example .env
python app.py
```

Open http://127.0.0.1:8000. `Ctrl+C` stops the server. The notes are saved in
`notes.json` (the `NOTES_FILE` variable in `.env`).

## Run with Docker Compose

```bash
docker compose up --build -d
docker compose logs
docker compose down
```

The app is at http://127.0.0.1:8000 (`PORT` in `.env` changes the port on
your computer). The notes live in the `notes-data` volume and survive
`docker compose down`; `docker compose down -v` deletes them.

## Tests

The tests need pytest, which stays out of `requirements.lock` and of the
Docker image. In the virtual environment:

```bash
python -m pip install -r requirements-dev.lock
python -m pytest
```

The tests use Flask's test client and a temporary notes file: no server and
no network.
