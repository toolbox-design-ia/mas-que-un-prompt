# csv-report — chapter 18 project

Reads the accounting CSV export (`fecha;concepto;categoria;importe`, Spanish
number format such as `1.250,00`, refunds as negative amounts), adds up the
amounts by category with `Decimal` and prints the totals in the same format.
With `--summary`, it also asks a model, through the Anthropic API, for a short
text summary of the totals.

## Install

Python 3.13 or later. From this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
```

## Configure

Only the summary needs configuration. Copy `.env.example` as `.env` and write
your API key in `ANTHROPIC_API_KEY` and the model identifier in `MODEL_ID`
(chapter 18 explains how to create the key and choose the model).
`LOG_LEVEL` is optional; the log goes to `logs/csv_report.log`. It sets the
level of this program's messages only: the libraries log just warnings and
errors, so not even `DEBUG` writes the request (the prompt with the totals).

## Run

```bash
python -m csv_report tests/data/expenses.csv
```

```text
Equipo        1.100,00
Transporte       32,40
Total         1.132,40
```

`python -m csv_report tests/data/expenses.csv --summary` prints the same totals
and then the model's summary.

## Tests

```bash
python -m pytest
```

The tests never call the model: a test double replaces the API client, so
they need no key and cost nothing.
