import json
from app.agents.decomposer import decompose_goal
from app.agents.executor import execute_subtask
from app.agents.strategist import generate_strategies, evaluate_strategies
from app.tools.gemini_client import call_llm_json
from app.schemas import SubtaskResult, FinalVerdict, Strategy, StrategyEvaluation

VERDICT_PROMPT = """You are GoalMind. You have completed all research subtasks for this goal: "{goal}"

Planning strategy used: {strategy_name} — {strategy_description}

All research findings:
{all_findings}

Now deliver the final executive verdict.

Return ONLY a valid JSON object:
{{
  "executive_summary": "3-4 sentence high-level summary of ALL findings combined",
  "top_opportunities": [
    "Specific opportunity 1 backed by research data",
    "Specific opportunity 2",
    "Specific opportunity 3"
  ],
  "top_risks": [
    "Specific risk 1 with reasoning",
    "Specific risk 2",
    "Specific risk 3"
  ],
  "immediate_next_steps": [
    "Concrete action step 1 for the next 30 days",
    "Concrete action step 2",
    "Concrete action step 3"
  ],
  "overall_verdict": "Go",
  "verdict_reason": "One decisive sentence explaining the verdict. Be direct.",
  "confidence_score": 78
}}

overall_verdict MUST be exactly one of: Go, No-Go, Proceed with Caution
confidence_score is an integer 0-100.
BE DECISIVE. No wishy-washy answers.
"""

async def run_agent(goal: str):
    """
    Async generator that yields SSE events.
    Each yield is a complete SSE-formatted string.
    """
    
    def sse(event_type: str, data: dict) -> str:
        payload = json.dumps({"type": event_type, **data})
        return f"data: {payload}\n\n"

    try:
        # ── PHASE 0: Tree-of-Thought Strategy Selection ──
        yield sse("status", {"message": "Generating planning strategies...", "phase": "strategy"})

        strategies_raw = generate_strategies(goal)
        strategies = [Strategy(**s) for s in strategies_raw]

        yield sse("strategies_generated", {
            "strategies": [s.model_dump() for s in strategies]
        })

        yield sse("status", {"message": "Evaluating strategies...", "phase": "strategy_eval"})

        evaluation_raw = evaluate_strategies(goal, strategies_raw)
        evaluation = StrategyEvaluation(**evaluation_raw)

        # Find the selected strategy object
        selected = next(
            (s for s in strategies if s.id == evaluation.selected_strategy_id),
            strategies[0]
        )

        yield sse("strategy_selected", {
            "evaluation": evaluation.model_dump(),
            "selected_strategy": selected.model_dump()
        })

        # ── PHASE 1: Decompose (now guided by chosen strategy) ──
        yield sse("status", {
            "message": f"Decomposing goal using {selected.name}...",
            "phase": "decompose"
        })
        
        subtasks = decompose_goal(goal, selected)
        
        yield sse("subtasks_ready", {
            "subtasks": [s.model_dump() for s in subtasks]
        })

        # ── PHASE 2: Execute each subtask ──
        results: list[SubtaskResult] = []
        
        for subtask in subtasks:
            # Signal start
            yield sse("subtask_start", {
                "task_id": subtask.id,
                "title": subtask.title,
                "description": subtask.description
            })
            
            # Execute (this does web search + Gemini call)
            result = execute_subtask(subtask, goal, results)
            results.append(result)
            
            # Signal complete with full result
            yield sse("subtask_complete", {
                "task_id": subtask.id,
                "result": result.model_dump()
            })

        # ── PHASE 3: Final Verdict & Debate ──
        yield sse("status", {"message": "Generating final verdict & debate...", "phase": "verdict"})
        
        all_findings = "\n\n".join([
            f"=== {r.subtask_title} ===\n"
            f"Findings: {chr(10).join(r.key_findings)}\n"
            f"Analysis: {r.analysis}\n"
            f"Recommendation: {r.recommendation}\n"
            f"Confidence: {r.confidence_level}"
            for r in results
        ])
        
        verdict_prompt = VERDICT_PROMPT.format(
            goal=goal,
            strategy_name=selected.name,
            strategy_description=selected.description,
            all_findings=all_findings
        )
        
        # We need to run the traditional structured breakdown and the new debate concurrently.
        import asyncio
        from app.agents.verdict_debate import run_debate_verdict
        
        async def _send_sse(event_type, msg_data):
            # Hack to get the generator to yield inside an async callback? No, we can't yield from a callback easily.
            # Instead we append to a queue and yield from the queue, OR we don't emit SSE from inside the debate.
            # actually, run_debate_verdict accepts an async callback. But we are inside an async generator (`run_agent`).
            # Python async generators cannot easily be pushed to from another task unless done carefully with queues.
            # Wait, the prompt says "run this instead ... Replace the single call with a 4-agent debate pipeline ... 
            # fall back to the original single verdict call". The user said: "The Judge's verdict value maps to the existing verdict field ... The existing verdict badge continues to read from the same verdict field".
            # Hmm. I'll just write a local emit wrapper? No, `yield` only works directly in the generator.
            pass
            
        # Due to SSE yield structure, we emit events carefully.
        # Actually, let's just use asyncio.gather for both structured verdict and debate. 
        # But wait, debate produces SSE. Since we're in an async generator, we can't `yield` from a nested task directly.
        
        # Let's run debate and standard call concurrently using asyncio tasks:
        # Instead of pushing SSE from `run_debate_verdict`, we will run them independently if possible.
        # But user wants SSE events as they happen!
        
        # To do SSE properly from `run_agent` generator while `run_debate_verdict` is concurrent:
        import queue
        q = asyncio.Queue()
        
        async def _send_sse_queue(event_type, msg_data):
            await q.put((event_type, msg_data))
            
        async def wrapper_structured():
            return await asyncio.to_thread(call_llm_json, verdict_prompt, 4000)
            
        async def wrapper_debate():
            try:
                res = await run_debate_verdict(goal, all_findings, _send_sse_queue)
                await q.put(("debate_done", res))
            except Exception as e:
                import traceback
                traceback.print_exc()
                print(f"Debate pipeline failed: {repr(e)}")
                await q.put(("debate_done", None))
                
        # Fire and forget the two tasks
        t1 = asyncio.create_task(wrapper_structured())
        t2 = asyncio.create_task(wrapper_debate())
        
        debate_result = None
        verdict_data = None
        tasks_done = 0
        
        while tasks_done < 2:
            try:
                # Wait for next event or task finish
                done, pending = await asyncio.wait([t1, t2], timeout=0.1, return_when=asyncio.FIRST_COMPLETED)
                
                # Check queue for SSE
                while not q.empty():
                    evt, data = q.get_nowait()
                    if evt == "debate_done":
                        debate_result = data
                    else:
                        yield sse(evt, data)
                
                for t in done:
                    if t == t1:
                        verdict_data = t.result()
                        tasks_done += 1
                        t1 = asyncio.create_task(asyncio.sleep(999)) # dummy to keep loop simple
                    elif t == t2:
                        tasks_done += 1
                        t2 = asyncio.create_task(asyncio.sleep(999))
            except Exception as e:
                break
                
        # Empty remaining queue
        while not q.empty():
            evt, data = q.get_nowait()
            if evt == "debate_done":
                debate_result = data
            else:
                yield sse(evt, data)
                
        if not verdict_data:
            verdict_data = await asyncio.to_thread(call_llm_json, verdict_prompt, 4000)
            
        final_data = dict(verdict_data) if isinstance(verdict_data, dict) else {}
        if debate_result and isinstance(debate_result, dict):
            final_data["debate"] = debate_result
            final_data["overall_verdict"] = debate_result.get("verdict_badge", "Proceed with Caution")
            
        verdict = FinalVerdict(**final_data)
        
        yield sse("verdict_ready", {"verdict": verdict.model_dump()})
        
        # ── DONE ──
        yield sse("complete", {"message": "Analysis complete"})

    except Exception as e:
        yield sse("error", {"message": str(e)})