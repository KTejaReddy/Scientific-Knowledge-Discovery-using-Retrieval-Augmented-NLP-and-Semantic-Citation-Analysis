# AI Pipeline — End to End

## 1. Ingestion & indexing

```
PDF upload / metadata create / crawler
   │
   ▼
PDF Parser (PyMuPDF → pdfplumber → pypdf)   ──►  text
   ▼
Text Cleaning (whitespace, normalization)   ──►  clean text
   ▼
Sentence Splitting + Chunking (greedy merge, ~1100 chars) ──► chunks[]
   ▼
Summary (extractive: position+keyword+title scoring)
   ▼
Key Contributions (cue-phrase mining: "we propose", "outperform", …)
   ▼
Topic auto-assignment (keyword overlap against 100-topic taxonomy)
   ▼
Embedding Generation
   ├─ Sentence-Transformers all-MiniLM-L6-v2 (384-d)   [if requirements-ml.txt]
   └─ TF-IDF feature-hash (2048-d, deterministic)       [fallback]
   ▼
Vector Storage ──► data/vectors/papers.npy (+ ids.json)
```

## 2. Retrieval (semantic search & RAG share this)

```
query ──► tokenize → stopword filter
   ├─► vector search      : cosine(query_vec, matrix) → top-K
   ├─► lexical search     : title/abstract LIKE + token-overlap score
   ├─► SQL filters        : year, topic, journal, author, citations, venue, language
   ├─► fusion             : hybrid = 0.6·vector + 0.4·lexical
   ├─► rerank             : score += log1p(citation_count)·0.012   (authority boost)
   └─► serialize          : similarity, summary, contributions, related papers
```

## 3. RAG generation

```
retrieved papers → chunk (2 chunks each, top-8)
   ▼
Prompt Builder: system prompt (grounding + citation rules) + numbered context blocks [1..n]
   ▼
LLM Resolution (Integrations): openai → anthropic → gemini → groq → deepseek →
    openrouter → ollama; first enabled with a valid key wins; else local template engine
   ▼
LLM Response (streamed via SSE to the chat UI)
   ▼
Citation Validation: every [n] marker must map to a retrieved chunk — others dropped
   ▼
Persistence: answer + citations[] + chunks[] + confidence + model + latency
```

### Grounded local template engine (no-key fallback)

Deterministic and hallucination-resistant: builds the answer **exclusively** from
retrieved chunks, numbers each source `[1]..[n]`, computes confidence from the top-3
retrieval similarities, and labels itself as template-based.

## 4. Knowledge discovery services

| Service | Input | Algorithm |
|---|---|---|
| Citation graph | citation edges | NetworkX: PageRank, greedy modularity communities, ego subgraphs, shortest paths, co-citation, bibliographic coupling |
| Knowledge graph | papers + vocabulary | typed nodes (author/institution/topic/method/dataset) + typed relations from authorship, mention matching, citation direction |
| Topic modeling | abstracts | BERTopic → sklearn LDA → KMeans fallback |
| Trends | paper/year counts | growth windows, keyword momentum, linear-regression forecast |
| Gap analysis | method×dataset coverage per topic | zero-co-occurrence combinations, missing comparisons, hot-but-uncited topics |
| Summarization | abstract | sentence scoring (keyword 0.45 · position 0.35 · title 0.20); optional HF abstractive |
| Comparison | 2–6 abstracts | cue-phrase extraction per dimension + cosine similarity matrix |
| Literature review | scope query | retrieval → thematic clustering → methods/benchmarks → gaps → assembled markdown (DOCX/PDF export) |
