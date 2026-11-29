"""Tiny provider-agnostic LLM client (standard library only).

Set ONE of these environment variables (or put them in a .env file):
    GEMINI_API_KEY     -> Google Gemini  (free tier available, default model gemini-2.5-flash)
    ANTHROPIC_API_KEY  -> Anthropic Claude
    OPENAI_API_KEY     -> OpenAI or any OpenAI-compatible API (Groq, OpenRouter, ...) via OPENAI_BASE_URL
Without a key the app still works: every AI feature falls back to the rule-based engine.
"""
import hashlib
import json
import os
import re
import urllib.error
import urllib.request

TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "45"))
_CACHE = {}


def provider():
    """Return (name, model) of the active provider, or (None, None)."""
    forced = os.environ.get("AI_PROVIDER", "").lower()
    order = [forced] if forced else ["gemini", "anthropic", "openai"]
    for name in order:
        if name == "gemini" and (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
            return "gemini", os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        if name == "anthropic" and os.environ.get("ANTHROPIC_API_KEY"):
            return "anthropic", os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")
        if name == "openai" and os.environ.get("OPENAI_API_KEY"):
            return "openai", os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    return None, None


def available():
    return provider()[0] is not None


def _post(url, headers, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"LLM HTTP {e.code}: {detail}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"LLM network error: {e.reason}") from None


def complete(system, user, json_mode=False, max_tokens=2500, temperature=0.4):
    """Return model text. Raises RuntimeError on any failure (callers fall back to rules)."""
    name, model = provider()
    if not name:
        raise RuntimeError("no AI provider configured")
    cache_key = hashlib.sha1(f"{name}|{model}|{system}|{user}|{json_mode}".encode()).hexdigest()
    if cache_key in _CACHE:
        return _CACHE[cache_key]

    if name == "gemini":
        key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        cfg = {"maxOutputTokens": max_tokens, "temperature": temperature}
        if json_mode:
            cfg["responseMimeType"] = "application/json"
        data = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                     {"x-goog-api-key": key},
                     {"systemInstruction": {"parts": [{"text": system}]},
                      "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": cfg})
        text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
    elif name == "anthropic":
        data = _post("https://api.anthropic.com/v1/messages",
                     {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                     {"model": model, "max_tokens": max_tokens, "temperature": temperature, "system": system,
                      "messages": [{"role": "user", "content": user}]})
        text = "".join(b.get("text", "") for b in data["content"])
    else:
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        body = {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        data = _post(f"{base}/chat/completions", {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}, body)
        text = data["choices"][0]["message"]["content"]

    _CACHE[cache_key] = text
    return text


def complete_json(system, user, max_tokens=3000):
    """Ask for JSON and parse it tolerant of code fences. Returns dict/list or raises."""
    text = complete(system + "\nRespond with valid JSON only. No markdown fences, no commentary.", user,
                    json_mode=True, max_tokens=max_tokens, temperature=0.3)
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            return json.loads(text[start:end + 1])
        raise RuntimeError("model did not return JSON") from None
