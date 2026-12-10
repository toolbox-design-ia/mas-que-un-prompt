"""Tests for report.py: the acceptance criteria of the brief (chapter 10)."""
import os
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from csv_report.report import format_report, main, parse_amount, totals_by_category

PROJECT_DIR = Path(__file__).resolve().parent.parent
EXPENSES = PROJECT_DIR / "tests" / "data" / "expenses.csv"
HEADER = "fecha;concepto;categoria;importe\n"


def write_csv(tmp_path, rows):
    path = tmp_path / "expenses.csv"
    path.write_text(HEADER + "".join(row + "\n" for row in rows), encoding="utf-8")
    return path


@pytest.mark.parametrize("text, expected", [
    ("1.250,00", Decimal("1250.00")),
    ("32,40", Decimal("32.40")),
    ("-150,00", Decimal("-150.00")),
    ("1.234.567,89", Decimal("1234567.89")),
    ("1250", Decimal("1250")),
])
def test_parse_amount_reads_spanish_format(text, expected):
    assert parse_amount(text) == expected


def test_totals_of_the_example():
    assert totals_by_category(EXPENSES) == {
        "Equipo": Decimal("1100.00"),
        "Transporte": Decimal("32.40"),
    }


def test_criterion_1_output_matches_the_brief(capsys):
    assert main([str(EXPENSES)]) == 0
    assert capsys.readouterr().out == (
        "Equipo        1.100,00\n"
        "Transporte       32,40\n"
        "Total         1.132,40\n"
    )


def test_criterion_2_negative_amount_subtracts(tmp_path):
    path = write_csv(tmp_path, ["01/03/2026;Compra;Equipo;100,00",
                                "02/03/2026;Devolución;Equipo;-30,50"])
    assert totals_by_category(path) == {"Equipo": Decimal("69.50")}


@pytest.mark.parametrize("value", ["", "32,4O", "32.40", "abc"])
def test_criterion_3_unreadable_amount_stops_without_totals(tmp_path, capsys, value):
    path = write_csv(tmp_path, ["03/03/2026;Alquiler;Equipo;1.250,00",
                                f"05/03/2026;Taxi;Transporte;{value}"])
    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Error: line 3: invalid amount {value!r}\n"


def test_criterion_4_missing_file_in_one_line(capsys):
    assert main(["gastos_abril.csv"]) == 1
    assert capsys.readouterr().err == "Error: file not found: gastos_abril.csv\n"


def test_missing_column_is_reported(tmp_path, capsys):
    path = tmp_path / "bad.csv"
    path.write_text("fecha;concepto;importe\n03/03/2026;Taxi;32,40\n", encoding="utf-8")
    assert main([str(path)]) == 1
    assert capsys.readouterr().err == "Error: missing columns: categoria\n"


def test_long_category_names_stay_aligned():
    lines = format_report({"Postproducción de sonido": Decimal("12500"),
                           "Taxi": Decimal("3")})
    assert len({len(line) for line in lines}) == 1


def test_criterion_5_totals_work_without_env(tmp_path):
    # A clean process with no configuration at all, run from a folder without .env
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "MODEL_ID", "LOG_LEVEL")}
    env["PYTHONPATH"] = str(PROJECT_DIR)
    code = ("import sys; from csv_report.report import main; "
            f"main([{str(EXPENSES)!r}]); "
            "print('csv_report.config' in sys.modules)")
    result = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "Equipo        1.100,00", "Transporte       32,40", "Total         1.132,40",
        "False"]
