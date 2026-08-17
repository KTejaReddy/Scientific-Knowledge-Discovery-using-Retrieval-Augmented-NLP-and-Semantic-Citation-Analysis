import { useEffect, useRef } from 'react'
import cytoscape from 'cytoscape'
import ReactFlow, { Background, Controls, MarkerType, type Edge, type Node } from 'reactflow'
import 'reactflow/dist/style.css'
import type { GraphEdge, GraphNode } from '@/lib/types'

const TYPE_COLORS: Record<string, string> = {
  paper: '#6366f1',
  author: '#22d3ee',
  institution: '#a78bfa',
  topic: '#f472b6',
  method: '#4ade80',
  dataset: '#fb923c',
  coauthor: '#22d3ee',
  concept: '#facc15',
}

export function nodeColor(type?: string): string {
  return TYPE_COLORS[type || 'paper'] || '#6366f1'
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const CY_DEFAULT_STYLE: any[] = [
  {
    selector: 'node',
    style: {
      label: 'data(label)',
      'font-size': 9,
      'font-family': 'Inter, sans-serif',
      color: '#cbd5e1',
      'text-wrap': 'wrap',
      'text-max-width': '130px',
      'text-valign': 'bottom',
      'text-margin-y': 4,
      width: 'mapData(size, 0, 120, 14, 46)',
      height: 'mapData(size, 0, 120, 14, 46)',
      'background-color': 'data(color)',
      'border-width': 1.5,
      'border-color': '#ffffff22',
      'overlay-opacity': 0.12,
    },
  },
  {
    selector: 'node:selected',
    style: { 'border-color': '#fff', 'border-width': 2.5, 'overlay-opacity': 0.25 },
  },
  {
    selector: 'edge',
    style: {
      width: 1.2,
      'line-color': '#64748b55',
      'target-arrow-shape': 'triangle',
      'target-arrow-color': '#64748b55',
      'arrow-scale': 0.7,
      'curve-style': 'bezier',
      'opacity': 0.7,
    },
  },
  {
    selector: 'edge[relation = "compared_with"]',
    style: { 'line-style': 'dashed', 'line-color': '#fb923c66', 'target-arrow-color': '#fb923c66' },
  },
  {
    selector: 'edge[relation = "extends"]',
    style: { 'line-color': '#6366f166', 'target-arrow-color': '#6366f166' },
  },
  {
    selector: 'edge[relation = "evaluated_on"]',
    style: { 'line-color': '#fb923c66', 'target-arrow-color': '#fb923c66' },
  },
  {
    selector: 'edge[relation = "uses"]',
    style: { 'line-color': '#4ade8066', 'target-arrow-color': '#4ade8066' },
  },
  {
    selector: 'edge[relation = "authored_by"], edge[relation = "affiliated_with"], edge[relation = "based_on"]',
    style: { 'line-color': '#22d3ee55', 'target-arrow-color': '#22d3ee55' },
  },
  {
    selector: 'node[is_center = true]',
    style: {
      'border-color': '#22d3ee',
      'border-width': 3,
      'background-color': '#22d3ee',
      width: 52,
      height: 52,
    },
  },
]

export interface CytoscapeGraphProps {
  nodes: GraphNode[]
  edges: GraphEdge[]
  height?: number | string
  layout?: string
  onNodeClick?: (node: GraphNode) => void
}

export function CytoscapeGraph({ nodes, edges, height = 520, layout = 'cose', onNodeClick }: CytoscapeGraphProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const cyRef = useRef<cytoscape.Core | null>(null)

  // Init once
  useEffect(() => {
    if (!containerRef.current || cyRef.current) return
    const cy = cytoscape({
      container: containerRef.current,
      elements: [],
      style: CY_DEFAULT_STYLE,
      minZoom: 0.15,
      maxZoom: 3,
      wheelSensitivity: 0.25,
    })
    cyRef.current = cy
    return () => {
      cy.destroy()
      cyRef.current = null
    }
  }, [])

  // Sync data
  useEffect(() => {
    const cy = cyRef.current
    if (!cy) return
    cy.elements().remove()
    const maxCit = Math.max(1, ...nodes.map((n) => n.citations || 0))
    cy.add(
      nodes.map((n) => ({
        data: {
          id: String(n.id),
          label: n.label || String(n.id),
          size: Math.max(4, Math.sqrt((n.citations || 5) / maxCit) * 70),
          color: n.is_center ? '#22d3ee' : nodeColor(n.type),
          is_center: Boolean(n.is_center),
        },
      })),
    )
    cy.add(
      edges.map((e, i) => ({
        data: { id: `e${i}`, source: String(e.source), target: String(e.target), relation: e.relation || e.kind || 'cites' },
      })),
    )
    try {
      cy.layout({ name: layout, animate: true, animationDuration: 450, padding: 40, nodeRepulsion: () => 9000 } as unknown as cytoscape.LayoutOptions).run()
    } catch {
      cy.layout({ name: 'preset' }).run()
    }
  }, [nodes, edges, layout])

  useEffect(() => {
    const cy = cyRef.current
    if (!cy) return
    const handler = (evt: cytoscape.EventObject) => {
      const d = evt.target.data()
      onNodeClick?.({ id: d.id, label: d.label, type: d.type, citations: d.citations })
    }
    cy.on('tap', 'node', handler)
    return () => {
      cy.off('tap', 'node', handler)
    }
  }, [onNodeClick])

  return <div ref={containerRef} style={{ height, width: '100%' }} className="rounded-xl" />
}

/* ------------------------- React Flow pipeline ---------------------------- */
const RF_NODE_COLORS: Record<string, string> = {
  input: '#6366f1',
  process: '#22d3ee',
  store: '#a78bfa',
  ai: '#f472b6',
  output: '#4ade80',
}

export function PipelineFlow({ height = 420 }: { height?: number }) {
  const steps = [
    { id: '1', label: 'Query', type: 'input', desc: 'Natural language' },
    { id: '2', label: 'Hybrid Retrieval', type: 'process', desc: 'Vector + keyword fusion' },
    { id: '3', label: 'Chunking', type: 'process', desc: 'Sentence merge' },
    { id: '4', label: 'Embeddings', type: 'store', desc: 'MiniLM / TF-IDF' },
    { id: '5', label: 'Vector Store', type: 'store', desc: '10k papers indexed' },
    { id: '6', label: 'Rerank + Boost', type: 'process', desc: 'Citations boost' },
    { id: '7', label: 'Prompt Builder', type: 'ai', desc: 'Grounded context' },
    { id: '8', label: 'LLM', type: 'ai', desc: 'OpenAI / local template' },
    { id: '9', label: 'Citation Validation', type: 'process', desc: 'Every [n] verified' },
    { id: '10', label: 'Grounded Answer', type: 'output', desc: 'With sources' },
  ]
  const nodes: Node[] = steps.map((s, i) => ({
    id: s.id,
    position: { x: (i % 5) * 190, y: Math.floor(i / 5) * 170 },
    data: {
      label: (
        <div className="text-center">
          <div className="text-[11px] font-semibold text-ink">{s.label}</div>
          <div className="text-[9px] text-faint">{s.desc}</div>
        </div>
      ),
    },
    style: {
      background: `${RF_NODE_COLORS[s.type]}18`,
      border: `1px solid ${RF_NODE_COLORS[s.type]}55`,
      color: '#e2e8f0',
      borderRadius: '12px',
      padding: '8px 10px',
      width: 150,
    },
  }))
  const edges: Edge[] = steps.slice(0, -1).map((s, i) => ({
    id: `e${i}`,
    source: s.id,
    target: steps[i + 1].id,
    markerEnd: { type: MarkerType.ArrowClosed, color: '#64748b' },
    style: { stroke: '#64748b66' },
    animated: i % 2 === 0,
  }))
  return (
    <ReactFlow nodes={nodes} edges={edges} fitView proOptions={{ hideAttribution: true }} nodesDraggable style={{ background: 'transparent' }}>
      <Background color="#64748b22" gap={22} />
      <Controls />
    </ReactFlow>
  )
}

export function nodeLegend(): { type: string; color: string }[] {
  return Object.entries(TYPE_COLORS).map(([type, color]) => ({ type, color }))
}
