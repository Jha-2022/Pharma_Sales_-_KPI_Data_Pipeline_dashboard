import { formatCurrency, formatNumber } from '../api'

export default function PharmacyRankingTable({ data }) {
  return (
    <div className="table-panel">
      <h3>Pharmacy Performance Ranking</h3>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Rank</th>
              <th>Pharmacy</th>
              <th>Region</th>
              <th>Revenue</th>
              <th>Transactions</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row) => (
              <tr key={row.pharmacy_id}>
                <td>{row.revenue_rank}</td>
                <td>{row.pharmacy_id}</td>
                <td>{row.region}</td>
                <td>{formatCurrency(row.total_revenue)}</td>
                <td>{formatNumber(row.num_transactions)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
