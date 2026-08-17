// Shared API types mirroring the backend payloads.

export interface Author {
  id: number
  name: string
  affiliation?: string
  institution_id?: number | null
  orcid?: string
  h_index?: number
  citation_count?: number
  research_areas?: string[]
  publication_count?: number
  position?: number
}

export interface Paper {
  id: number
  title: string
  abstract: string
  doi: string
  year: number
  language: string
  keywords: string[]
  venue_type: 'journal' | 'conference' | 'preprint'
  conference: string
  volume: string
  pages: string
  citation_count: number
  reference_count: number
  download_count: number
  summary: string
  key_contributions: string[]
  topic_id?: number | null
  topic?: string | null
  journal?: string | null
  journal_id?: number | null
  authors: Author[]
  similarity?: number
  related_papers?: number[]
  chunk_count?: number
  embedding_status?: string
  source?: string
  created_at?: string
}

export interface Topic {
  id: number
  name: string
  area: string
  keywords: string[]
  color: string
  paper_count: number
  avg_year: number
  growth_rate: number
  is_emerging: boolean
  representative_papers?: { id: number; title: string; year: number; citations: number }[]
}

export interface SearchResult {
  query: string
  mode: string
  items: Paper[]
  total: number
  page: number
  page_size: number
  pages: number
  latency_ms: number
  top_score: number
}

export interface ChatCitation {
  paper_id: number
  title: string
  year: number
  authors: string[]
  score: number
}

export interface ChatChunk {
  paper_id: number
  title: string
  text: string
  score: number
}

export interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  content: string
  citations: ChatCitation[]
  chunks: ChatChunk[]
  confidence: number
  model: string
  latency_ms: number
  tokens: number
  created_at?: string
}

export interface ChatSession {
  id: number
  title: string
  model: string
  message_count: number
  created_at?: string
}

export interface User {
  id: number
  email: string
  full_name: string
  role: string
  role_display: string
  orcid?: string
  institution_id?: number | null
  institution?: string | null
  bio?: string
  avatar?: string
  is_active: boolean
  ai_limits: Record<string, number>
  limits?: number
  created_at?: string
}

export interface DashboardOverview {
  papers: number
  authors: number
  institutions: number
  journals: number
  topics: number
  citations: number
  embeddings: number
  embedding_backend: string
  vector_dim: number
  vector_size_bytes: number
  vector_size_mb: number
  kg_nodes: number
  ai_requests: number
  search_requests: number
  users: number
  avg_retrieval_ms: number
  semantic_accuracy: number
  recent_papers: Paper[]
}

export interface GraphNode {
  id: number | string
  label: string
  type?: string
  year?: number
  citations?: number
  topic?: string | null
  is_center?: boolean
  community?: number | null
}

export interface GraphEdge {
  source: number | string
  target: number | string
  kind?: string
  relation?: string
}

export interface Integration {
  provider: string
  name: string
  category: string
  description: string
  requires_key: boolean
  status: string
  health: string
  latency_ms: number
  usage_count: number
  enabled: boolean
  has_key: boolean
  logs: { ts: string; action: string; ok: boolean; message: string; latency_ms: number }[]
  default_model?: string
  base_url?: string
}

export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}
