# Database Schema

## ER diagram

```mermaid
erDiagram
    users ||--o{ papers : uploads
    users ||--o{ chat_sessions : owns
    users ||--o{ bookmarks : has
    users ||--o{ collections : has
    users ||--o{ annotations : has
    users ||--o{ notes : has
    users ||--o{ task_items : has
    users ||--o{ mindmaps : has
    users ||--o{ reviews : has
    users ||--o{ integrations : configures

    institutions ||--o{ authors : employs
    institutions ||--o{ users : belongs_to
    journals ||--o{ papers : publishes
    topics ||--o{ papers : categorizes

    papers ||--o{ paper_authors : has
    authors ||--o{ paper_authors : appears_in
    papers ||--o{ citations : cites
    papers ||--o{ citations : is_cited_by
    papers ||--o{ chunks : split_into
    papers ||--o{ embedding_records : embedded_by

    chat_sessions ||--o{ chat_messages : contains
    topics ||--o{ trend_signals : has
    topics ||--o{ research_gaps : has
```

## Table dictionary (26 tables)

### Identity & security
| Table | Purpose |
|---|---|
| `users` | email, PBKDF2 hash, role, orcid, institution, ai_limits, is_active |
| `audit_logs` | action, resource, details, IP — every sensitive mutation |
| `integrations` | provider, **Fernet-encrypted** API key, status/health/latency/usage/logs |

### Library
| Table | Purpose |
|---|---|
| `institutions` | name, country, city, type, founded_year |
| `journals` | name, publisher, issn, impact_factor, field |
| `authors` | name, affiliation, h_index, citation_count, research_areas |
| `topics` | name, area, keywords, color, paper_count, avg_year, growth_rate, is_emerging |
| `papers` | title, abstract, doi, year, keywords, venue_type, journal_id, topic_id, citation_count, summary, key_contributions, embedding_status, source |
| `paper_authors` | N:M join with position |
| `citations` | paper_id → cited_paper_id (unique pair), context, intent |
| `chunks` | paper_id, idx, text, tokens |
| `embedding_records` | paper_id (unique), model, dim, status |

### Workspace
| Table | Purpose |
|---|---|
| `chat_sessions` / `chat_messages` | RAG conversations; messages store citations[], chunks[], confidence, model, latency, tokens |
| `bookmarks` | user × paper |
| `collections` | named folders with paper_ids[] |
| `annotations` | quote, note, color, position |
| `notes` | title, content, tags, pinned |
| `task_items` | todo list with priority/project |
| `mindmaps` | nodes[]/edges[] JSON |
| `reviews` | generated literature reviews (sections, markdown) |

### Analytics
| Table | Purpose |
|---|---|
| `search_logs` | query, mode, result_count, top_score, latency_ms |
| `trend_signals` | topic × year → paper_count, citation_count |
| `research_gaps` | persisted gap findings with evidence + opportunities |
| `notifications` | in-app alerts |
| `tasks` | background jobs: type, status, progress, payload, result, error |

## Migration strategy

- **Dev**: `Base.metadata.create_all` on boot; fresh seeds rebuild the schema
  (`drop_all`/`create_all`) to avoid drift.
- **Prod**: Alembic is configured (`backend/alembic.ini` + `alembic/env.py`). Workflow:

```bash
cd backend
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

- **Postgres**: set `DATABASE_URL=postgresql+psycopg2://…` — zero code changes.
  JSON columns map to `JSONB`-compatible types; the WAL journal is SQLite-only.
