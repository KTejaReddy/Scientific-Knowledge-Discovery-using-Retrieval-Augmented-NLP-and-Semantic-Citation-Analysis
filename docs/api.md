# API Reference

Base URL: `/api/v1` (Swagger UI at `/docs`). All endpoints except `auth/*` and `/api/health`
require `Authorization: Bearer <token>`.

## Auth

| Method | Path | Body | Notes |
|---|---|---|---|
| POST | `/auth/login` | `{email, password}` | returns `{access_token, user}` |
| POST | `/auth/register` | `{email, password, full_name, role, institution_id?, orcid?}` | roles: admin/researcher/professor/student/reviewer/guest |
| GET | `/auth/me` | — | current user + role limits |
| POST | `/auth/change-password` | `{current_password, new_password}` | |
| GET | `/auth/roles` | — | role → AI limit map |

## Papers

| Method | Path | Notes |
|---|---|---|
| GET | `/papers?page=&page_size=&q=&sort=&order=&year_from=&year_to=&topic_id=&journal_id=&venue_type=&min_citations=&author=` | paginated list |
| POST | `/papers` | create by metadata (authors/journal/topic auto-resolved, then indexed) |
| POST | `/papers/upload` | multipart `file` (PDF) → parse → chunk → embed |
| GET | `/papers/{id}` | detail + references + citing papers + chunks |
| PUT | `/papers/{id}` | update metadata (reassigns topic) |
| DELETE | `/papers/{id}` | admin only; removes citations/chunks/vector |
| GET | `/papers/{id}/related` | embedding-similar papers |

## Search

| Method | Path | Notes |
|---|---|---|
| POST | `/search/semantic` | `{query, mode: hybrid\|semantic\|keyword\|boolean, filters{year_from,year_to,topic_id,journal_id,min_citations,author,language,venue_type}, page, page_size}` |
| GET | `/search/history` | current user's recent searches |
| GET | `/search/options` | topics, journals, years, venues, languages for filter UIs |

## Chat / RAG

| Method | Path | Notes |
|---|---|---|
| GET | `/chat/sessions` | list own sessions |
| POST | `/chat/sessions` | `{title}` |
| DELETE | `/chat/sessions/{id}` | |
| GET | `/chat/sessions/{id}/messages` | full conversation with citations/chunks/confidence |
| POST | `/chat/send` | `{session_id?, message, model}` → grounded answer JSON |
| POST | `/chat/stream` | SSE: `data: {type:"token",text}` … `data: {type:"done",meta}` … `[DONE]` |

## Graph

| Method | Path | Notes |
|---|---|---|
| GET | `/graph/citation/ego?paper_id=&depth=&max_nodes=` | neighborhood subgraph |
| GET | `/graph/citation/metrics` | nodes, edges, density, clustering, components |
| GET | `/graph/citation/pagerank?n=` | influential papers |
| GET | `/graph/citation/communities?n=` | modularity clusters |
| GET | `/graph/citation/path?a=&b=` | shortest citation path |
| GET | `/graph/citation/co-citation?paper_id=` | co-cited papers |
| GET | `/graph/citation/coupling?paper_id=` | bibliographic coupling |
| GET | `/graph/knowledge?paper_id=&topic_id=&limit=` | typed knowledge graph |

## Intelligence

| Method | Path | Notes |
|---|---|---|
| GET | `/topics` · `/topics/evolution` · `/topics/{id}` | curated topics |
| POST | `/topics/run-model` | async task (BERTopic→LDA→KMeans) |
| GET | `/trends/publications` · `/trends/emerging` · `/trends/keywords` · `/trends/forecast` | trend suite |
| GET | `/gaps` · `/gaps/report` | persisted gap analysis + markdown report |
| POST | `/gaps/analyze` | async full-corpus scan |
| POST | `/compare?paper_ids=1&paper_ids=2` | structured comparison + similarity matrix |
| GET | `/summarize/{paper_id}` | extractive summary |
| GET/POST | `/reviews`, `/reviews/{id}` | literature reviews |
| GET | `/timeline` | yearly publication/citation view |

## Analytics

| Method | Path | Notes |
|---|---|---|
| GET | `/dashboard/overview` | corpus & platform stats |
| GET | `/dashboard/charts` | growth, citations, topics, rankings, journal impact |
| GET | `/analytics/retrieval` | latency percentiles |
| GET | `/authors` · `/authors/{id}` | rankings + H-index/coauthors/collaboration graph |
| GET | `/institutions` · `/institutions/{id}` | rankings + profiles |
| GET | `/journals` · `/journals/{id}` | impact rankings + profiles |

## Workspace

`/workspace/notes`, `/workspace/bookmarks` (+`?paper_id=`, DELETE `/bookmarks/{paper_id}`),
`/workspace/collections` (+`/{id}/papers?paper_id=`), `/workspace/annotations`,
`/workspace/tasks` (+`/{id}?done=`), `/workspace/mindmaps`, `/workspace/library` — full CRUD.

## Integrations

| Method | Path | Notes |
|---|---|---|
| GET | `/integrations` | all 18 providers with status/health/latency/usage |
| POST | `/integrations` | `{provider, api_key?, base_url?, enabled}` — key encrypted at rest |
| POST | `/integrations/test` | real connectivity probe → `{ok, latency_ms, message}` |
| PUT | `/integrations/{id}?enabled=` | toggle |

## Admin (role: admin)

| Method | Path | Notes |
|---|---|---|
| GET | `/admin/users` | users + role limits |
| PUT | `/admin/users/{id}/role?role=` · `/active?active=` | role/status management |
| GET | `/admin/audit-logs` | paginated audit trail |

## Vector / Export / System

| Method | Path | Notes |
|---|---|---|
| GET | `/vector/explorer` | backend, dim, count, size, retrieval telemetry |
| POST | `/vector/rebuild` | async re-embed of the whole corpus |
| GET | `/export/search.csv?query=&mode=` | CSV of results |
| GET | `/export/reviews/{id}/export?format=markdown\|docx\|pdf` | review export |
| GET | `/api/health` | liveness + version + vector backend |
| WS | `/api/v1/ws/tasks` | task progress events |

## Pagination contract

```json
{ "items": [...], "total": 1234, "page": 1, "page_size": 10, "pages": 124 }
```

## Errors

```json
{ "detail": "human readable message" }
```
`401` invalid token · `403` role insufficient · `404` missing · `409` conflict ·
`422` validation · `429` rate limit (`role X — N req/min`).
