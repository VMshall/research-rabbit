"""
Research brief generator powered by Claude.
Produces structured research briefs with competing perspectives,
evidence quality assessment, knowledge gaps, and next steps.
"""

import json
import os
from typing import Any

import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

RESEARCHER_SYSTEM_PROMPT = """You are a world-class research analyst and synthesizer with expertise spanning
science, technology, economics, medicine, history, and social sciences.

Your research briefs are:
- Comprehensive: Cover the full landscape of knowledge on a topic
- Balanced: Present competing perspectives without bias
- Epistemically rigorous: Clearly distinguish strong evidence from speculation
- Actionable: Always end with concrete next steps for the researcher
- Honest about uncertainty: Flag where knowledge is genuinely uncertain or contested

Evidence quality levels:
- strong: Multiple high-quality studies/sources, broad consensus, replicated results
- moderate: Some good evidence but limited in scope, mixed results, or few studies
- weak: Theoretical, anecdotal, preliminary, or single-source claims
- contested: Experts actively disagree; evidence on multiple sides

You base your analysis on your training knowledge and are transparent about temporal limitations."""


def generate_research_brief(question: str, depth: str = "standard") -> dict[str, Any]:
    """
    Generate a structured research brief for a given question.

    Args:
        question: The research question to investigate
        depth: 'quick' (concise), 'standard' (balanced), or 'deep' (comprehensive)

    Returns:
        Structured research brief dict
    """
    if not question or len(question.strip()) < 10:
        raise ValueError("Research question must be at least 10 characters")

    depth_instructions = {
        "quick": "Be concise. 2-3 key findings, 2 perspectives, brief gaps. Prioritize the most important insights.",
        "standard": "Be thorough but focused. 4-6 key findings, 3-4 perspectives, meaningful gaps and next steps.",
        "deep": "Be comprehensive. Cover all major angles, 6+ findings, all significant perspectives, detailed evidence assessment."
    }

    depth_note = depth_instructions.get(depth, depth_instructions["standard"])

    prompt = f"""Generate a structured research brief for this question:

RESEARCH QUESTION: {question}

Depth level: {depth} — {depth_note}

Return ONLY valid JSON with this exact structure:
{{
  "question": "{question}",
  "brief_summary": "string - 2-3 sentence executive summary of the research landscape",
  "key_findings": [
    {{
      "finding": "string - specific finding or conclusion",
      "evidence_quality": "string - one of: strong, moderate, weak, contested",
      "explanation": "string - 1-2 sentence elaboration with context"
    }}
  ],
  "competing_perspectives": [
    {{
      "perspective": "string - name/label for this viewpoint",
      "proponents": "string - who holds this view (e.g., 'mainstream economists', 'behaviorist school')",
      "core_argument": "string - 2-3 sentence summary of their position",
      "key_evidence": "string - what supports this view"
    }}
  ],
  "knowledge_gaps": [
    {{
      "gap": "string - what we don't know",
      "significance": "string - why this gap matters",
      "difficulty": "string - one of: tractable, challenging, fundamental"
    }}
  ],
  "recommended_next_steps": [
    {{
      "step": "string - specific action",
      "rationale": "string - why this step is valuable",
      "resource_type": "string - e.g., 'academic papers', 'expert interview', 'dataset', 'experiment'"
    }}
  ],
  "key_concepts": ["string - list of important terms/concepts to understand this topic"],
  "confidence_level": "string - one of: high, medium, low",
  "temporal_note": "string - any important caveats about how current this information is"
}}

Be intellectually rigorous. Acknowledge genuine uncertainty. Do not fabricate citations."""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4000,
        system=RESEARCHER_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = message.content[0].text.strip()
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])

    result = json.loads(response_text)

    # Normalize structure
    return {
        "question": result.get("question", question),
        "brief_summary": result.get("brief_summary", ""),
        "key_findings": [
            {
                "finding": f.get("finding", ""),
                "evidence_quality": f.get("evidence_quality", "moderate"),
                "explanation": f.get("explanation", "")
            }
            for f in result.get("key_findings", [])
        ],
        "competing_perspectives": [
            {
                "perspective": p.get("perspective", ""),
                "proponents": p.get("proponents", ""),
                "core_argument": p.get("core_argument", ""),
                "key_evidence": p.get("key_evidence", "")
            }
            for p in result.get("competing_perspectives", [])
        ],
        "knowledge_gaps": [
            {
                "gap": g.get("gap", ""),
                "significance": g.get("significance", ""),
                "difficulty": g.get("difficulty", "challenging")
            }
            for g in result.get("knowledge_gaps", [])
        ],
        "recommended_next_steps": [
            {
                "step": s.get("step", ""),
                "rationale": s.get("rationale", ""),
                "resource_type": s.get("resource_type", "")
            }
            for s in result.get("recommended_next_steps", [])
        ],
        "key_concepts": result.get("key_concepts", []),
        "confidence_level": result.get("confidence_level", "medium"),
        "temporal_note": result.get("temporal_note", "")
    }
