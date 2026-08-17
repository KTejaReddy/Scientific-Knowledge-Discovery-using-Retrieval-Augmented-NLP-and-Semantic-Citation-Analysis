"""Lightweight NLP utilities: cleaning, sentence splitting, chunking,
keyword extraction and cue-phrase matching.

These are deliberately dependency-light (pure Python + regex) so the core
install runs anywhere; spaCy/NLTK models plug in behind the same interface
when ``requirements-ml.txt`` is installed.
"""
import re

_STOPWORDS = frozenset(
    """a an the and or but if then else for of in on at to from by with about into over after before
    during between out off up down is are was were be been being am do does did done has have had having
    will would shall should can could may might must this that these those it its i we you they he she
    as not no yes more most less least very just also too only own same such than so then there here
    their our your his her them their which who whom whose what where when why how all any both each few
    many much several some such b c d e f g h j k l m n o p q r s t u v w x y z et al fig figure table
    """.split()
)

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[{])")
_TOKEN_RE = re.compile(r"[A-Za-z0-9_+.\-]{2,}")


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


def split_sentences(text: str, min_len: int = 25) -> list[str]:
    text = clean_text(text)
    if not text:
        return []
    parts = [p.strip() for p in _SENT_SPLIT.split(text)]
    sentences = [p for p in parts if len(p) >= min_len]
    if not sentences and len(text) >= min_len:
        return [text]
    return sentences or parts


def chunk_text(text: str, max_chars: int = 1500) -> list[str]:
    """Greedy sentence-merge chunking (token-approximation via chars)."""
    sentences = split_sentences(text, min_len=1)
    chunks: list[str] = []
    current = ""
    for sent in sentences:
        if current and len(current) + len(sent) > max_chars:
            chunks.append(current.strip())
            current = sent
        else:
            current = f"{current} {sent}".strip()
    if current:
        chunks.append(current.strip())
    return chunks


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall((text or "").lower())


def extract_keywords(text: str, top_k: int = 8) -> list[str]:
    counts: dict[str, int] = {}
    for tok in tokenize(text):
        if tok in _STOPWORDS or len(tok) < 3:
            continue
        counts[tok] = counts.get(tok, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [tok for tok, _ in ranked[:top_k]]


def cue_sentences(text: str, cues: list[str]) -> list[str]:
    lowered = (text or "").lower()
    return [s for s in split_sentences(text) if any(c in s.lower() for c in cues)]


def is_stopword(tok: str) -> bool:
    return tok in _STOPWORDS
