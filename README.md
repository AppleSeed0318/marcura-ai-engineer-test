# AI Engineer Challenge: Charter Party Document Parser

## Overview

A Python application that parses a maritime charter party document (PDF) and extracts legal clauses from **Part II** in a structured JSON format using LLM capabilities.

## Document

**Source:** https://shippingforum.wordpress.com/wp-content/uploads/2012/09/voyage-charter-example.pdf

- **Part I**: Particulars/Details (skipped)
- **Part II**: Legal clauses with numbered provisions (**Pages 6–39**) — extracted

## Requirements (Implemented)

1. **Extract legal clauses from Part II** (Pages 6–39).
2. **For each clause:** `id`, `title`, `text`.
3. **Output:** structured JSON.
4. No strike-through text included.
5. Clauses in document order.

**Output JSON is written to `output/clauses.json`** (included in submission).

### Technical

- **LLM:** OpenAI GPT-4o (configurable via code; API key from environment).
- **Code quality:** Type hints, Pydantic models, logging, structured modules.
- **Runnable locally:** See below. **Do not include your API key** — use a `.env` file (see `.env.example`).

---

## Setup and Run

### 1. Clone and enter project

```bash
cd E:\Python-AI
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your OpenAI API key

**Do not commit your API key.** Use a `.env` file (ignored by git):

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Edit `.env` and set:

```
OPENAI_API_KEY=your_openai_api_key_here
```

Get a key from: https://platform.openai.com/api-keys

### 5. Run the parser

```bash
python run.py
```

- The script will **download the PDF** from the source URL if not already present under `data/`.
- It extracts text from Part II (pages 6–39), sends it to the LLM, and writes **`output/clauses.json`**.

**Options:**

```bash
python run.py --pdf path/to/local.pdf          # Use local PDF instead of downloading
python run.py --output path/to/clauses.json    # Custom output path
```

---

## Project structure

```
E:\Python-AI\
├── README.md
├── requirements.txt
├── .env.example          # Copy to .env and add OPENAI_API_KEY
├── .gitignore
├── run.py                # Entry point
├── src/
│   ├── __init__.py
│   ├── models.py         # Pydantic: Clause, ClauseList
│   ├── pdf_loader.py     # Download PDF, extract Part II text (pages 6–39)
│   ├── extractor.py      # LLM-based clause extraction (OpenAI)
│   └── main.py           # Orchestration and CLI
├── data/                 # PDF cache (created on first run)
└── output/
    ├── .gitkeep
    └── clauses.json      # Extracted clauses (after run)
```

---

## Output format

`output/clauses.json`:

```json
{
  "clauses": [
    {
      "id": "1",
      "title": "Clause title",
      "text": "Full clause text..."
    },
    ...
  ]
}
```

---

## Publishing to GitHub

1. Create a new repository and add it as `origin`.
2. Ensure `.env` is in `.gitignore` (it is).
3. Run the parser once so `output/clauses.json` exists, then commit it for the submission.
4. Push and invite reviewers.

Good luck!
