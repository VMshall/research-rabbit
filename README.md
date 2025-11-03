# Research Rabbit

AI research assistant — deep research briefs with competing perspectives, evidence quality, and knowledge gaps.

## Problem

Deep research requires hours of reading, synthesizing, and cross-referencing multiple sources. Researchers and analysts need fast, structured briefs that surface competing perspectives and evidence quality.

## Solution

Enter any research question and get a structured research brief with:
- **Key Findings** — core conclusions from available knowledge
- **Competing Perspectives** — different schools of thought and viewpoints
- **Evidence Quality Assessment** — strength of evidence for each claim
- **Knowledge Gaps** — what remains unknown or underexplored
- **Recommended Next Steps** — actionable research directions

## Stack

- **Backend**: FastAPI + Anthropic Claude claude-opus-4-6
- **Frontend**: Single-file HTML/JS with Tailwind CSS

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
uvicorn src.api:app --reload
```

Then open http://localhost:8000

## API

`POST /api/research` — Generate a research brief

```json
{
  "question": "What are the long-term effects of sleep deprivation on cognitive function?",
  "depth": "standard"
}
```

Returns a fully structured research brief as a formatted document.
