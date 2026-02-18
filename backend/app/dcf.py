import numpy as np
import pandas as pd
from typing import List, Dict
from .models import FinancialsInput, DCFAssumptions, ValuationResult

class DCFEngine:
    def __init__(self, financials: FinancialsInput, assumptions: DCFAssumptions):
        self.financials = financials
        self.assumptions = assumptions

    def calculate_dcf(self) -> ValuationResult:
        # 1. Project Future Financials
        last_revenue = self.financials.revenue_historical[-1]
        projected_revenues = []
        current_revenue = last_revenue
        
        for _ in range(self.assumptions.projection_years):
            current_revenue *= (1 + self.assumptions.revenue_growth_rate)
            projected_revenues.append(current_revenue)

        # 2. Calculate Free Cash Flow (FCF)
        # FCF = EBIT * (1 - Tax) + D&A - CapEx - Change in NWC
        # Simplified projection: all items driven by margin/revenue %
        
        fcf_projections = []
        discounted_fcfs = []
        
        for i, rev in enumerate(projected_revenues):
            ebit = rev * self.assumptions.ebit_margin
            nopat = ebit * (1 - self.assumptions.tax_rate)
            depreciation = rev * self.assumptions.depreciation_percent_revenue
            capex = rev * self.assumptions.capex_percent_revenue
            # For simplicity, assuming Change in NWC is a direct % of revenue (can be refined to Delta)
            # A more robust model would track Balance Sheet items year-over-year.
            # Here we assume a steady state "investment in NWC" required to support growth.
            change_in_nwc = rev * self.assumptions.nwc_percent_revenue 
            
            fcf = nopat + depreciation - capex - change_in_nwc
            fcf_projections.append(fcf)
            
            # Discounting
            discount_factor = (1 + self.assumptions.wacc) ** (i + 1)
            discounted_fcfs.append(fcf / discount_factor)

        # 3. Terminal Value (Gordon Growth Method)
        final_fcf = fcf_projections[-1]
        terminal_value = (final_fcf * (1 + self.assumptions.terminal_growth_rate)) / \
                         (self.assumptions.wacc - self.assumptions.terminal_growth_rate)
        
        pv_terminal_value = terminal_value / ((1 + self.assumptions.wacc) ** self.assumptions.projection_years)

        # 4. Enterprise Value
        sum_pv_fcf = sum(discounted_fcfs)
        enterprise_value = sum_pv_fcf + pv_terminal_value

        # 5. Equity Value
        # Equity Value = Enterprise Value - Debt + Cash
        equity_value = enterprise_value - self.financials.current_debt + self.financials.current_cash
        share_price = equity_value / self.financials.shares_outstanding

        # 6. Sensitivity Analysis (WACC vs Terminal Growth)
        sensitivity = self._generate_sensitivity_table(final_fcf)

        return ValuationResult(
            enterprise_value=round(enterprise_value, 2),
            equity_value=round(equity_value, 2),
            share_price=round(share_price, 2),
            implied_terminal_multiple=round(terminal_value / (projected_revenues[-1] * self.assumptions.ebit_margin), 1), # Implied EV/EBITDA
            free_cash_flows=[round(x, 2) for x in fcf_projections],
            discounted_cash_flows=[round(x, 2) for x in discounted_fcfs],
            terminal_value=round(terminal_value, 2),
            present_value_of_terminal_value=round(pv_terminal_value, 2),
            sensitivity_analysis=sensitivity
        )

    def _generate_sensitivity_table(self, final_fcf: float) -> Dict[str, Dict[str, float]]:
        """
        Generates a matrix of Share Prices based on varying WACC (+/- 2%) and Growth Rate (+/- 1%)
        """
        wacc_range = np.arange(self.assumptions.wacc - 0.02, self.assumptions.wacc + 0.021, 0.005) # Steps of 0.5%
        growth_range = np.arange(self.assumptions.terminal_growth_rate - 0.01, self.assumptions.terminal_growth_rate + 0.011, 0.0025) # Steps of 0.25%
        
        sensitivity_matrix = {}
        
        # We need to re-calculate Enterprise Value for each combination
        # Note: Changing WACC also changes the discount factors for the explicit period.
        # For a truly accurate sensitivity, we should re-run the full discounting.
        # However, often sensitivity just flexes Terminal Value.
        # Let's do it correctly and re-run the PV of FCFs loop for the WACC change.
        
        # Base PV of FCFs depends on WACC.
        
        for w in wacc_range:
            w_str = f"{w:.1%}"
            sensitivity_matrix[w_str] = {}
            
            # Recalculate PV of Explicit Period FCFs with new WACC
            pv_explicit = 0
            for i, fcf in enumerate(self._get_projected_fcfs()): # Helper to avoid re-calc logic duplication if refined
                 pv_explicit += fcf / ((1 + w) ** (i + 1))
            
            for g in growth_range:
                g_str = f"{g:.2%}"
                
                if w <= g: # Invalid financial state (denom <= 0)
                    sensitivity_matrix[w_str][g_str] = 0.0
                    continue

                tv = (final_fcf * (1 + g)) / (w - g)
                pv_tv = tv / ((1 + w) ** self.assumptions.projection_years)
                
                ev = pv_explicit + pv_tv
                eq_val = ev - self.financials.current_debt + self.financials.current_cash
                price = eq_val / self.financials.shares_outstanding
                
                sensitivity_matrix[w_str][g_str] = round(price, 2)
                
        return sensitivity_matrix

    def _get_projected_fcfs(self) -> List[float]:
        # Helper to regenerate the FCF stream (undiscounted)
        # This duplicates logic slightly but keeps the sensitivity loop cleaner.
        # In a strict refactor, we would separate Projection from Discounting.
        last_revenue = self.financials.revenue_historical[-1]
        current_revenue = last_revenue
        fcfs = []
        for _ in range(self.assumptions.projection_years):
            current_revenue *= (1 + self.assumptions.revenue_growth_rate)
            ebit = current_revenue * self.assumptions.ebit_margin
            nopat = ebit * (1 - self.assumptions.tax_rate)
            depreciation = current_revenue * self.assumptions.depreciation_percent_revenue
            capex = current_revenue * self.assumptions.capex_percent_revenue
            change_in_nwc = current_revenue * self.assumptions.nwc_percent_revenue
            fcfs.append(nopat + depreciation - capex - change_in_nwc)
        return fcfs
