import os
import httpx
from typing import Optional

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OLLAMA_URL = os.getenv('OLLAMA_URL')


def rewrite_text(text: str) -> str:
    """Synchronous convenience wrapper for rewriting text.

    This function will try Ollama first (if configured), then OpenAI, then a local fallback.
    """
    if OLLAMA_URL:
        try:
            return _rewrite_via_ollama(text)
        except Exception:
            pass
    if OPENAI_API_KEY:
        try:
            return _rewrite_via_openai(text)
        except Exception:
            pass
    return _simple_clean(text)


def _rewrite_via_ollama(text: str) -> str:
    """Call a local Ollama HTTP endpoint (blocking)."""
    url = OLLAMA_URL.rstrip('/') + '/v1/generate'
    payload = {
        "model": "gemma3:1b",
        "input": f"Rewrite this resume content for clarity and professional tone:\n\n{text}",
    }
    r = httpx.post(url, json=payload, timeout=60.0)
    r.raise_for_status()
    data = r.json()
    # Best-effort extraction
    if isinstance(data, dict):
        for key in ('content', 'result', 'output', 'text'):
            if key in data:
                return data[key]
    return str(data)


def _rewrite_via_openai(text: str) -> str:
    """Call OpenAI via `openai` package if available. This is a blocking call."""
    try:
        import openai
    except Exception as e:
        raise RuntimeError('openai package is not installed') from e
    openai.api_key = OPENAI_API_KEY
    prompt = f"Rewrite this resume content for clarity and professional tone:\n\n{text}"
    resp = openai.ChatCompletion.create(
        model='gpt-4o-mini',
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200,
    )
    return resp.choices[0].message.content


def _simple_clean(text: str) -> str:
    """Minimal local fallback used for development when no LLM is configured."""
    cleaned = ' '.join(text.split())
    return cleaned[:16000]

def generate_embedding(text: str) -> Optional[list[float]]:
    """Generate embeddings for a text using Ollama."""
    if not OLLAMA_URL:
        return None
    try:
        url = OLLAMA_URL.rstrip('/') + '/api/embeddings'
        payload = {
            "model": "gemma3:1b",
            "prompt": text,
        }
        r = httpx.post(url, json=payload, timeout=60.0)
        r.raise_for_status()
        data = r.json()
        return data.get("embedding")
    except Exception:
        return None
