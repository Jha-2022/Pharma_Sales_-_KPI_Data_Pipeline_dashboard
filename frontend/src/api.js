const API_BASE = '/api'

function buildQuery(filters = {}) {
  const params = new URLSearchParams()
  if (filters.region) params.set('region', filters.region)
  if (filters.category) params.set('category', filters.category)
  if (filters.startDate) params.set('start_date', filters.startDate)
  if (filters.endDate) params.set('end_date', filters.endDate)
  const qs = params.toString()
  return qs ? `?${qs}` : ''
}

async function fetchJson(path, filters = {}) {
  const res = await fetch(`${API_BASE}${path}${buildQuery(filters)}`)
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Request failed: ${res.status}`)
  }
  return res.json()
}

export const api = {
  health: () => fetchJson('/health'),
  filters: () => fetchJson('/filters'),
  summary: (filters) => fetchJson('/summary', filters),
  revenueByRegion: (filters) => fetchJson('/revenue-by-region', filters),
  rxOtcSplit: (filters) => fetchJson('/rx-otc-split', filters),
  qoqGrowth: (filters) => fetchJson('/qoq-growth', filters),
  topProducts: (filters) => fetchJson('/top-products', filters),
  pharmacyPerformance: (filters) => fetchJson('/pharmacy-performance', filters),
}

export function formatCurrency(value) {
  if (value == null) return '₹0'
  if (value >= 100000) return `₹${(value / 100000).toFixed(1)}L`
  if (value >= 1000) return `₹${(value / 1000).toFixed(1)}K`
  return `₹${Math.round(value).toLocaleString('en-IN')}`
}

export function formatNumber(value) {
  if (value == null) return '0'
  return Number(value).toLocaleString('en-IN')
}
