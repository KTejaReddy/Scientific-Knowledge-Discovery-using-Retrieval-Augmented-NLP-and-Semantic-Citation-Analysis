"""Extractive summarization with sentence scoring.

Score = 0.45·keyword density + 0.35·position prior + 0.20·title overlap.
Transformer-based abstractive summarization (HuggingFace pipeline) is used
automatically when ``requirements-ml.txt`` is installed.
"""
from app.models.library import Paper
from app.services.nlp import extract_keywords, split_sentences, tokenize


def _abstractive(text: str, max_len: int = 160) -> str | None:
    try:
        from transformers import pipeline  # type: ignore

        pipe = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6", device=-1)
        out = pipe(text, max_length=max_len, min_length=40, do_sample=False)
        return out[0]["summary_text"]
    except Exception:
        return None


def summarize_paper(db, paper: Paper, sentence_count: int = 4) -> str:
    sentences = split_sentences(paper.abstract or paper.title)
    if not sentences:
        return paper.title[:400]
    if len(sentences) <= sentence_count:
        return " ".join(sentences)

    abstractive = _abstractive(" ".join(sentences)[:1200])
    if abstractive:
        return abstractive

    keywords = set(extract_keywords(paper.abstract, 12))
    title_tokens = set(tokenize(paper.title))

    def score(i: int, sent: str) -> float:
        toks = set(tokenize(sent))
        kw = len(toks & keywords) / max(1, len(toks))
        tl = len(toks & title_tokens) / max(1, len(title_tokens))
        pos = 1 / (1 + 0.18 * i)
        return 0.45 * kw + 0.35 * pos + 0.20 * tl

    ranked = sorted(range(len(sentences)), key=lambda i: -score(i, sentences[i]))[:sentence_count]
    ranked.sort()
    return " ".join(sentences[i] for i in ranked)
