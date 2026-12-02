"""
Unified Free-Tier LLM Client for Signal Stack.
Supports Groq (openai/gpt-oss-120b, qwen/qwen3.8-27b, openai/gpt-oss-20b)
and Google Gemini (gemini-3-flash-preview, gemini-flash-latest) with
robust JSON extraction and deterministic offline fallback support.
"""

import os
import re
import json
import logging
from typing import Dict, Any, Optional, Tuple
import requests

logger = logging.getLogger(__name__)

GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
]

GEMINI_MODELS = [
    "gemini-3-flash-preview",
    "gemini-flash-latest",
]


def _extract_json_object(raw_text: str) -> Optional[Dict[str, Any]]:
    """Extracts and parses a JSON object from raw LLM output, stripping fences or think blocks."""
    if not raw_text:
        return None
    cleaned = raw_text.strip()
    # Strip <think>...</think> reasoning blocks if present
    cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.DOTALL).strip()
    # Strip markdown ```json ... ``` fences
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Attempt substring slice from first '{' to last '}'
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        try:
            parsed = json.loads(cleaned[start : end + 1])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    return None


def call_llm_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 2200,
    timeout: int = 25,
) -> Optional[Dict[str, Any]]:
    """
    Calls configured Groq models first, then Gemini models, returning parsed JSON dict.
    Returns None if keys are missing or all providers fail/rate-limit.
    """
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    est_input_tokens = (len(system_prompt) + len(user_prompt)) // 3
    if groq_key and not groq_key.startswith("your_"):
        try:
            from groq import Groq
            client = Groq(api_key=groq_key)
            for model_id in GROQ_MODELS:
                # Respect Groq free-tier TPM/OTPM ceilings to avoid guaranteed 413/429 delays
                if model_id == "openai/gpt-oss-120b" and (est_input_tokens + max_tokens) > 7400:
                    continue
                if model_id == "qwen/qwen3.8-27b" and max_tokens > 900:
                    continue
                try:
                    resp = client.chat.completions.create(
                        model=model_id,
                        messages=[
                            {"role": "system", "content": f"{system_prompt} Return ONLY a raw valid JSON object."},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=temperature,
                        max_tokens=max_tokens,
                        timeout=timeout,
                    )
                    content = resp.choices[0].message.content or ""
                    parsed = _extract_json_object(content)
                    if parsed is not None:
                        return parsed
                except Exception as exc:
                    logger.warning(f"Groq model {model_id} failed: {exc}")
        except Exception as exc:
            logger.warning(f"Groq SDK initialization failed: {exc}")

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key and not gemini_key.startswith("your_"):
        for gem_model in GEMINI_MODELS:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gem_model}:generateContent?key={gemini_key}"
                payload = {
                    "contents": [
                        {
                            "parts": [
                                {"text": f"{system_prompt}\n\n{user_prompt}\n\nReturn ONLY a raw valid JSON object."}
                            ]
                        }
                    ],
                    "generationConfig": {
                        "response_mime_type": "application/json",
                        "temperature": temperature,
                    },
                }
                resp = requests.post(url, json=payload, timeout=timeout)
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = _extract_json_object(text)
                    if parsed is not None:
                        return parsed
            except Exception as exc:
                logger.warning(f"Gemini model {gem_model} failed: {exc}")

    return None


def get_active_llm_label() -> Tuple[str, str]:
    """Returns (provider_label, status_text) for UI infrastructure indicator."""
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if groq_key and not groq_key.startswith("your_"):
        return ("Groq LLM (GPT-OSS-120B)", "Active")
    if gemini_key and not gemini_key.startswith("your_"):
        return ("Gemini 3 Flash API", "Active")
    return ("Deterministic BM25 Mode", "Offline")
