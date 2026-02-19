import argparse
import json
import logging
import sys
from pathlib import Path

try:
    import dotenv
    dotenv.load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

from .extractor import extract_clauses
from .pdf_loader import load_part_ii

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


def run(pdf_path: Path | None = None, output_path: Path | None = None) -> None:
    root = Path(__file__).resolve().parent.parent
    out = output_path or root / "output" / "clauses.json"
    out.parent.mkdir(parents=True, exist_ok=True)

    text = load_part_ii(pdf_path=pdf_path)
    if not text.strip():
        log.error("No text from Part II – check PDF/pages")
        sys.exit(1)
    log.info("Part II: %d chars", len(text))

    clauses = extract_clauses(text)
    log.info("Got %d clauses", len(clauses.clauses))

    out.write_text(
        json.dumps({"clauses": [c.model_dump() for c in clauses.clauses]}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    log.info("Wrote %s", out)


def main() -> None:
    p = argparse.ArgumentParser(description="Charter party PDF → Part II clauses (JSON)")
    p.add_argument("--pdf", type=Path, help="PDF path (default: download from URL)")
    p.add_argument("-o", "--output", type=Path, help="Output JSON (default: output/clauses.json)")
    args = p.parse_args()
    run(pdf_path=args.pdf, output_path=args.output)


if __name__ == "__main__":
    main()
