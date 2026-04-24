export type VariantSummary = {
  conversion_rate_a: number
  conversion_rate_b: number
  lift: number
}

export type VariantBlock = {
  visitors: number
  conversions: number
  conversion_rate: number
}

export type MetricsResponse = {
  experiment_id: string
  metrics: {
    A: VariantBlock
    B: VariantBlock
    summary: VariantSummary
  }
  statistical_test: {
    z_score: number
    p_value: number
    ci_lower: number
    ci_upper: number
    is_significant: boolean
  }
  decision: string
}

export type TimelinePoint = {
  date: string
  variant: 'A' | 'B'
  conversion_rate: number
}

export type TimelineResponse = {
  trend: TimelinePoint[]
}

export type SegmentRow = {
  device?: string
  country?: string
  user_type?: string
  conversion_a: number
  conversion_b: number
  lift: number
}

export type SegmentsResponse = {
  rows: SegmentRow[]
}

export type Experiment = {
  experiment_id: string
  name: string
  description: string
  status: string
  split_ratio_a: number
  split_ratio_b: number
  created_at: string
}

export type ExperimentsResponse = {
  experiments: Experiment[]
  count: number
}

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'
export const EXPERIMENT_ID = 'checkout_button_color_test'

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`)
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`)
  }
  return (await response.json()) as T
}

export const toPct = (value: number) => `${(value * 100).toFixed(2)}%`

export function formatKpi(value: number): string {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`
  if (value >= 1_000) return `${(value / 1_000).toFixed(1)}K`
  return `${value}`
}
