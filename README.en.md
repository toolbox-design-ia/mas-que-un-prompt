[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# More Than a Prompt — Book material

Companion repository for **"Más que un prompt"** (Henry Ramírez Reyes, Toolbox Design).

Downloading it with `git clone` is real practice from chapter 7:

```bash
git clone https://github.com/toolbox-design-ia/mas-que-un-prompt.git
```

## What is in it

```text
chapters/
  07_git/      example .gitignore from chapter 7
  10_brief/    brief template and example brief from chapter 10
projects/
  17_personal_automation/   personal automation: files PDFs by rules (chapter 17)
  18_data_tool/             csv-report: expense totals and a summary from a model's API (chapter 18)
  19_local_app/             notes app in the browser, with Docker Compose (chapter 19)
.github/workflows/tests.yml  runs the tests of the three projects on every push
```

Each project has its own `README.md`, a `requirements.txt` with version ranges, a `requirements.lock` with the exact versions and its tests in `tests/`. To test one, from its folder and with Python 3.13 or later:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
python -m pytest
```

In `19_local_app`, pytest is not in `requirements.lock`, so that it stays out of the Docker image: install `requirements-dev.lock` there.

The tests do not use the network: a test double replaces the model call in `csv-report`, so no API key is needed.

Short fragments of the book, such as terminal commands, are only printed in the text. This repository holds the files the book refers to and the complete projects.

## One repository, three editions

The Spanish, English and French editions of the book share this repository. The code is single-source, with English identifiers and comments, and each edition prints the fragments with the comments translated.

## License

MIT for the code. The book text: all rights reserved.
