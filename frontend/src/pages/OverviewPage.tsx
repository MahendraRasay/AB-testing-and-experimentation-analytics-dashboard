import { useEffect, useMemo, useState } from 'react'
import {
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  ChartSpline,
  CircleAlert,
  ShoppingCart,
  Target,
  Users,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  EXPERIMENT_ID,
  formatKpi,
  getJson,
  toPct,
} from '../api'
import type { MetricsResponse, SegmentsResponse, TimelineResponse } from '../api'

type TimelineChartPoint = {
  date: string
  conversion_rate_a: number
  conversion_rate_b: number
}

export function OverviewPage() {
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null)
  const [timeline, setTimeline] = useState<TimelineChartPoint[]>([])
  const [segments, setSegments] = useState<SegmentsResponse['rows']>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let alive = true

    async function loadDashboard() {
      setLoading(true)
      setError(null)
      try {
        const [metricsJson, timelineJson, segmentsJson] = await Promise.all([
          getJson<MetricsResponse>(`/experiments/${EXPERIMENT_ID}/metrics`),
          getJson<TimelineResponse>(`/experiments/${EXPERIMENT_ID}/timeline`),
          getJson<SegmentsResponse>(`/experiments/${EXPERIMENT_ID}/segments?segment_by=device`),
        ])

        const timelineMap = new Map<string, TimelineChartPoint>()
        for (const row of timelineJson.trend ?? []) {
          const existing = timelineMap.get(row.date) ?? {
            date: row.date,
            conversion_rate_a: 0,
            conversion_rate_b: 0,
          }
          if (row.variant === 'A') {
            existing.conversion_rate_a = row.conversion_rate
          } else if (row.variant === 'B') {
            existing.conversion_rate_b = row.conversion_rate
          }
          timelineMap.set(row.date, existing)
        }

        const normalizedTimeline = Array.from(timelineMap.values()).sort((a, b) =>
          a.date.localeCompare(b.date),
        )

        if (alive) {
          setMetrics(metricsJson)
          setTimeline(normalizedTimeline)
          setSegments(segmentsJson.rows ?? [])
        }
      } catch (err) {
        if (alive) {
          setError(err instanceof Error ? err.message : 'Unable to fetch dashboard data.')
        }
      } finally {
        if (alive) {
          setLoading(false)
        }
      }
    }

    loadDashboard()
    return () => {
      alive = false
    }
  }, [])

  const kpis = useMemo(() => {
    if (!metrics) {
      return {
        visitors: 0,
        conversions: 0,
        controlRate: 0,
        treatmentRate: 0,
        lift: 0,
      }
    }

    return {
      visitors: metrics.metrics.A.visitors + metrics.metrics.B.visitors,
      conversions: metrics.metrics.A.conversions + metrics.metrics.B.conversions,
      controlRate: metrics.metrics.A.conversion_rate,
      treatmentRate: metrics.metrics.B.conversion_rate,
      lift: metrics.metrics.summary.lift,
    }
  }, [metrics])

  const segmentChartData = segments.slice(0, 6).map((row) => ({
    segment: row.device ?? row.country ?? row.user_type ?? 'Unknown',
    control: Number((row.conversion_a * 100).toFixed(2)),
    treatment: Number((row.conversion_b * 100).toFixed(2)),
  }))

  if (loading) {
    return <section className="panel center">Loading dashboard...</section>
  }

  if (error) {
    return (
      <section className="panel error-panel">
        <CircleAlert size={18} />
        <div>
          <strong>Data connection issue</strong>
          <p>{error}</p>
        </div>
      </section>
    )
  }

  return (
    <>
      <section className="kpi-grid">
        <article className="kpi-card">
          <span className="kpi-label">Total Visitors</span>
          <div className="kpi-value">{formatKpi(kpis.visitors)}</div>
          <div className="kpi-trend positive">
            <Users size={16} />
            Active sample size
          </div>
        </article>

        <article className="kpi-card">
          <span className="kpi-label">Total Conversions</span>
          <div className="kpi-value">{formatKpi(kpis.conversions)}</div>
          <div className="kpi-trend positive">
            <ShoppingCart size={16} />
            Conversion events
          </div>
        </article>

        <article className="kpi-card">
          <span className="kpi-label">Control vs Treatment</span>
          <div className="kpi-value dual">
            <span>{toPct(kpis.controlRate)}</span>
            <span className="divider" />
            <span>{toPct(kpis.treatmentRate)}</span>
          </div>
          <div className="kpi-trend neutral">
            <Target size={16} />
            A/B conversion rate
          </div>
        </article>

        <article className="kpi-card">
          <span className="kpi-label">Lift</span>
          <div className="kpi-value">{toPct(kpis.lift)}</div>
          <div className={`kpi-trend ${kpis.lift >= 0 ? 'positive' : 'negative'}`}>
            {kpis.lift >= 0 ? <ArrowUpRight size={16} /> : <ArrowDownRight size={16} />}
            Relative uplift B vs A
          </div>
        </article>
      </section>

      <section className="charts-grid">
        <article className="panel">
          <div className="panel-head">
            <h3>Conversion Trend</h3>
            <span className="tag">
              <ChartSpline size={14} />
              Daily
            </span>
          </div>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={timeline}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e6e8f0" />
              <XAxis dataKey="date" tick={{ fill: '#6b7280', fontSize: 12 }} />
              <YAxis tick={{ fill: '#6b7280', fontSize: 12 }} />
              <Tooltip />
              <Line type="monotone" dataKey="conversion_rate_a" stroke="#0ea5e9" strokeWidth={2.2} name="Control A" />
              <Line type="monotone" dataKey="conversion_rate_b" stroke="#22c55e" strokeWidth={2.2} name="Treatment B" />
            </LineChart>
          </ResponsiveContainer>
        </article>

        <article className="panel">
          <div className="panel-head">
            <h3>Segment Comparison</h3>
            <span className="tag">
              <BarChart3 size={14} />
              Device
            </span>
          </div>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={segmentChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e6e8f0" />
              <XAxis dataKey="segment" tick={{ fill: '#6b7280', fontSize: 12 }} />
              <YAxis tick={{ fill: '#6b7280', fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="control" fill="#0ea5e9" name="Control A %" radius={[6, 6, 0, 0]} />
              <Bar dataKey="treatment" fill="#22c55e" name="Treatment B %" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </article>
      </section>

      <section className="panel decision-panel">
        <div className="panel-head">
          <h3>Statistical Decision</h3>
          <span className={`status ${metrics?.statistical_test.is_significant ? 'success' : 'warning'}`}>
            {metrics?.statistical_test.is_significant ? 'Significant' : 'Insufficient Evidence'}
          </span>
        </div>

        <div className="decision-grid">
          <div>
            <span className="metric-label">p-value</span>
            <strong>{metrics?.statistical_test.p_value.toFixed(6)}</strong>
          </div>
          <div>
            <span className="metric-label">z-score</span>
            <strong>{metrics?.statistical_test.z_score.toFixed(4)}</strong>
          </div>
          <div>
            <span className="metric-label">95% CI (B-A)</span>
            <strong>
              {toPct(metrics?.statistical_test.ci_lower ?? 0)} to {toPct(metrics?.statistical_test.ci_upper ?? 0)}
            </strong>
          </div>
          <div>
            <span className="metric-label">Recommendation</span>
            <strong>{metrics?.decision}</strong>
          </div>
        </div>
      </section>
    </>
  )
}
