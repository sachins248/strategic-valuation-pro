"use client"

import { useState, useEffect } from "react"
import { ValuationChart } from "@/components/valuation-chart"
import { SensitivityTable } from "@/components/sensitivity-table"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

// Types matching backend models
interface FinancialsInput {
  revenue_historical: number[]
  ebitda_historical: number[]
  ebit_historical: number[]
  current_debt: number
  current_cash: number
  shares_outstanding: number
}

interface DCFAssumptions {
  projection_years: number
  revenue_growth_rate: number
  ebit_margin: number
  tax_rate: number
  wacc: number
  terminal_growth_rate: number
  capex_percent_revenue: number
  nwc_percent_revenue: number
  depreciation_percent_revenue: number
}

interface ValuationResult {
  enterprise_value: number
  equity_value: number
  share_price: number
  implied_terminal_multiple: number
  free_cash_flows: number[]
  discounted_cash_flows: number[]
  terminal_value: number
  present_value_of_terminal_value: number
  sensitivity_analysis: Record<string, Record<string, number>>
}

// Initial Data
const INITIAL_FINANCIALS: FinancialsInput = {
  revenue_historical: [1000, 1100, 1200, 1350, 1500],
  ebitda_historical: [200, 220, 250, 280, 320],
  ebit_historical: [150, 165, 190, 210, 240],
  current_debt: 500,
  current_cash: 200,
  shares_outstanding: 50,
}

const INITIAL_ASSUMPTIONS: DCFAssumptions = {
  projection_years: 5,
  revenue_growth_rate: 0.05,
  ebit_margin: 0.20,
  tax_rate: 0.21,
  wacc: 0.10,
  terminal_growth_rate: 0.03,
  capex_percent_revenue: 0.04,
  nwc_percent_revenue: 0.02,
  depreciation_percent_revenue: 0.03,
}

export default function Dashboard() {
  const [financials] = useState<FinancialsInput>(INITIAL_FINANCIALS)
  const [assumptions, setAssumptions] = useState<DCFAssumptions>(INITIAL_ASSUMPTIONS)
  const [valuation, setValuation] = useState<ValuationResult | null>(null)
  const [loading, setLoading] = useState(false)

  // Fetch Valuation
  useEffect(() => {
    const fetchValuation = async () => {
      setLoading(true)
      try {
        const res = await fetch("http://localhost:8000/api/dcf", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ financials, assumptions }),
        })
        const data = await res.json()
        setValuation(data)
      } catch (err) {
        console.error("Failed to fetch valuation:", err)
      } finally {
        setLoading(false)
      }
    }
    fetchValuation()
  }, [assumptions, financials]) // Re - fetch when assumptions change

  const formatPercent = (val: number) => `${(val * 100).toFixed(1)}%`
  const handleAssumptionChange = (key: keyof DCFAssumptions, value: number) => {
    setAssumptions(prev => ({ ...prev, [key]: value }))
  }

  return (
    <div className="min-h-screen bg-background p-8 font-sans">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Strategic Valuation Pro</h1>
        <p className="text-muted-foreground">Equity Valuation & Strategic Advisory Analysis - Jan 2026</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
        {/* Sidebar: Assumptions */}
        <div className="col-span-1 md:col-span-3 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Key Assumptions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Revenue Growth: {formatPercent(assumptions.revenue_growth_rate)}</label>
                <input
                  type="range" min="0" max="0.30" step="0.01"
                  value={assumptions.revenue_growth_rate}
                  onChange={(e) => handleAssumptionChange("revenue_growth_rate", parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">EBIT Margin: {formatPercent(assumptions.ebit_margin)}</label>
                <input
                  type="range" min="0" max="0.50" step="0.01"
                  value={assumptions.ebit_margin}
                  onChange={(e) => handleAssumptionChange("ebit_margin", parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">WACC: {formatPercent(assumptions.wacc)}</label>
                <input
                  type="range" min="0.05" max="0.20" step="0.005"
                  value={assumptions.wacc}
                  onChange={(e) => handleAssumptionChange("wacc", parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Teminal Growth: {formatPercent(assumptions.terminal_growth_rate)}</label>
                <input
                  type="range" min="0.01" max="0.06" step="0.005"
                  value={assumptions.terminal_growth_rate}
                  onChange={(e) => handleAssumptionChange("terminal_growth_rate", parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Financial Summary</CardTitle></CardHeader>
            <CardContent>
              <div className="text-sm space-y-2">
                <div className="flex justify-between"><span>Revenue (LTM):</span><span>${INITIAL_FINANCIALS.revenue_historical[4]}M</span></div>
                <div className="flex justify-between"><span>EBITDA (LTM):</span><span>${INITIAL_FINANCIALS.ebitda_historical[4]}M</span></div>
                <div className="flex justify-between"><span>Cash:</span><span>${INITIAL_FINANCIALS.current_cash}M</span></div>
                <div className="flex justify-between"><span>Debt:</span><span>${INITIAL_FINANCIALS.current_debt}M</span></div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <div className="col-span-1 md:col-span-9 space-y-6">
          {/* Executive Summary Cards */}
          <div className="grid grid-cols-3 gap-4">
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Implied Share Price</CardTitle></CardHeader>
              <CardContent><div className="text-3xl font-bold">${valuation?.share_price.toFixed(2) ?? "..."}</div></CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Enterprise Value</CardTitle></CardHeader>
              <CardContent><div className="text-3xl font-bold">${(valuation?.enterprise_value ?? 0).toLocaleString()}M</div></CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Equity Value</CardTitle></CardHeader>
              <CardContent><div className="text-3xl font-bold">${(valuation?.equity_value ?? 0).toLocaleString()}M</div></CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-2 gap-6">
            {valuation && (
              <>
                <ValuationChart
                  data={valuation.free_cash_flows.map((v, i) => ({ name: `Year ${i + 1}`, value: v }))}
                  title="Free Cash Flow Projections"
                />
                <SensitivityTable
                  data={valuation.sensitivity_analysis}
                  currentPrice={valuation.share_price}
                />
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
