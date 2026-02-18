from typing import List, Dict
import random
from .models import CompsInput, CompsResult

# Mock Database of Financials for Demo Stability
# In a real app, this would query Financial Modeling Prep or yfinance
MOCK_DB = {
    "AAPL": {"price": 185.0, "shares": 15500, "revenue": 383000, "ebitda": 125000, "net_income": 97000, "debt": 110000, "cash": 60000},
    "MSFT": {"price": 405.0, "shares": 7400, "revenue": 227000, "ebitda": 115000, "net_income": 82000, "debt": 80000, "cash": 90000},
    "GOOGL": {"price": 140.0, "shares": 12500, "revenue": 305000, "ebitda": 95000, "net_income": 73000, "debt": 25000, "cash": 110000},
    "AMZN": {"price": 170.0, "shares": 10300, "revenue": 570000, "ebitda": 85000, "net_income": 30000, "debt": 60000, "cash": 50000},
    "NVDA": {"price": 700.0, "shares": 2500, "revenue": 60000, "ebitda": 35000, "net_income": 30000, "debt": 10000, "cash": 20000},
}

class CompsEngine:
    def __init__(self, input_data: CompsInput):
        self.ticker = input_data.ticker.upper()
        self.peers = [p.upper() for p in input_data.peers]

    def _get_data(self, ticker: str):
        # Fallback for unknown tickers to prevent demo crash
        if ticker in MOCK_DB:
            return MOCK_DB[ticker]
        else:
            # Generate plausible random tech-co numbers
            return {
                "price": random.uniform(50, 200),
                "shares": random.uniform(100, 1000),
                "revenue": random.uniform(5000, 50000),
                "ebitda": random.uniform(1000, 15000),
                "net_income": random.uniform(500, 10000),
                "debt": random.uniform(1000, 20000),
                "cash": random.uniform(500, 10000)
            }

    def calculate_comps(self) -> CompsResult:
        target_data = self._get_data(self.ticker)
        
        # Calculate Target Stats
        target_market_cap = target_data['price'] * target_data['shares']
        target_ev = target_market_cap + target_data['debt'] - target_data['cash']
        
        target_stats = {
            "ev_revenue": target_ev / target_data['revenue'],
            "ev_ebitda": target_ev / target_data['ebitda'],
            "pe_ratio": target_data['price'] / (target_data['net_income'] / target_data['shares'])
        }

        peer_stats_list = []
        multiples = {"ev_revenue": [], "ev_ebitda": [], "pe_ratio": []}

        for peer in self.peers:
            data = self._get_data(peer)
            mc = data['price'] * data['shares']
            ev = mc + data['debt'] - data['cash']
            
            ev_rev = ev / data['revenue']
            ev_ebitda = ev / data['ebitda']
            pe = data['price'] / (data['net_income'] / data['shares'])
            
            peer_stats_list.append({
                "ticker": peer,
                "ev_revenue": round(ev_rev, 2),
                "ev_ebitda": round(ev_ebitda, 2),
                "pe_ratio": round(pe, 2)
            })
            
            multiples["ev_revenue"].append(ev_rev)
            multiples["ev_ebitda"].append(ev_ebitda)
            multiples["pe_ratio"].append(pe)

        # Calculate Valuation Range based on Peer Medians
        # We apply the MEDIAN peer multiple to the TARGET financials
        
        median_ev_rev = np.median(multiples["ev_revenue"])
        median_ev_ebitda = np.median(multiples["ev_ebitda"])
        median_pe = np.median(multiples["pe_ratio"])
        
        # Implied Price from EV/Revenue
        implied_ev_rev = median_ev_rev * target_data['revenue']
        implied_eq_rev = implied_ev_rev - target_data['debt'] + target_data['cash']
        price_rev = implied_eq_rev / target_data['shares']

        # Implied Price from EV/EBITDA
        implied_ev_ebitda = median_ev_ebitda * target_data['ebitda']
        implied_eq_ebitda = implied_ev_ebitda - target_data['debt'] + target_data['cash']
        price_ebitda = implied_eq_ebitda / target_data['shares']

        # Implied Price from P/E
        # Price = EPS * P/E
        target_eps = target_data['net_income'] / target_data['shares']
        price_pe = target_eps * median_pe

        return CompsResult(
            target_stats={k: round(v, 2) for k, v in target_stats.items()},
            peer_stats=peer_stats_list,
            valuation_range={
                "implied_share_price_revenue": round(price_rev, 2),
                "implied_share_price_ebitda": round(price_ebitda, 2),
                "implied_share_price_pe": round(price_pe, 2),
                "median_peer_revenue_multiple": round(median_ev_rev, 2),
                "median_peer_ebitda_multiple": round(median_ev_ebitda, 2),
                "median_peer_pe_multiple": round(median_pe, 2)
            }
        )

import numpy as np
