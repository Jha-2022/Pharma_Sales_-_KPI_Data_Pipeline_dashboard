import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'

const REGION_COLORS = {
  North: '#2563eb',
  South: '#10b981',
  East: '#f59e0b',
  West: '#ef4444',
  Central: '#8b5cf6',
}

function buildChartData(rows) {
  const periods = new Map()

  rows.forEach((row) => {
    const key = `Q${row.quarter} ${String(row.year).slice(2)}`
    if (!periods.has(key)) {
      periods.set(key, { period: key, sortKey: row.year * 10 + row.quarter })
    }
    periods.get(key)[row.region] = row.revenue
  })

  return Array.from(periods.values()).sort((a, b) => a.sortKey - b.sortKey)
}

export default function QoQGrowthChart({ data }) {
  const chartData = buildChartData(data)
  const regions = [...new Set(data.map((r) => r.region))]

  return (
    <div className="chart-panel chart-panel-wide">
      <h3>QoQ Revenue Growth by Region</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip />
          <Legend />
          {regions.map((region) => (
            <Line
              key={region}
              type="monotone"
              dataKey={region}
              stroke={REGION_COLORS[region] || '#64748b'}
              strokeWidth={2}
              dot={{ r: 3 }}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
