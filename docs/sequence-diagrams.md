# Sequence Diagrams

## 1. Authentication + RBAC

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant F as FastAPI
    participant D as Database

    U->>F: POST /auth/login {email, password}
    F->>D: fetch user by email
    F->>F: verify PBKDF2 hash
    F->>F: sign JWT (sub, role, exp)
    F-->>U: {access_token, user}
    U->>F: GET /admin/users (Bearer token)
    F->>F: decode JWT → user.role == admin?
    alt not admin
        F-->>U: 403 Forbidden
    else admin
        F->>D: query users
        F-->>U: paginated users
    end
```

## 2. Hybrid semantic search

```mermaid
sequenceDiagram
    participant U as Browser
    participant S as Search Service
    participant V as VectorStore
    participant D as Database
    participant L as SearchLog

    U->>S: POST /search/semantic {query, filters}
    S->>S: tokenize + stopwords
    par vector & lexical candidates
        S->>V: cosine(query_vec) → top-K ids
        S->>D: LIKE + filters → candidate papers
    end
    S->>S: fuse 0.6·vec + 0.4·lex + citation boost
    S->>D: fetch authors/journal/topic/summary
    S->>L: log query, latency, top score
    S-->>U: ranked items + pagination
```

## 3. RAG chat (SSE streaming)

```mermaid
sequenceDiagram
    participant U as Browser
    participant C as Chat API
    participant R as RAG Service
    participant V as VectorStore
    participant I as Integration(s)
    participant L as LLM Provider
    participant D as Database

    U->>C: POST /chat/stream {message}
    C->>R: run_rag(message)
    R->>V: retrieve top-8 papers/chunks
    R->>R: build grounded prompt [1..8]
    alt LLM key configured
        R->>I: resolve provider
        R->>L: chat completion
        L-->>R: raw answer
        R->>R: validate [n] citations
    else no key
        R->>R: local grounded template engine
    end
    R->>D: save user msg + assistant msg (citations, chunks, confidence)
    R-->>C: result
    C-->>U: data: {type:"token",…} × N → data: {type:"done", meta} → [DONE]
```

## 4. Background task (gap analysis)

```mermaid
sequenceDiagram
    participant U as Browser
    participant A as API
    participant D as Database
    participant T as TaskManager
    participant W as WebSocket

    U->>A: POST /gaps/analyze
    A->>D: insert tasks row (pending)
    A-->>U: {task_id}
    loop poll every 1s
        T->>D: claim pending task → running
        T->>T: dispatch (thread pool)
        T->>D: progress % updates
        T-->>W: {type:"task_update", task_id}
        W-->>U: UI progress bar
    end
    T->>D: status=completed, result, finished_at
    T-->>W: final update
```

## 5. Paper upload pipeline

```mermaid
sequenceDiagram
    participant U as Browser
    participant P as Papers API
    participant X as PDF parser
    participant N as NLP
    participant E as Embedding Engine
    participant V as VectorStore
    participant D as Database

    U->>P: POST /papers/upload (multipart PDF)
    P->>X: extract text (PyMuPDF→pdfplumber→pypdf)
    X-->>P: text
    P->>N: clean + chunk + summary + contributions + topic
    P->>E: embed(title+abstract)
    P->>V: append vector + persist npy
    P->>D: insert paper + chunks + embedding record
    P-->>U: paper payload
```
