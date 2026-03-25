from __future__ import annotations

import google.generativeai as genai
import json
import re
import time
from app.config import settings

# ── API Key Rotation ──
# Build list of available keys, rotate between them on each call
_api_keys = [settings.gemini_api_key]
if settings.gemini_api_key_2 and settings.gemini_api_key_2 != "YOUR_SECOND_KEY_HERE":
    _api_keys.append(settings.gemini_api_key_2)
if settings.gemini_api_key_3 and settings.gemini_api_key_3 != "YOUR_THIRD_KEY_HERE":
    _api_keys.append(settings.gemini_api_key_3)
if settings.gemini_api_key_4 and settings.gemini_api_key_4 != "YOUR_FOURTH_KEY_HERE":
    _api_keys.append(settings.gemini_api_key_4)

_call_counter = 0

print(f"[INIT] Loaded {len(_api_keys)} Gemini API key(s)")


def _get_model():
    """Get a model configured with the next API key in rotation."""
    global _call_counter
    key_index = _call_counter % len(_api_keys)
    _call_counter += 1
    
    key = _api_keys[key_index]
    genai.configure(api_key=key)
    print(f"[KEY] Using API key #{key_index + 1} (ending ...{key[-4:]})")
    return genai.GenerativeModel('gemini-2.5-flash')


def _extract_text(response) -> str:
    """Safely extract text from Gemini response."""
    try:
        text = response.text
        if text and text.strip():
            return text.strip()
    except Exception:
        pass
    
    try:
        parts_text = []
        for part in response.parts:
            if hasattr(part, 'text') and part.text:
                parts_text.append(part.text)
        if parts_text:
            return "\n".join(parts_text).strip()
    except Exception:
        pass
    
    try:
        for candidate in response.candidates:
            for part in candidate.content.parts:
                if hasattr(part, 'text') and part.text:
                    return part.text.strip()
    except Exception:
        pass
    
    return ""


def _try_repair_truncated_json(text: str) -> dict | list | None:
    """Repair JSON that was truncated mid-output (model ran out of tokens)."""
    open_braces = text.count('{') - text.count('}')
    open_brackets = text.count('[') - text.count(']')
    
    if open_braces <= 0 and open_brackets <= 0:
        return None

    repaired = text.rstrip()
    
    # 1. Remove dangling partial key-value pairs where the value string was started but not finished
    repaired = re.sub(r'(?:,\s*)?"[^"]*"\s*:\s*"[^"]*$', '', repaired)
    
    # 2. Remove dangling keys (with or without comma, colon, etc.)
    # Example: `, "confidence":`   or   `"confidence":`
    repaired = re.sub(r'(?:,\s*)?"[^"]*"\s*:\s*$', '', repaired)
    
    # 3. Remove dangling partial keys
    # Example: `, "confid`
    repaired = re.sub(r'(?:,\s*)?"[^"]*$', '', repaired)
    
    # 4. Remove trailing comma just in case
    repaired = re.sub(r',\s*$', '', repaired)
    
    # Close open brackets/braces
    open_braces = repaired.count('{') - repaired.count('}')
    open_brackets = repaired.count('[') - repaired.count(']')
    
    repaired += '}' * max(0, open_braces)
    repaired += ']' * max(0, open_brackets)
    
    # Fix order: if we started with array, array should close last
    if repaired.lstrip().startswith('['):
        # Re-count and re-close properly
        repaired_clean = text.rstrip()
        repaired_clean = re.sub(r',\s*"[^"]*"?\s*:\s*"[^"]*$', '', repaired_clean)
        repaired_clean = re.sub(r',\s*"[^"]*$', '', repaired_clean)
        repaired_clean = re.sub(r':\s*"[^"]*$', ': ""', repaired_clean)
        repaired_clean = re.sub(r',\s*$', '', repaired_clean)
        
        ob = repaired_clean.count('{') - repaired_clean.count('}')
        obr = repaired_clean.count('[') - repaired_clean.count(']')
        repaired = repaired_clean + '}' * max(0, ob) + ']' * max(0, obr)
    
    # Fix trailing commas
    repaired = re.sub(r',\s*([}\]])', r'\1', repaired)
    
    try:
        parsed = json.loads(repaired)
        print(f"[REPAIR] Successfully repaired truncated JSON")
        return parsed
    except json.JSONDecodeError:
        return None


def _clean_and_parse_json(text: str) -> dict | list:
    """Try multiple strategies to extract valid JSON from text."""
    if not text:
        raise ValueError("Empty response from LLM")
    
    # Strategy 1: Direct parse
    try:
        parsed = json.loads(text)
        if isinstance(parsed, str):
            parsed = json.loads(parsed)
        return parsed
    except json.JSONDecodeError:
        pass
    
    # Strategy 2: Strip markdown
    cleaned = re.sub(r'```json\s*', '', text)
    cleaned = re.sub(r'```\s*', '', cleaned)
    cleaned = cleaned.strip()
    
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, str):
            parsed = json.loads(parsed)
        return parsed
    except json.JSONDecodeError:
        pass
    
    # Strategy 3: Find JSON start
    start_arr = cleaned.find('[')
    start_obj = cleaned.find('{')
    
    if start_arr == -1 and start_obj == -1:
        raise ValueError(f"No JSON found: {text[:200]}")
    
    start = min(
        start_arr if start_arr != -1 else 99999,
        start_obj if start_obj != -1 else 99999
    )
    
    extracted = cleaned[start:]
    extracted = re.sub(r',\s*([}\]])', r'\1', extracted)
    
    try:
        parsed = json.loads(extracted)
        if isinstance(parsed, str):
            parsed = json.loads(parsed)
        return parsed
    except json.JSONDecodeError:
        pass
    
    # Strategy 4: Repair truncated JSON
    repaired = _try_repair_truncated_json(extracted)
    if repaired is not None:
        return repaired
    
    raise ValueError(f"Could not parse JSON (len={len(text)}): {text[:300]}")


def call_llm_json(prompt: str, max_tokens: int = 4000) -> dict | list:
    """
    Calls Gemini with API key rotation and extracts JSON.
    """
    last_error = None
    
    for attempt in range(2):
        try:
            time.sleep(1)
            
            model = _get_model()
            
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=0.1,
                    response_mime_type="application/json",
                )
            )
            
            text = _extract_text(response)
            
            if not text:
                print(f"[DEBUG] Empty response from model")
                raise ValueError("LLM returned empty response")
            
            print(f"[OK] Got response ({len(text)} chars)")
            return _clean_and_parse_json(text)

        except Exception as e:
            last_error = e
            error_msg = str(e).lower()
            if "429" in error_msg or "quota" in error_msg or "rate" in error_msg or "resource" in error_msg:
                wait = 10
                print(f"[!] Rate limited. Waiting {wait}s... (Attempt {attempt + 1}/2)")
                time.sleep(wait)
            elif attempt < 1:
                print(f"[!] Attempt {attempt + 1}/2 failed: {e}")
                time.sleep(2)
            else:
                raise e
                
    raise Exception(f"Gemini API failed after 2 attempts. Last error: {last_error}")