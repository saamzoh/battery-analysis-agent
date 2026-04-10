"""
Battery Analysis Agent - An LLM-based system for battery performance analysis.
"""

__version__ = "2.0.0"
__author__ = "Battery Analysis Team"

from .agent import BatteryAnalysisAgent
from .tools import (
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge,
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost
)

__all__ = [
    'BatteryAnalysisAgent',
    'compute_revenue_summary',
    'identify_high_price_intervals',
    'compare_dispatch',
    'analyze_state_of_charge',
    'analyze_price_volatility',
    'detect_market_regime',
    'compute_optimal_soc_trajectory',
    'analyze_opportunity_cost'
]
