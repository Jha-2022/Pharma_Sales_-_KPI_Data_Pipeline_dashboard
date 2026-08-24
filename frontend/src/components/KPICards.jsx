import { formatCurrency, formatNumber } from '../api'

export default function KPICards({ summary }) {
  const cards = [
    { label: 'Total Revenue', value: formatCurrency(summary?.total_revenue) },
    { label: 'Total Units', value: formatNumber(summary?.total_units) },
    { label: 'Transactions', value: formatNumber(summary?.num_transactions) },
    { label: 'Regions', value: formatNumber(summary?.num_regions) },
  ]

  return (
    <div className="kpi-grid">
      {cards.map((card) => (
        <div key={card.label} className="kpi-card">
          <span className="kpi-label">{card.label}</span>
          <span className="kpi-value">{card.value}</span>
        </div>
      ))}
    </div>
  )
}
