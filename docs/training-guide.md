# Training Guide — Upgrading the Models

SciLens ships with zero-training defaults so it runs anywhere; every component below can
be upgraded to stronger models without touching the rest of the system.

## 1. Embeddings

**Default (offline):** deterministic TF-IDF feature-hash vectors (2048-d).
**Upgrade:** install `requirements-ml.txt` → Sentence-Transformers `all-MiniLM-L6-v2`
(384-d) is used automatically.

Change the model in `.env`:

```ini
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
# or stronger: BAAI/bge-large-en-v1.5 · intfloat/multilingual-e5-large · nomic-ai/nomic-embed-text-v1.5
```

Then rebuild the index:

```
POST /api/v1/vector/rebuild      # async task, progress via WebSocket
```

> **Fine-tuning embeddings for your domain**: collect `(title, abstract)` positive pairs,
> train with `sentence-transformers` `MultipleNegativesRankingLoss`, save to
> `models/my-domain-embedder`, point `EMBEDDING_MODEL` at it, rebuild.

## 2. Topic discovery

`run_topic_model` already chains BERTopic → LDA → KMeans. Tune via the request payload:

```json
{ "type": "topic_model", "payload": { "sample_size": 5000, "n_topics": 15 } }
```

BERTopic upgrade path: `pip install bertopic`, add `umap-learn` + `hdbscan` for better
clustering; BERTopic also supports guided topic modeling with seed keywords from
`seed/vocab.py`.

## 3. Summarization

`services/summarize.py` prefers a HuggingFace `distilbart-cnn` pipeline when
`transformers` is installed. Swap the model id in `_abstractive()` or use a local
`t5-small`/`flan-t5` for speed.

## 4. RAG generation

The LLM is pluggable via **Integrations** (OpenAI/Gemini/Anthropic/Groq/DeepSeek/
OpenRouter/Ollama). For fully local, production-safe inference:

```bash
ollama pull llama3.1
# then in Integrations: Ollama → http://localhost:11434
```

`services/integrations.py::llm_complete` shows the exact payloads per provider if you
want to add a new one (model mapping lives in `DEFAULT_MODELS`).

## 5. Named entity recognition (upgrade path)

`services/knowledge_graph.py` uses vocabulary matching today. To upgrade:

```python
import spacy
nlp = spacy.load("en_core_sci_sm")     # or scispacy for biomedical
# entities → method/dataset/concept nodes; relations via dependency parsing
```

## 6. Evaluation harness

```bash
cd backend
python -m pytest tests/ -q
```

To compare embedding models quantitatively: run a fixed query set, capture
`search_logs.top_score` + `latency_ms`, and compare means. The dashboard already exposes
"Semantic Accuracy" (mean top score) and "Avg Retrieval Time" as KPIs.
