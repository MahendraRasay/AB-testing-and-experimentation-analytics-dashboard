import { useEffect, useState } from 'react'
import { CircleAlert, FlaskConical } from 'lucide-react'
import { getJson, toPct } from '../api'
import type { ExperimentsResponse } from '../api'

export function ExperimentsPage() {
  const [rows, setRows] = useState<ExperimentsResponse['experiments']>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let alive = true

    async function load() {
      setLoading(true)
      setError(null)
      try {
        const data = await getJson<ExperimentsResponse>('/experiments')
        if (alive) {
          setRows(data.experiments ?? [])
        }
      } catch (err) {
        if (alive) {
          setError(err instanceof Error ? err.message : 'Unable to load experiments.')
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

  if (loading) return <section className="panel center">Loading experiments...</section>

  if (error) {
    return (
      <section className="panel error-panel">
        <CircleAlert size={18} />
        <div>
          <strong>Experiments unavailable</strong>
          <p>{error}</p>
        </div>
      </section>
    )
  }

  return (
    <section className="panel">
      <div className="panel-head">
        <h3>Experiments Registry</h3>
        <span className="tag">
          <FlaskConical size={14} />
          {rows.length} total
        </span>
      </div>

      {rows.length === 0 ? (
        <p className="empty-note">No experiments found. Create one through the backend API.</p>
      ) : (
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Status</th>
                <th>Split A</th>
                <th>Split B</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((exp) => (
                <tr key={exp.experiment_id}>
                  <td>{exp.experiment_id}</td>
                  <td>{exp.name}</td>
                  <td>
                    <span className={`status ${exp.status === 'active' ? 'success' : 'neutral'}`}>{exp.status}</span>
                  </td>
                  <td>{toPct(exp.split_ratio_a)}</td>
                  <td>{toPct(exp.split_ratio_b)}</td>
                  <td>{new Date(exp.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
