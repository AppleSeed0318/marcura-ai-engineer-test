import json
import logging
import os
from typing import Any

from openai import OpenAI

from .models import Clause, ClauseList

log = logging.getLogger(__name__)

# Big docs get split so we stay under context limit
CHUNK_SIZE = 90_000

SYSTEM_PROMPT = """You are an expert at parsing maritime charter party documents.
Extract legal clauses from Part II. For each clause give:
- id: clause number (e.g. "1", "2")
- title: heading
- text: full clause text

Keep document order. Do not include strike-through text. Sub-paragraphs (a, b, c) stay in text.
Output only valid JSON: {"clauses": [{"id": "...", "title": "...", "text": "..."}, ...]}"""


def _client() -> OpenAI:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("OPENAI_API_KEY not set. Use .env (see .env.example)")
    return OpenAI(api_key=key)


def _chunk(text: str) -> list[str]:
    if len(text) <= CHUNK_SIZE:
        return [text]
    out = []
    pos = 0
    while pos < len(text):
        end = min(pos + CHUNK_SIZE, len(text))
        if end < len(text):
            # break at paragraph so we don't cut mid-sentence
            last_para = text.rfind("\n\n", pos, end + 1)
            if last_para > pos:
                end = last_para + 2
        out.append(text[pos:end])
        pos = end
    return out


def _call_llm(client: OpenAI, chunk: str) -> list[dict[str, Any]]:
    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Extract clauses from this Part II text. JSON with 'clauses' array.\n\n---\n{chunk}\n---"},
        ],
        response_format={"type": "json_object"},
        temperature=0.1,
    )
    data = json.loads(resp.choices[0].message.content or "{}")
    raw = data.get("clauses", [])
    return raw if isinstance(raw, list) else []


def extract_clauses(part_ii_text: str) -> ClauseList:
    client = _client()
    chunks = _chunk(part_ii_text)
    all_raw = []
    for i, chunk in enumerate(chunks):
        log.info("Chunk %s/%s", i + 1, len(chunks))
        all_raw.extend(_call_llm(client, chunk))

    # overlap between chunks can duplicate clause ids
    seen = set()
    unique = []
    for c in all_raw:
        k = c.get("id") or ""
        if k not in seen:
            seen.add(k)
            unique.append(c)

    return ClauseList(clauses=[Clause(**c) for c in unique])
