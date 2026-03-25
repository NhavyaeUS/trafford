from __future__ import annotations

from app.tools.gemini_client import call_llm_json

# ── LLM Call 1: Generate 3 strategies (COMPACT) ──

GENERATE_STRATEGIES_PROMPT = """Goal: "{goal}"

Generate 3 planning strategies as a JSON array. Keep ALL text values SHORT (under 15 words each).

Each object: id, name, description, priority_areas (3 short strings), strength, blind_spot.
Use these exact ids: "market_first", "risk_first", "execution_first".
"""

# ── LLM Call 2: Evaluate and pick best (COMPACT) ──

EVALUATE_STRATEGIES_PROMPT = """Goal: "{goal}"

Strategies:
{strategies_text}

Pick the best strategy. Return JSON with:
- selected_strategy_id (string)
- confidence (integer 0-100)
- selection_reason (one short sentence)
- evaluations: array of 3 objects with strategy_id, overall_score (integer 0-100), rationale (under 10 words)
"""


def generate_strategies(goal: str) -> list:
    """LLM Call 1: Generate 3 diverse planning strategies."""
    prompt = GENERATE_STRATEGIES_PROMPT.format(goal=goal)
    raw = call_llm_json(prompt, max_tokens=2500)
    return raw


def evaluate_strategies(goal: str, strategies: list) -> dict:
    """LLM Call 2: Evaluate strategies and select the best one."""
    # Build a very compact text summary
    parts = []
    for s in strategies:
        areas = ", ".join(s.get("priority_areas", []))
        parts.append(f"- {s['id']}: {s['name']}. {s.get('description','')} Areas: {areas}")
    strategies_text = "\n".join(parts)

    prompt = EVALUATE_STRATEGIES_PROMPT.format(
        goal=goal,
        strategies_text=strategies_text
    )
    # 2.5 flash needs lots of tokens for its invisible "thinking" block 
    raw = call_llm_json(prompt, max_tokens=2000)
    return raw
