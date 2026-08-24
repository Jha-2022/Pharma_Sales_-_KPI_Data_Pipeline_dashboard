export default function Filters({ options, filters, onChange }) {
  return (
    <aside className="filters-sidebar">
      <h3>Filters</h3>

      <label>
        Region
        <select
          value={filters.region}
          onChange={(e) => onChange({ ...filters, region: e.target.value })}
        >
          <option value="">All Regions</option>
          {options.regions?.map((r) => (
            <option key={r} value={r}>{r}</option>
          ))}
        </select>
      </label>

      <label>
        Category
        <select
          value={filters.category}
          onChange={(e) => onChange({ ...filters, category: e.target.value })}
        >
          <option value="">All Categories</option>
          {options.categories?.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </label>

      <label>
        Start Date
        <input
          type="date"
          value={filters.startDate}
          min={options.dateRange?.min}
          max={options.dateRange?.max}
          onChange={(e) => onChange({ ...filters, startDate: e.target.value })}
        />
      </label>

      <label>
        End Date
        <input
          type="date"
          value={filters.endDate}
          min={options.dateRange?.min}
          max={options.dateRange?.max}
          onChange={(e) => onChange({ ...filters, endDate: e.target.value })}
        />
      </label>

      <button
        type="button"
        className="reset-btn"
        onClick={() => onChange({ region: '', category: '', startDate: '', endDate: '' })}
      >
        Reset Filters
      </button>
    </aside>
  )
}
