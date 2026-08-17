"""Retrieval-Augmented Generation pipeline.

retrieve (hybrid) -> chunk -> prompt builder -> LLM (or local grounded
fallback) -> citation validation -> persistence. Every answer is stored with
its citations, retrieved chunks, confidence, model and latency.
"""
import re
import time

from app.models.workspace import ChatMessage, ChatSession
from app.services.integrations import llm_complete, resolve_llm
from app.services.mock_llm import build_grounded_answer
from app.services.nlp import chunk_text
from app.services.retrieval import semantic_search

_SYSTEM_PROMPT = (
    "You are SciLens, a research intelligence assistant. Answer the user's research "
    "question using ONLY the provided context chunks. Ground every claim in at least "
    "one chunk by appending its number in brackets, e.g. [1] or [2][3]. If the context "
    "does not contain enough information, say so explicitly instead of guessing. "
    "Structure long answers with markdown headings and bullets. Never invent "
    "references, numbers or citations that are not in the context."
)

_REF_SPLIT = re.compile(r"\[(\d+)\]")


def _author_names(authors) -> list[str]:
    """Authors arrive as dicts (retrieved items) or plain strings (mock refs)."""
    names = []
    for a in authors or []:
        if isinstance(a, dict):
            names.append(a.get("name", ""))
        else:
            names.append(str(a))
    return names


def _build_prompt(query: str, retrieved: list[dict]) -> list[dict]:
    ctx_lines = []
    for i, r in enumerate(retrieved, start=1):
        ctx_lines.append(f"[{i}] {r['title']} ({r['year']})\n{r['chunk'].strip()}")
    context = "\n\n".join(ctx_lines)
    user_prompt = f"Context chunks:\n{context}\n\nQuestion: {query}\n\nProvide a grounded, well-structured answer with [n] citations."
    return [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def _validate_citations(answer: str, retrieved: list[dict]) -> tuple[str, list[dict]]:
    """Keep only citations that map to retrieved papers; drop the rest."""
    used = sorted({int(m) for m in _REF_SPLIT.findall(answer)})
    used = [i for i in used if 1 <= i <= len(retrieved)]
    refs = [retrieved[i - 1] for i in used]
    return answer, refs


def run_rag(db, user, session_id: int | None, query: str, model: str = "auto", top_k: int = 8) -> dict:
    t0 = time.perf_counter()

    # -- session -------------------------------------------------------------- #
    if session_id:
        session = db.get(ChatSession, session_id)
        if session is None or session.user_id != user.id:
            session = None
    else:
        session = None
    if session is None:
        session = ChatSession(user_id=user.id, title=query[:80], model=model)
        db.add(session)
        db.commit()
        db.refresh(session)
    elif session.title == "New conversation":
        session.title = query[:80]
        db.commit()

    db.add(ChatMessage(session_id=session.id, role="user", content=query))
    db.commit()

    # -- retrieve -------------------------------------------------------------- #
    search = semantic_search(
        db, query, mode="hybrid", filters={}, page=1, page_size=top_k, user_id=user.id
    )
    papers = search["items"]
    retrieved: list[dict] = []
    for it in papers:
        text = it["abstract"] or it["summary"] or it["title"]
        chunks = chunk_text(text, max_chars=1100)
        if not chunks:
            chunks = [it["title"]]
        for c in chunks[:2]:
            retrieved.append(
                {
                    "paper_id": it["id"],
                    "title": it["title"],
                    "year": it["year"],
                    "authors": it["authors"],
                    "chunk": c,
                    "score": it["similarity"],
                }
            )
    retrieved = retrieved[:top_k]

    # -- generate --------------------------------------------------------------- #
    used_model = "scilens-local-template-v1"
    used_llm = None
    raw_answer = ""
    try:
        used_llm = resolve_llm(db, prefer=model)
    except Exception:
        used_llm = None

    if used_llm is not None:
        try:
            raw_answer = llm_complete(used_llm, _build_prompt(query, retrieved))
            used_model = used_llm.get("model") or used_llm["provider"]
        except Exception:
            raw_answer = ""

    if raw_answer:
        answer, refs = _validate_citations(raw_answer, retrieved)
        confidence = 0.5 + 0.4 * min(
            1.0, sum(r["score"] for r in retrieved[:3]) / max(1, len(retrieved[:3]))
        )
        confidence = max(0.5, min(0.97, confidence))
    else:
        result = build_grounded_answer(query, retrieved)
        answer = result["answer"]
        refs = result["references"]
        confidence = result["confidence"]

    citations = [
        {
            "paper_id": r["paper_id"],
            "title": r["title"],
            "year": r["year"],
            "authors": _author_names(r.get("authors")),
            "score": round(r.get("score", 0), 4),
        }
        for r in refs
    ]
    chunk_payload = [
        {"paper_id": r["paper_id"], "title": r["title"], "text": r["chunk"], "score": round(r["score"], 4)}
        for r in retrieved
    ]

    latency_ms = int((time.perf_counter() - t0) * 1000)
    tokens = max(10, len(answer) // 4)
    msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=answer,
        citations=citations,
        chunks=chunk_payload,
        confidence=confidence,
        model=used_model,
        latency_ms=latency_ms,
        tokens=tokens,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    return {
        "session_id": session.id,
        "message_id": msg.id,
        "answer": answer,
        "citations": citations,
        "chunks": chunk_payload,
        "confidence": confidence,
        "model": used_model,
        "latency_ms": latency_ms,
        "tokens": tokens,
        "search_latency_ms": search["latency_ms"],
        "retrieved_count": len(retrieved),
    }
