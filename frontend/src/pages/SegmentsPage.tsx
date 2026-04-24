import { useEffect, useMemo, useState } from 'react'
import { CircleAlert, Filter } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { EXPERIMENT_ID, getJson } from '../api'
import type { SegmentsResponse } from '../api'

export function SegmentsPage() {
  const [segmentBy, setSegmentBy] = useState<'device' | 'country' | 'user_type'>('device')
  const [rows, setRows] = useState<SegmentsResponse['rows']>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let alive = true

    async function load() {
      setLoading(true)
      setError(null)
      try {
        const data = await getJson<SegmentsResponse>(
          `/experiments/${EXPERIMENT_ID}/segments?segment_by=${segmentBy}`,
        )
        if (alive) {
          setRows(data.rows ?? [])
        }
      } catch (err) {
        if (alive) {
          setError(err instanceof Error ? err.message : 'Unable to load segment data.')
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
  }, [segmentBy])

  const chartData = useMemo(
    () =>
      rows.map((row) => ({
        segment: row.device ?? row.country ?? row.user_type ?? 'Unknown',
        control: Number((row.conversion_a * 100).toFixed(2)),
        treatment: Number((row.conversion_b * 100).toFixed(2)),
      })),
    [rows],
  )

  if (loading) return <section className="panel center">Loading segment analysis...</section>

  if (error) {
    return (
      <section className="panel error-panel">
        <CircleAlert size={18} />
        <div>
          <strong>Segment analysis unavailable</strong>
          <p>{error}</p>
        </div>
      </section>
    )
  }

  return (
    <section className="panel">
      <div className="panel-head">
        <h3>Segment Performance</h3>
        <span className="tag">
          <Filter size={14} />
          {segmentBy}
        </span>
      </div>

      <div className="toolbar">
        <button
          className={`nav-item compact ${segmentBy === 'device' ? 'active' : ''}`}
          onClick={() => setSegmentBy('device')}
        >
          Device
        </button>
        <button
          className={`nav-item compact ${segmentBy === 'country' ? 'active' : ''}`}
          onClick={() => setSegmentBy('country')}
        >
          Country
        </button>
        <button
          className={`nav-item compact ${segmentBy === 'user_type' ? 'active' : ''}`}
          onClick={() => setSegmentBy('user_type')}
        >
          User Type
        </button>
      </div>

      <ResponsiveContainer width="100%" height={360}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e6e8f0" />
          <XAxis dataKey="segment" tick={{ fill: '#6b7280', fontSize: 12 }} />
          <YAxis tick={{ fill: '#6b7280', fontSize: 12 }} />
          <Tooltip />
          <Bar dataKey="control" fill="#0ea5e9" name="Control A %" radius={[6, 6, 0, 0]} />
          <Bar dataKey="treatment" fill="#22c55e" name="Treatment B %" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </section>
  )
}
