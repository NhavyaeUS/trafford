import asyncio
from app.tools.gemini_client import call_llm_json

OPTIMIST_PROMPT = """You are an Optimist analyst. Read these findings and argue the strongest possible case FOR proceeding with this goal. Be specific, cite findings, quantify upside where possible. Keep it under 200 words.

All findings:
{all_findings}

Respond with a JSON object containing a single key "argument" with your text.
"""

SKEPTIC_PROMPT = """You are a Skeptic analyst. Read these findings and argue the strongest possible case AGAINST proceeding. Identify weak assumptions, data gaps, and downside risks. Be specific. Keep it under 200 words.

All findings:
{all_findings}

Respond with a JSON object containing a single key "argument" with your text.
"""

RISK_ANALYST_PROMPT = """You are a Risk Analyst. Read these findings and identify the top 2-3 specific risks that could derail success even if the optimist case is correct. Focus on what could go wrong that isn't obvious. Keep it under 200 words.

All findings:
{all_findings}

Respond with a JSON object containing a single key "argument" with your text.
"""

JUDGE_PROMPT = """You are a neutral Judge. You have received arguments from an Optimist, a Skeptic, and a Risk Analyst about the same goal. Arbitrate their positions and deliver a final verdict based on the initial goal.

Initial Goal: "{goal}"

OPTIMIST ARGUMENT:
{optimist_output}

SKEPTIC ARGUMENT:
{skeptic_output}

RISK ANALYST FLAGS:
{risk_analyst_output}

Based on these three positions, deliver:
1. verdict: one of GO, NO_GO, CAUTION (MUST be one of these exact strings)
2. accepted_arguments: which points from which agents you found most compelling (2-3 sentences)
3. rejected_arguments: which points you dismissed and why (1-2 sentences)
4. final_reasoning: your one-paragraph synthesis

Respond ONLY in this exact JSON format:
{{
  "verdict": "GO",
  "accepted_arguments": "...",
  "rejected_arguments": "...",
  "final_reasoning": "..."
}}
"""

async def run_debate_verdict(goal: str, all_findings: str, send_sse_event=None):
    """
    Spawns 3 debate agents concurrently, runs them, then runs a Judge sequentially.
    Args:
        goal: The goal string.
        all_findings: Full compiled findings text.
        send_sse_event: An async callback function capable of sending arbitrary SSE messages.
    Returns:
        dict: The Debate data and verdict.
    """
    
    if send_sse_event:
        await send_sse_event("debate_start", {})
        
    async def call_agent_async(role_prompt, role_name):
        # We run the synchronous call_llm_json in a thread pool to allow concurrency
        res = await asyncio.to_thread(
            call_llm_json, 
            role_prompt.format(all_findings=all_findings), 
            4000 # Increased massively to prevent "thinking" block token starvation
        )
        if send_sse_event:
            await send_sse_event("debate_agent_complete", {"agent": role_name, "status": "complete"})
        text = res.get("argument", "") if isinstance(res, dict) else str(res)
        return role_name, text

    # Step 1: Run 3 analysts in parallel
    results_list = await asyncio.gather(
        call_agent_async(OPTIMIST_PROMPT, "optimist"),
        call_agent_async(SKEPTIC_PROMPT, "skeptic"),
        call_agent_async(RISK_ANALYST_PROMPT, "risk_analyst"),
        return_exceptions=True
    )
    
    debate_results = {}
    for res in results_list:
        if isinstance(res, BaseException):
            print(f"Agent failed: {res}")
            continue
        # Use simple indexing to avoid Pyre iteration hint issues
        role_name = res[0]
        text = res[1]
        debate_results[role_name] = text

    optimist_output = debate_results.get("optimist", "No answer.")
    skeptic_output = debate_results.get("skeptic", "No answer.")
    risk_analyst_output = debate_results.get("risk_analyst", "No answer.")

    # Step 2: The Judge
    judge_prompt = JUDGE_PROMPT.format(
        goal=goal,
        optimist_output=optimist_output,
        skeptic_output=skeptic_output,
        risk_analyst_output=risk_analyst_output
    )
    
    judge_res = await asyncio.to_thread(
        call_llm_json,
        judge_prompt,
        4000 # Increased massively
    )
    
    if send_sse_event:
        await send_sse_event("debate_judge_complete", {})
        
    badge_map = {
        "GO": "Go",
        "NO_GO": "No-Go",
        "CAUTION": "Proceed with Caution"
    }

    raw_verdict = judge_res.get("verdict", "CAUTION")
    
    return {
        "verdict_badge": badge_map.get(raw_verdict, "Proceed with Caution"),
        "optimist": optimist_output,
        "skeptic": skeptic_output,
        "risk_analyst": risk_analyst_output,
        "accepted_arguments": judge_res.get("accepted_arguments", ""),
        "rejected_arguments": judge_res.get("rejected_arguments", ""),
        "final_reasoning": judge_res.get("final_reasoning", "")
    }
