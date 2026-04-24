import { useEffect, useState } from 'react'
import { CircleAlert, Sigma } from 'lucide-react'
import { EXPERIMENT_ID, getJson, toPct } from '../api'
import type { MetricsResponse } from '../api'

export function StatisticalTestsPage() {
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let alive = true

    async function load() {
      setLoading(true)
      setError(null)
      try {
        const data = await getJson<MetricsResponse>(`/experiments/${EXPERIMENT_ID}/metrics`)
        if (alive) {
          setMetrics(data)
        }
      } catch (err) {
        if (alive) {
          setError(err instanceof Error ? err.message : 'Unable to load statistical test data.')
        }
      } finally {
        if (alive) {
          setLoading(false)
        }
      }
    }

    load()
    return () => {
      alive = false
    }
  }, [])

  if (loading) return <section className="panel center">Loading statistical tests...</section>

  if (error) {
    return (
      <section className="panel error-panel">
        <CircleAlert size={18} />
        <div>
          <strong>Statistical analysis unavailable</strong>
          <p>{error}</p>
        </div>
      </section>
    )
  }

  return (
    <section className="panel">
      <div className="panel-head">
        <h3>Statistical Test Results</h3>
        <span className="tag">
          <Sigma size={14} />
          Z-test
        </span>
      </div>

      <div className="decision-grid">
        <div>
          <span className="metric-label">Control Conversion Rate</span>
          <strong>{toPct(metrics?.metrics.summary.conversion_rate_a ?? 0)}</strong>
        </div>
        <div>
          <span className="metric-label">Treatment Conversion Rate</span>
          <strong>{toPct(metrics?.metrics.summary.conversion_rate_b ?? 0)}</strong>
        </div>
        <div>
          <span className="metric-label">Lift</span>
          <strong>{toPct(metrics?.metrics.summary.lift ?? 0)}</strong>
        </div>
        <div>
          <span className="metric-label">p-value</span>
          <strong>{metrics?.statistical_test.p_value.toFixed(6)}</strong>
        </div>
        <div>
          <span className="metric-label">z-score</span>
          <strong>{metrics?.statistical_test.z_score.toFixed(4)}</strong>
        </div>
        <div>
          <span className="metric-label">95% CI Lower</span>
          <strong>{toPct(metrics?.statistical_test.ci_lower ?? 0)}</strong>
        </div>
        <div>
          <span className="metric-label">95% CI Upper</span>
          <strong>{toPct(metrics?.statistical_test.ci_upper ?? 0)}</strong>
        </div>
        <div>
          <span className="metric-label">Decision</span>
          <span className={`status ${metrics?.statistical_test.is_significant ? 'success' : 'warning'}`}>
            {metrics?.statistical_test.is_significant ? 'Statistically Significant' : 'Not Significant'}
          </span>
        </div>
      </div>

      <div className="panel subtle" style={{ marginTop: '14px' }}>
        <strong>Recommendation</strong>
        <p>{metrics?.decision}</p>
      </div>
    </section>
  )
}
