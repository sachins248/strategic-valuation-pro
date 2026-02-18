import pytest
from app.models import FinancialsInput, DCFAssumptions
from app.dcf import DCFEngine

@pytest.fixture
def sample_data():
    financials = FinancialsInput(
        revenue_historical=[100, 110, 120],
        ebitda_historical=[20, 22, 24],
        ebit_historical=[15, 16, 18],
        current_debt=50,
        current_cash=10,
        shares_outstanding=10
    )
    assumptions = DCFAssumptions(
        projection_years=5,
        revenue_growth_rate=0.10,
        ebit_margin=0.20,
        tax_rate=0.25,
        wacc=0.10,
        terminal_growth_rate=0.03,
        capex_percent_revenue=0.05,
        nwc_percent_revenue=0.02,
        depreciation_percent_revenue=0.04
    )
    return financials, assumptions

def test_dcf_calculation_structure(sample_data):
    financials, assumptions = sample_data
    engine = DCFEngine(financials, assumptions)
    result = engine.calculate_dcf()
    
    assert result.enterprise_value > 0
    assert result.equity_value == pytest.approx(result.enterprise_value - 50 + 10, 0.01)
    assert result.share_price == pytest.approx(result.equity_value / 10, 0.01)
    assert len(result.free_cash_flows) == 5

def test_sensitivity_table_generation(sample_data):
    financials, assumptions = sample_data
    engine = DCFEngine(financials, assumptions)
    result = engine.calculate_dcf()
    
    # Check if sensitivity table contains the base case WACC (formatted)
    base_wacc_key = f"{assumptions.wacc:.1%}"
    assert base_wacc_key in result.sensitivity_analysis
