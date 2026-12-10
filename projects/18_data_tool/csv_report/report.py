"""Totals by category for the accounting CSV export (chapters 10 and 11).

The export uses semicolons between columns and the Spanish number format
(1.250,00). This module only uses the standard library and never reads
.env: the totals work without any configuration.
"""
import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = ("categoria", "importe")

# Thousands with a point, decimals with a comma: 1.250,00 / -150,00 / 32,40
AMOUNT_PATTERN = re.compile(r"-?(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{1,2})?")


def parse_amount(text):
    # "1.250,00" -> Decimal("1250.00")
    # Anything else ("", "32.40", "32,4O") is rejected, never guessed
    if text is None or not AMOUNT_PATTERN.fullmatch(text.strip()):
        raise InvalidOperation(text)
    return Decimal(text.strip().replace(".", "").replace(",", "."))


def format_amount(value):
    # 1100 -> "1,100.00" -> "1.100,00": comma and point are swapped
    return f"{value:,.2f}".translate(str.maketrans(",.", ".,"))


def totals_by_category(path):
    totals = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing columns: {', '.join(missing)}")
        for row in reader:
            try:
                amount = parse_amount(row["importe"])
            except InvalidOperation:
                line, value = reader.line_num, row["importe"]
                raise ValueError(f"line {line}: invalid amount {value!r}")
            category = row["categoria"]
            totals[category] = totals.get(category, Decimal("0")) + amount
    return totals


def format_report(totals):
    # From the largest amount to the smallest, then the grand total
    ranking = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    grand_total = sum(totals.values(), Decimal("0"))
    name_width = max([10] + [len(name) for name in totals]) + 2
    amount_width = max([10] + [len(format_amount(v)) for v in totals.values()])
    lines = [f"{name:<{name_width}}{format_amount(total):>{amount_width}}"
             for name, total in ranking]
    lines.append(f"{'Total':<{name_width}}{format_amount(grand_total):>{amount_width}}")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m csv_report",
        description="Totals by category of an accounting CSV export.")
    parser.add_argument("csv_file", help="CSV with fecha;concepto;categoria;importe")
    parser.add_argument("--summary", action="store_true",
                        help="also ask the model for a text summary (needs .env)")
    args = parser.parse_args(argv)

    try:
        totals = totals_by_category(args.csv_file)
    except FileNotFoundError:
        print(f"Error: file not found: {args.csv_file}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"Error: the file is not UTF-8: {args.csv_file}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Error: cannot read {args.csv_file}: {error.strerror}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    for line in format_report(totals):
        print(line)

    if args.summary:
        # Imported only here, so the totals work without .env
        from csv_report.summary import SummaryError, request_summary
        try:
            text = request_summary(totals)
        except SummaryError as error:
            print(f"Error: summary request failed: {error}", file=sys.stderr)
            return 1
        print()
        print(text)
    return 0
