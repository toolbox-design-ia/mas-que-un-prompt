"""Tests for organize_downloads.py on temporary folders, never on real files."""
import json
import os
import re
from datetime import datetime
from pathlib import Path

import pytest

from organize_downloads import load_rules, main, plan_moves

PROJECT_DIR = Path(__file__).resolve().parent.parent
MARCH_15 = datetime(2026, 3, 15, 10, 0).timestamp()
LOG_TIME = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}"


@pytest.fixture
def setup(tmp_path):
    source = tmp_path / "Downloads"
    source.mkdir()
    archive = tmp_path / "Archive"
    rules = {
        "base_dir": str(archive),
        "rules": [
            {"match": "factura|invoice", "folder": "Facturas/{year}",
             "rename": "{date}_{original}.pdf"},
            {"match": "manual|guia", "folder": "Manuales"},
        ],
    }
    rules_file = tmp_path / "rules.json"
    rules_file.write_text(json.dumps(rules), encoding="utf-8")
    for name in ("Factura_luz.pdf", "manual_camara.pdf", "notas.pdf", "factura.txt"):
        path = source / name
        path.write_text("x", encoding="utf-8")
        os.utime(path, (MARCH_15, MARCH_15))
    return source, archive, rules_file, tmp_path / "organize.log"


def run(setup, *extra):
    source, _, rules_file, log = setup
    return main(["--source", str(source), "--rules", str(rules_file),
                 "--log", str(log), *extra])


def test_example_rules_file_is_valid():
    rules = load_rules(PROJECT_DIR / "rules.json")
    assert rules["rules"]


def test_plan_uses_first_matching_rule_and_file_date(setup):
    source, archive, rules_file, _ = setup
    moves = plan_moves(source, load_rules(rules_file))
    assert [(src.name, dst) for src, dst in moves] == [
        ("Factura_luz.pdf", archive / "Facturas" / "2026" / "2026-03-15_Factura_luz.pdf"),
        ("manual_camara.pdf", archive / "Manuales" / "manual_camara.pdf"),
    ]


def test_dry_run_moves_nothing(setup, capsys):
    source, archive, _, log = setup
    assert run(setup) == 0
    assert "Nothing has been moved" in capsys.readouterr().out
    assert (source / "Factura_luz.pdf").exists()
    assert not archive.exists()
    assert not log.exists()


def test_apply_moves_and_logs(setup):
    source, archive, _, log = setup
    assert run(setup, "--apply") == 0
    assert (archive / "Facturas/2026/2026-03-15_Factura_luz.pdf").exists()
    assert (archive / "Manuales/manual_camara.pdf").exists()
    # Files without a rule, or not PDF, stay where they were
    assert (source / "notas.pdf").exists()
    assert (source / "factura.txt").exists()
    # One log line per move, with date and time, source and target
    lines = log.read_text(encoding="utf-8").splitlines()
    invoice = archive / "Facturas" / "2026" / "2026-03-15_Factura_luz.pdf"
    manual = archive / "Manuales" / "manual_camara.pdf"
    expected = [f"moved {source / 'Factura_luz.pdf'} -> {invoice}",
                f"moved {source / 'manual_camara.pdf'} -> {manual}"]
    assert len(lines) == len(expected)
    for line, message in zip(lines, expected):
        assert re.fullmatch(LOG_TIME + " INFO " + re.escape(message), line)


def test_existing_target_is_never_overwritten(setup, capsys):
    source, archive, _, _ = setup
    existing = archive / "Manuales" / "manual_camara.pdf"
    existing.parent.mkdir(parents=True)
    existing.write_text("keep me", encoding="utf-8")
    assert run(setup, "--apply") == 0
    assert existing.read_text(encoding="utf-8") == "keep me"
    assert (source / "manual_camara.pdf").exists()
    assert "1 moved, 1 skipped" in capsys.readouterr().out


def test_missing_rules_file(setup, capsys):
    source, _, _, log = setup
    assert main(["--source", str(source), "--rules", "nope.json", "--log", str(log)]) == 1
    assert capsys.readouterr().err == "Error: rules file not found: nope.json\n"


def test_broken_rules_file(setup, capsys):
    _, _, rules_file, _ = setup
    rules_file.write_text("{ not json", encoding="utf-8")
    assert run(setup) == 1
    assert capsys.readouterr().err.startswith("Error: invalid rules file:")


def test_missing_source_folder(setup, capsys, tmp_path):
    _, _, rules_file, log = setup
    missing = tmp_path / "nowhere"
    assert main(["--source", str(missing), "--rules", str(rules_file),
                 "--log", str(log)]) == 1
    assert "source folder not found" in capsys.readouterr().err


def test_default_rules_are_found_from_any_folder(setup, monkeypatch, capsys):
    # Launched from another folder, it still reads the rules.json next to it
    source, _, _, _ = setup
    monkeypatch.chdir(source)
    assert main(["--source", str(source)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("PLAN (dry run)")
    assert "Factura_luz.pdf" in out


def test_uppercase_extension_is_a_pdf(setup):
    source, archive, _, _ = setup
    path = source / "Factura_agua.PDF"
    path.write_text("x", encoding="utf-8")
    os.utime(path, (MARCH_15, MARCH_15))
    assert run(setup, "--apply") == 0
    assert (archive / "Facturas/2026/2026-03-15_Factura_agua.pdf").exists()
    assert not path.exists()


def test_unreadable_source_folder(setup, monkeypatch, capsys):
    # Like a scheduled task without access to Downloads: an error, not
    # "Nothing to organize". Simulated, because chmod does not stop root
    # and does not hide a folder's contents on Windows.
    def no_access(self):
        raise PermissionError(13, "Permission denied", str(self))

    monkeypatch.setattr(Path, "iterdir", no_access)
    assert run(setup, "--apply") == 1
    assert capsys.readouterr().err.startswith("Error: cannot read source folder:")
