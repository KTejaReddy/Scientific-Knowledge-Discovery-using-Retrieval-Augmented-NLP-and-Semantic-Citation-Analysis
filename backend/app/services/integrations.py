"""Integration registry + provider health checks + LLM resolution.

Each provider entry describes its category, base URL, whether an API key is
required and how to probe it. Keys are stored Fernet-encrypted at rest and
decrypted only at call time.
"""
import time

import httpx

from app.core.security import decrypt_secret, encrypt_secret
from app.models.analytics import Integration

DEFAULT_MODELS = {
    "openai": "gpt-4o-mini",
    "anthropic": "claude-3-5-sonnet-20240620",
    "gemini": "gemini-1.5-flash",
    "groq": "llama-3.1-8b-instant",
    "deepseek": "deepseek-chat",
    "openrouter": "openrouter/auto",
    "ollama": "llama3.1",
}

PROVIDERS = [
    {"key": "openai", "name": "OpenAI", "category": "llm", "base_url": "https://api.openai.com/v1", "requires_key": True,
     "description": "GPT-4o / GPT-4o mini for RAG chat, summaries and reviews."},
    {"key": "anthropic", "name": "Anthropic Claude", "category": "llm", "base_url": "https://api.anthropic.com/v1", "requires_key": True,
     "description": "Claude 3.5 Sonnet / Haiku."},
    {"key": "gemini", "name": "Google Gemini", "category": "llm", "base_url": "https://generativelanguage.googleapis.com", "requires_key": True,
     "description": "Gemini 1.5 Flash / Pro."},
    {"key": "deepseek", "name": "DeepSeek", "category": "llm", "base_url": "https://api.deepseek.com", "requires_key": True,
     "description": "DeepSeek-Chat (reasoning-grade open model)."},
    {"key": "groq", "name": "Groq", "category": "llm", "base_url": "https://api.groq.com/openai/v1", "requires_key": True,
     "description": "Ultra-fast Llama / Mixtral inference."},
    {"key": "openrouter", "name": "OpenRouter", "category": "llm", "base_url": "https://openrouter.ai/api/v1", "requires_key": True,
     "description": "Unified access to 200+ models."},
    {"key": "ollama", "name": "Ollama (local)", "category": "llm", "base_url": "http://localhost:11434", "requires_key": False,
     "description": "Fully local LLMs — no data leaves your machine."},
    {"key": "crossref", "name": "Crossref", "category": "literature", "base_url": "https://api.crossref.org", "requires_key": False,
     "description": "DOI metadata for 120M+ scholarly works."},
    {"key": "semantic_scholar", "name": "Semantic Scholar", "category": "literature", "base_url": "https://api.semanticscholar.org", "requires_key": False,
     "description": "Citations, embeddings and open research graph."},
    {"key": "arxiv", "name": "arXiv API", "category": "literature", "base_url": "https://export.arxiv.org/api", "requires_key": False,
     "description": "Preprints across physics, CS, math, biology."},
    {"key": "pubmed", "name": "PubMed / NCBI", "category": "literature", "base_url": "https://eutils.ncbi.nlm.nih.gov", "requires_key": False,
     "description": "34M+ biomedical citations."},
    {"key": "core", "name": "CORE", "category": "literature", "base_url": "https://api.core.ac.uk/v3", "requires_key": True,
     "description": "Open-access full text aggregation."},
    {"key": "doaj", "name": "DOAJ", "category": "literature", "base_url": "https://doaj.org/api", "requires_key": False,
     "description": "Directory of Open Access Journals."},
    {"key": "google_books", "name": "Google Books", "category": "literature", "base_url": "https://www.googleapis.com/books/v1", "requires_key": False,
     "description": "Book metadata search."},
    {"key": "github", "name": "GitHub", "category": "developer", "base_url": "https://api.github.com", "requires_key": False,
     "description": "Repositories, code search and README mining."},
    {"key": "orcid", "name": "ORCID", "category": "reference", "base_url": "https://pub.orcid.org/v3.0", "requires_key": False,
     "description": "Researcher identity and affiliation records."},
    {"key": "zotero", "name": "Zotero", "category": "reference", "base_url": "https://api.zotero.org", "requires_key": True,
     "description": "Personal citation library sync."},
    {"key": "mendeley", "name": "Mendeley", "category": "reference", "base_url": "https://api.mendeley.com", "requires_key": True,
     "description": "Reference manager integration."},
]


def provider_list() -> list[dict]:
    return [
        {**p, "default_model": DEFAULT_MODELS.get(p["key"])}
        for p in PROVIDERS
    ]


def _probe(url: str, headers: dict | None = None, params: dict | None = None, timeout: float = 8.0):
    """Returns (ok, latency_ms, message)."""
    t0 = time.perf_counter()
    try:
        resp = httpx.get(url, headers=headers, params=params, timeout=timeout, follow_redirects=True)
        latency = int((time.perf_counter() - t0) * 1000)
        if resp.status_code < 500:
            return True, latency, f"HTTP {resp.status_code}"
        return False, latency, f"HTTP {resp.status_code}"
    except Exception as exc:
        latency = int((time.perf_counter() - t0) * 1000)
        return False, latency, str(exc)[:160]


def test_provider(provider_key: str, api_key: str = "", base_url: str = "") -> dict:
    """Real connectivity probe for each provider. Returns {ok, latency_ms, message}."""
    p = next((x for x in PROVIDERS if x["key"] == provider_key), None)
    if p is None:
        return {"ok": False, "latency_ms": 0, "message": "Unknown provider"}
    base = (base_url or p["base_url"]).rstrip("/")

    probes = {
        "arxiv": (f"{base}/query", {"search_query": "all:electron", "max_results": "1"}),
        "crossref": (f"{base}/works", {"rows": "1"}),
        "semantic_scholar": (f"{base}/graph/v1/paper/search", {"query": "transformer", "limit": "1"}),
        "pubmed": (f"{base}/entrez/eutils/esearch.fcgi", {"db": "pubmed", "term": "artificial intelligence", "retmode": "json"}),
        "doaj": (f"{base}/search/articles/artificial+intelligence", None),
        "google_books": (f"{base}/volumes", {"q": "artificial intelligence", "maxResults": "1"}),
        "orcid": (f"{base}/search", None),
        "github": (f"{base}/rate_limit", None),
        "ollama": (f"{base}/api/tags", None),
        "openai": (f"{base}/models", None),
        "anthropic": (f"{base}/models", None),
        "groq": (f"{base}/models", None),
        "deepseek": (f"{base}/models", None),
        "openrouter": (f"{base}/models", None),
        "core": (f"{base}/articles", None),
        "zotero": (f"{base}", None),
        "mendeley": (f"{base}", None),
    }
    url, params = probes.get(provider_key, (base, None))
    headers = {}
    if p["requires_key"] and api_key:
        headers["Authorization"] = f"Bearer {api_key}"
        if provider_key == "anthropic":
            headers["anthropic-version"] = "2023-06-01"
        if provider_key == "orcid":
            headers["Accept"] = "application/json"
    if provider_key == "gemini" and api_key:
        url = f"{base}/v1beta/models"
        params = {"key": api_key}

    if p["requires_key"] and not api_key:
        return {"ok": False, "latency_ms": 0, "message": "API key required but not provided"}

    ok, latency, message = _probe(url, headers, params)
    return {"ok": ok, "latency_ms": latency, "message": message}


# --------------------------------------------------------------------------- #
# LLM resolution + completion
# --------------------------------------------------------------------------- #
def resolve_llm(db, prefer: str = "auto") -> dict | None:
    """Find the first enabled LLM integration (respecting a preference)."""
    llms = [p for p in PROVIDERS if p["category"] == "llm"]
    if prefer and prefer != "auto":
        llms = sorted(llms, key=lambda p: 0 if p["key"] == prefer else 1)
    for p in llms:
        integ = (
            db.query(Integration)
            .filter(
                Integration.provider == p["key"],
                Integration.enabled.is_(True),
            )
            .first()
        )
        if integ is None:
            continue
        key = decrypt_secret(integ.api_key_encrypted or "") if p["requires_key"] else ""
        if p["requires_key"] and not key:
            continue
        model = integ.label or DEFAULT_MODELS.get(p["key"]) or "default"
        return {
            "provider": p["key"],
            "key": key,
            "base_url": (integ.base_url or p["base_url"]).rstrip("/"),
            "model": model,
        }
    return None


def record_usage(db, provider: str, latency_ms: int = 0) -> None:
    integ = db.query(Integration).filter(Integration.provider == provider).first()
    if integ:
        integ.usage_count = (integ.usage_count or 0) + 1
        integ.latency_ms = latency_ms
        db.commit()


def llm_complete(llm: dict, messages: list[dict], max_tokens: int = 1400) -> str:
    """Call the resolved provider; OpenAI-compatible APIs share one path."""
    provider = llm["provider"]
    base = llm["base_url"]
    key = llm["key"]
    model = llm.get("model") or DEFAULT_MODELS.get(provider, "default")

    if provider == "anthropic":
        resp = httpx.post(
            f"{base}/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            json={"model": model, "max_tokens": max_tokens, "messages": messages},
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["content"][0]["text"]

    if provider == "gemini":
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = next((m["content"] for m in messages if m["role"] == "user"), "")
        parts = [{"text": system}] if system else []
        parts.append({"text": user})
        resp = httpx.post(
            f"{base}/v1beta/models/{model}:generateContent",
            params={"key": key},
            json={"contents": [{"role": "user", "parts": parts}]},
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    if provider == "ollama":
        resp = httpx.post(
            f"{base}/api/chat",
            json={"model": model, "messages": messages, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]

    # OpenAI-compatible
    headers = {"Authorization": f"Bearer {key}"}
    resp = httpx.post(
        f"{base}/chat/completions",
        headers=headers,
        json={"model": model, "messages": messages, "max_tokens": max_tokens},
        timeout=90,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def save_integration(db, user_id: int, provider_key: str, api_key: str = "", base_url: str = "", enabled: bool = True) -> dict:
    integ = (
        db.query(Integration)
        .filter(Integration.user_id == user_id, Integration.provider == provider_key)
        .first()
    )
    if integ is None:
        integ = Integration(user_id=user_id, provider=provider_key)
        db.add(integ)
    if api_key:
        integ.api_key_encrypted = encrypt_secret(api_key)
    if base_url:
        integ.base_url = base_url
    integ.enabled = enabled
    integ.status = "configured"
    db.commit()
    db.refresh(integ)
    return integration_payload(db, integ)


def integration_payload(db, integ: Integration) -> dict:
    meta = next((p for p in PROVIDERS if p["key"] == integ.provider), {})
    return {
        "id": integ.id,
        "provider": integ.provider,
        "name": meta.get("name", integ.provider),
        "category": meta.get("category", "other"),
        "description": meta.get("description", ""),
        "requires_key": meta.get("requires_key", False),
        "base_url": integ.base_url,
        "status": integ.status,
        "health": integ.health,
        "latency_ms": integ.latency_ms,
        "usage_count": integ.usage_count,
        "enabled": integ.enabled,
        "has_key": bool(integ.api_key_encrypted),
        "last_used": integ.last_used.isoformat() if integ.last_used else None,
        "last_checked": integ.last_checked.isoformat() if integ.last_checked else None,
        "logs": (integ.logs or [])[-20:],
    }
