import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { formatCurrency } from '../api'

const COLORS = ['#2563eb', '#10b981']

function label(flag) {
  return flag === 'Y' ? 'Prescription (Rx)' : 'OTC'
}

export default function RxOtcPieChart({ data }) {
  const chartData = data.map((row) => ({
    name: label(row.prescription_flag),
    value: row.total_revenue,
    units: row.total_units,
  }))

  const total = chartData.reduce((sum, d) => sum + d.value, 0)

  return (
    <div className="chart-panel">
      <h3>Rx vs OTC Split</h3>
      <ResponsiveContainer width="100%" height={280}>
        <PieChart>
          <Pie
            data={chartData}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            innerRadius={55}
            outerRadius={90}
            paddingAngle={3}
            label={({ name, percent }) => `${name.split(' ')[0]} ${(percent * 100).toFixed(0)}%`}
          >
            {chartData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip formatter={(v) => formatCurrency(v)} />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
      <p className="chart-footnote">
        Total: {formatCurrency(total)} across {chartData.length} segments
      </p>
    </div>
  )
}
