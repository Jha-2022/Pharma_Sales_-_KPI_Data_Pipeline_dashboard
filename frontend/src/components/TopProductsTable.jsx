import { formatCurrency, formatNumber } from '../api'

export default function TopProductsTable({ data }) {
  return (
    <div className="table-panel">
      <h3>Top Products by Revenue</h3>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Product</th>
              <th>Category</th>
              <th>Revenue</th>
              <th>Units</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, i) => (
              <tr key={row.product_name}>
                <td>{i + 1}</td>
                <td>{row.product_name}</td>
                <td>{row.category}</td>
                <td>{formatCurrency(row.total_revenue)}</td>
                <td>{formatNumber(row.total_units)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
