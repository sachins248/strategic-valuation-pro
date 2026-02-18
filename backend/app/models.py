from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class FinancialsInput(BaseModel):
    revenue_historical: List[float] = Field(..., description="Last 3-5 years of revenue")
    ebitda_historical: List[float] = Field(..., description="Last 3-5 years of EBITDA")
    ebit_historical: List[float] = Field(..., description="Last 3-5 years of EBIT")
    current_debt: float = Field(..., description="Total Debt")
    current_cash: float = Field(..., description="Total Cash & Equivalents")
    shares_outstanding: float = Field(..., description="Number of shares in millions")

class DCFAssumptions(BaseModel):
    projection_years: int = Field(5, description="Number of years to project")
    revenue_growth_rate: float = Field(0.05, description="Annual revenue growth rate (decimal)")
    ebit_margin: float = Field(0.20, description="Target Operating Margin (decimal)")
    tax_rate: float = Field(0.21, description="Corporate Tax Rate (decimal)")
    wacc: float = Field(0.10, description="Weighted Average Cost of Capital (decimal)")
    terminal_growth_rate: float = Field(0.03, description="Terminal Growth Rate (decimal)")
    capex_percent_revenue: float = Field(0.04, description="CapEx as % of Revenue")
    nwc_percent_revenue: float = Field(0.02, description="Net Working Capital as % of Revenue")
    depreciation_percent_revenue: float = Field(0.03, description="D&A as % of Revenue")

class ValuationResult(BaseModel):
    enterprise_value: float
    equity_value: float
    share_price: float
    implied_terminal_multiple: float
    free_cash_flows: List[float]
    discounted_cash_flows: List[float]
    terminal_value: float
    present_value_of_terminal_value: float
    sensitivity_analysis: Dict[str, Dict[str, float]] # WACC vs Growth Rate mapping

class CompsInput(BaseModel):
    ticker: str
    peers: List[str]

class CompsResult(BaseModel):
    target_stats: Dict[str, float]
    peer_stats: List[Dict[str, float]]
    valuation_range: Dict[str, float] # Low/High based on multiples
