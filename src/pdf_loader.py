import logging
from pathlib import Path
from typing import Optional

import fitz
import requests

log = logging.getLogger(__name__)

PDF_URL = "https://shippingforum.wordpress.com/wp-content/uploads/2012/09/voyage-charter-example.pdf"
# Part II is pages 6-39 (1-based); fitz uses 0-based so 5-38
PART_II_START = 5
PART_II_END = 39


def download_pdf(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    dest.write_bytes(r.content)
    log.info("Downloaded %s", dest.name)
    return dest


def extract_part_ii_text(pdf_path: Path) -> str:
    doc = fitz.open(pdf_path)
    try:
        parts = []
        for i in range(PART_II_START, min(PART_II_END, len(doc))):
            t = doc[i].get_text()
            if t.strip():
                parts.append(t)
        return "\n\n".join(parts)
    finally:
        doc.close()


def load_part_ii(pdf_path: Optional[Path] = None, cache_dir: Optional[Path] = None) -> str:
    root = Path(__file__).resolve().parent.parent
    cache_dir = cache_dir or root / "data"
    pdf_path = pdf_path or cache_dir / "voyage-charter-example.pdf"

    if not pdf_path.exists():
        download_pdf(PDF_URL, pdf_path)
    return extract_part_ii_text(pdf_path)
