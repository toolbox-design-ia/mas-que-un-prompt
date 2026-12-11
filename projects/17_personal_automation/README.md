# organize-downloads — chapter 17 project

Files the PDFs of a folder (by default `~/Downloads`; `.pdf` or `.PDF`, not its
subfolders) into an archive, following
the rules in `rules.json`: a pattern for the file name, a target folder and,
optionally, a new name. `{year}` and `{date}` come from the file's modification
date; `{original}` is the original name without extension.

It is a dry run by default: it prints the plan and moves nothing until you add
`--apply`. It never overwrites an existing file, and it writes every move to
`organize.log`, next to the script (`--log` changes it).

## Install

Python 3.13 or later. The script only uses the standard library; the
requirements install pytest for the tests.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
```

## Configure

Edit `rules.json`. The script looks for it next to itself, not in the current
folder, so it can be launched from anywhere; `--rules` gives another file.
`base_dir` is the archive folder, and each rule has `match` (a regular
expression, tested against the lowercase file name), `folder` and,
optionally, `rename`. The first rule that matches wins.

## Run

```bash
python organize_downloads.py --source ~/Downloads
python organize_downloads.py --source ~/Downloads --apply
```

## Tests

```bash
python -m pytest
```

The tests work on temporary folders and never touch your files.
