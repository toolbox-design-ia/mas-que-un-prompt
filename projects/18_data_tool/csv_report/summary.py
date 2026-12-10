"""Text summary of the totals, written by a model through its API (chapter 18).

This module reads the configuration (.env) when it is imported, and
report.py only imports it when the user asks for the summary.
"""
import logging
from pathlib import Path

import anthropic

from csv_report import config
from csv_report.report import format_report

# Hard limit on the answer, thinking included: models with thinking always on
# (claude-opus-5-5, the MODEL_ID of chapter 13) count their thinking tokens
# inside max_tokens, so 500 could cut the summary or leave it empty.
# 4096 is the value in Anthropic's Opus 5.5 migration guide (10-12-2026).
MAX_TOKENS = 4096
LOG_FILE = Path("logs") / "csv_report.log"

PROMPT = """Write a short summary in Spanish, three or four sentences, of these
monthly expenses by category for the production company that approves them.
Use only these figures, keep their number format (1.250,00) and do not
calculate new totals.

{report}"""

logger = logging.getLogger(__name__)


class SummaryError(Exception):
    """The model did not return a usable summary."""


def setup_logging():
    LOG_FILE.parent.mkdir(exist_ok=True)
    # LOG_LEVEL applies only to this program. The libraries (anthropic, httpx2,
    # httpcore2) write the whole request, prompt and totals included, at DEBUG,
    # so they stay at WARNING whatever LOG_LEVEL says.
    logging.basicConfig(filename=LOG_FILE, level=logging.WARNING,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("csv_report").setLevel(config.LOG_LEVEL)


def build_prompt(totals):
    return PROMPT.format(report="\n".join(format_report(totals)))


def request_summary(totals, client=None):
    setup_logging()
    if client is None:
        client = anthropic.Anthropic(api_key=config.API_KEY)
    logger.info("Requesting a summary from model %s", config.MODEL_ID)
    try:
        message = client.messages.create(
            model=config.MODEL_ID,
            max_tokens=MAX_TOKENS,
            messages=[{"role": "user", "content": build_prompt(totals)}],
        )
    except anthropic.APIError as error:
        logger.error("API error: %s", error)
        raise SummaryError(str(error)) from error

    logger.info("Tokens: %s in, %s out", message.usage.input_tokens,
                message.usage.output_tokens)
    if message.stop_reason == "max_tokens":
        logger.warning("The summary was cut at %s tokens", MAX_TOKENS)
    text = "".join(block.text for block in message.content
                   if block.type == "text").strip()
    if not text:
        raise SummaryError(f"empty answer (stop reason: {message.stop_reason})")
    return text
