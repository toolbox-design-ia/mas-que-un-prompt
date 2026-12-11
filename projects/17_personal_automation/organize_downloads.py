"""Chapter 17 project: file PDFs into folders by rules kept as data.

The rules live in rules.json, not in the code: changing where a file goes
means editing the JSON. Dry run by default: nothing moves without --apply,
and an existing file is never overwritten.
"""
import argparse
import json
import logging
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("organize")

# rules.json and organize.log live next to this script, so it works the same
# whatever folder it is launched from (a terminal, a scheduled task)
SCRIPT_DIR = Path(__file__).resolve().parent


def load_rules(path):
    # Read once at start; the script works with whatever the file says
    rules = json.loads(Path(path).read_text(encoding="utf-8"))
    if "base_dir" not in rules or not isinstance(rules.get("rules"), list):
        raise ValueError(f"{path} needs 'base_dir' and a list of 'rules'")
    return rules


def target_for(pdf, rules):
    # First matching rule wins; None means no rule applies
    name = pdf.name.lower()
    for rule in rules["rules"]:
        if re.search(rule["match"], name):
            date = datetime.fromtimestamp(pdf.stat().st_mtime)
            folder = rule["folder"].replace("{year}", str(date.year))
            new_name = (rule.get("rename", pdf.name)
                        .replace("{date}", date.strftime("%Y-%m-%d"))
                        .replace("{original}", pdf.stem))
            return Path(rules["base_dir"]).expanduser() / folder / new_name
    return None


def plan_moves(source, rules):
    moves = []
    # The extension in any case: glob("*.pdf") would skip Factura.PDF on
    # macOS and Linux. Subfolders stay out, as before.
    pdfs = (path for path in Path(source).expanduser().iterdir()
            if path.suffix.lower() == ".pdf" and path.is_file())
    for pdf in sorted(pdfs):
        target = target_for(pdf, rules)
        if target is not None:
            moves.append((pdf, target))
    return moves


def apply_moves(moves):
    moved, skipped = [], []
    for src, dst in moves:
        if dst.exists():
            # Never overwrite: the user decides what to do with duplicates
            logger.warning("skipped %s: %s already exists", src, dst)
            skipped.append((src, dst))
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        logger.info("moved %s -> %s", src, dst)
        moved.append((src, dst))
    return moved, skipped


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="File PDFs according to rules.json (dry run by default).")
    parser.add_argument("--source", default="~/Downloads",
                        help="folder with the PDFs (default: ~/Downloads)")
    parser.add_argument("--rules", default=SCRIPT_DIR / "rules.json",
                        help="rules file (default: rules.json next to this script)")
    parser.add_argument("--log", default=SCRIPT_DIR / "organize.log",
                        help="log file (default: organize.log next to this script)")
    parser.add_argument("--apply", action="store_true",
                        help="move the files (without it, only show the plan)")
    args = parser.parse_args(argv)

    try:
        rules = load_rules(args.rules)
    except FileNotFoundError:
        print(f"Error: rules file not found: {args.rules}", file=sys.stderr)
        return 1
    except (json.JSONDecodeError, ValueError) as error:
        print(f"Error: invalid rules file: {error}", file=sys.stderr)
        return 1
    source = Path(args.source).expanduser()
    if not source.is_dir():
        print(f"Error: source folder not found: {source}", file=sys.stderr)
        return 1

    try:
        moves = plan_moves(source, rules)
    except PermissionError:
        # Without this, a scheduled task with no access to the folder (macOS
        # privacy settings) would look like an empty folder
        print(f"Error: cannot read source folder: {source}", file=sys.stderr)
        return 1
    if not moves:
        print("Nothing to organize with the current rules.")
        return 0

    if not args.apply:
        print(f"PLAN (dry run), files to move: {len(moves)}\n")
        for src, dst in moves:
            print(f"  {src.name}\n    -> {dst}")
        print("\nNothing has been moved. Check the plan and run again with --apply.")
        return 0

    # Permanent record of what moved, written only when something can move
    handler = logging.FileHandler(args.log, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    try:
        moved, skipped = apply_moves(moves)
    finally:
        logger.removeHandler(handler)
        handler.close()
    for src, dst in moved:
        print(f"  moved {src.name}\n    -> {dst}")
    for src, dst in skipped:
        print(f"  skipped {src.name}: {dst} already exists")
    print(f"\n{len(moved)} moved, {len(skipped)} skipped. Log: {args.log}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
