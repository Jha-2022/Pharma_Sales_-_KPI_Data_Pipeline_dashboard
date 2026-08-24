import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import KPICards from './components/KPICards'
import RevenueByRegionChart from './components/RevenueByRegionChart'
import RxOtcPieChart from './components/RxOtcPieChart'
import QoQGrowthChart from './components/QoQGrowthChart'
import TopProductsTable from './components/TopProductsTable'
import PharmacyRankingTable from './components/PharmacyRankingTable'
import Filters from './components/Filters'
import './App.css'

const EMPTY_FILTERS = { region: '', category: '', startDate: '', endDate: '' }

export default function App() {
  const [filterOptions, setFilterOptions] = useState({ regions: [], categories: [], dateRange: {} })
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [summary, setSummary] = useState(null)
  const [revenueByRegion, setRevenueByRegion] = useState([])
  const [rxOtcSplit, setRxOtcSplit] = useState([])
  const [qoqGrowth, setQoqGrowth] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [pharmacyPerformance, setPharmacyPerformance] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadDashboard = useCallback(async (activeFilters) => {
    setLoading(true)
    setError(null)
    try {
      const [
        summaryData,
        regionData,
        rxOtcData,
        qoqData,
        productsData,
        pharmacyData,
      ] = await Promise.all([
        api.summary(activeFilters),
        api.revenueByRegion(activeFilters),
        api.rxOtcSplit(activeFilters),
        api.qoqGrowth(activeFilters),
        api.topProducts(activeFilters),
        api.pharmacyPerformance(activeFilters),
      ])

      setSummary(summaryData)
      setRevenueByRegion(regionData)
      setRxOtcSplit(rxOtcData)
      setQoqGrowth(qoqData)
      setTopProducts(productsData)
      setPharmacyPerformance(pharmacyData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    api.filters()
      .then(setFilterOptions)
      .catch((err) => setError(err.message))
  }, [])

  useEffect(() => {
    loadDashboard(filters)
  }, [filters, loadDashboard])

  return (
    <div className="app">
      <header className="dashboard-header">
        <h1>💊 Pharma Sales &amp; KPI Dashboard</h1>
        <p className="subtitle">Read-only view of the pharma_dw.db warehouse</p>
      </header>

      <div className="dashboard-layout">
        <Filters options={filterOptions} filters={filters} onChange={setFilters} />

        <main className="dashboard-main">
          {error && (
            <div className="error-banner">
              {error}
              <span className="error-hint">
                Make sure the backend API is running: <code>uvicorn api.main:app --reload</code>
              </span>
            </div>
          )}

          {loading ? (
            <div className="loading">Loading dashboard data…</div>
          ) : (
            <>
              <KPICards summary={summary} />

              <div className="chart-row">
                <RevenueByRegionChart data={revenueByRegion} />
                <RxOtcPieChart data={rxOtcSplit} />
              </div>

              <QoQGrowthChart data={qoqGrowth} />

              <div className="table-row">
                <TopProductsTable data={topProducts} />
                <PharmacyRankingTable data={pharmacyPerformance} />
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  )
}
