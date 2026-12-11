"""Tests for summary.py without network: the API client is a test double."""
import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import anthropic
import pytest
from anthropic.types import Message, TextBlock, Usage

from csv_report.report import main, totals_by_category

PROJECT_DIR = Path(__file__).resolve().parent.parent
EXPENSES = PROJECT_DIR / "tests" / "data" / "expenses.csv"
SUMMARY_TEXT = "En marzo, Equipo suma 1.100,00 y Transporte 32,40."


def make_message(text, stop_reason="end_turn"):
    return Message(id="msg_test", type="message", role="assistant", model="test-model",
                   content=[TextBlock(type="text", text=text)],
                   stop_reason=stop_reason, stop_sequence=None,
                   usage=Usage(input_tokens=120, output_tokens=30))


class FakeMessages:
    def __init__(self, answer):
        self.answer = answer
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


class FakeClient:
    """Stands in for anthropic.Anthropic: same messages.create() call."""

    def __init__(self, answer):
        self.messages = FakeMessages(answer)


@pytest.fixture
def summary(monkeypatch, tmp_path):
    # Test configuration, never the developer's .env; logs go to tmp_path
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("MODEL_ID", "test-model")
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.chdir(tmp_path)
    for name in ("csv_report.summary", "csv_report.config"):
        sys.modules.pop(name, None)
    module = importlib.import_module("csv_report.summary")
    yield module
    for name in ("csv_report.summary", "csv_report.config"):
        sys.modules.pop(name, None)


def test_request_summary_sends_the_totals_to_the_configured_model(summary):
    client = FakeClient(make_message(SUMMARY_TEXT))
    text = summary.request_summary(totals_by_category(EXPENSES), client=client)
    assert text == SUMMARY_TEXT
    call = client.messages.calls[0]
    assert call["model"] == "test-model"
    prompt = call["messages"][0]["content"]
    assert "Equipo        1.100,00" in prompt
    assert "Total         1.132,40" in prompt


def test_main_prints_totals_then_summary(summary, monkeypatch, capsys):
    created = {}

    def fake_anthropic(api_key):
        created["api_key"] = api_key
        return FakeClient(make_message(SUMMARY_TEXT))

    monkeypatch.setattr(summary.anthropic, "Anthropic", fake_anthropic)
    assert main([str(EXPENSES), "--summary"]) == 0
    assert created["api_key"] == "test-key"
    assert capsys.readouterr().out.splitlines() == [
        "Equipo        1.100,00", "Transporte       32,40", "Total         1.132,40",
        "", SUMMARY_TEXT]


def test_api_error_is_reported_in_one_line(summary, monkeypatch, capsys):
    # The request object is not used by the code under test
    error = anthropic.APIConnectionError(request=None)
    monkeypatch.setattr(summary.anthropic, "Anthropic",
                        lambda api_key: FakeClient(error))
    assert main([str(EXPENSES), "--summary"]) == 1
    assert capsys.readouterr().err.startswith("Error: summary request failed:")


def test_empty_answer_is_an_error(summary):
    with pytest.raises(summary.SummaryError):
        summary.request_summary(totals_by_category(EXPENSES),
                                client=FakeClient(make_message("  ")))


def test_summary_without_env_stops_with_key_error(tmp_path):
    # The traceback of chapter 8: it appears when the summary is requested
    shutil.copytree(PROJECT_DIR / "csv_report", tmp_path / "csv_report")
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "MODEL_ID", "LOG_LEVEL", "PYTHONPATH")}
    result = subprocess.run(
        [sys.executable, "-m", "csv_report", str(EXPENSES), "--summary"],
        cwd=tmp_path, env=env, capture_output=True, text=True)
    assert result.returncode == 1
    assert result.stdout.startswith("Equipo        1.100,00\n")
    assert result.stderr.rstrip().endswith("KeyError: 'ANTHROPIC_API_KEY'")


def run_and_read_log(tmp_path, script, log_level):
    # A clean process with the test configuration and a copy of the package,
    # so logging starts from zero and logs/csv_report.log goes to tmp_path
    shutil.copytree(PROJECT_DIR / "csv_report", tmp_path / "csv_report")
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env.update(ANTHROPIC_API_KEY="test-key", MODEL_ID="test-model", LOG_LEVEL=log_level)
    subprocess.run([sys.executable, "-c", script], cwd=tmp_path, env=env, check=True)
    return (tmp_path / "logs" / "csv_report.log").read_text(encoding="utf-8")


def test_debug_log_keeps_the_request_out(tmp_path):
    # With LOG_LEVEL=DEBUG the libraries would write the whole request (the
    # prompt with the totals); only this program's messages may reach the log
    script = (
        "import logging\n"
        "from csv_report import summary\n"
        "summary.setup_logging()\n"
        "for name in ('anthropic._base_client', 'httpx2', 'httpcore2.http11'):\n"
        "    logging.getLogger(name).debug('Request: Total 1.132,40')\n"
        "logging.getLogger('csv_report.summary').debug('own debug line')\n")
    log = run_and_read_log(tmp_path, script, "DEBUG")
    assert "own debug line" in log
    assert "1.132,40" not in log


def test_prompt_asks_for_a_short_spanish_summary_of_these_figures(summary):
    prompt = summary.build_prompt(totals_by_category(EXPENSES))
    text = " ".join(prompt.split())
    for request in ("in Spanish, three or four sentences", "Use only these figures",
                    "keep their number format (1.250,00)", "do not calculate new totals"):
        assert request in text
    assert prompt.endswith(
        "Equipo        1.100,00\nTransporte       32,40\nTotal         1.132,40")


def test_cut_summary_is_logged_with_the_max_tokens_constant(summary, caplog):
    client = FakeClient(make_message("Equipo suma", stop_reason="max_tokens"))
    summary.request_summary(totals_by_category(EXPENSES), client=client)
    assert client.messages.calls[0]["max_tokens"] == summary.MAX_TOKENS
    assert f"The summary was cut at {summary.MAX_TOKENS} tokens" in caplog.messages


def test_log_has_model_and_tokens_but_not_key_or_totals(tmp_path):
    # The real log file after one request answered by a test double
    script = (
        "from types import SimpleNamespace as NS\n"
        "from csv_report import summary\n"
        "from csv_report.report import totals_by_category\n"
        "answer = NS(usage=NS(input_tokens=120, output_tokens=30), stop_reason='end_turn',\n"
        "            content=[NS(type='text', text='Resumen')])\n"
        "client = NS(messages=NS(create=lambda **kwargs: answer))\n"
        f"summary.request_summary(totals_by_category({str(EXPENSES)!r}), client=client)\n")
    log = run_and_read_log(tmp_path, script, "INFO")
    assert [line.split(" ", 2)[2] for line in log.splitlines()] == [
        "INFO csv_report.summary: Requesting a summary from model test-model",
        "INFO csv_report.summary: Tokens: 120 in, 30 out"]
    for secret in ("test-key", "1.100,00", "32,40", "1.132,40"):
        assert secret not in log
