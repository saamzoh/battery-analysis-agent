"""
Battery Analysis Agent v3.0 - Final Version

The most comprehensive battery performance analysis system with:
- 12 specialized analysis tools across 3 tiers
- Performance scoring and grading
- Risk assessment capabilities
- Automated optimization recommendations
- Behavioral pattern recognition
"""

__version__ = "3.0.0"
__author__ = "Battery Analysis Team"
__codename__ = "Final Release"

from .agent import BatteryAnalysisAgent
from .tools import (
    # V1.0 Core
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge,
    # V2.0 Advanced
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost,
    # V3.0 Premium
    generate_performance_report,
    identify_trading_patterns,
    calculate_risk_metrics,
    generate_optimization_recommendations
)

__all__ = [
    'BatteryAnalysisAgent',
    # V1.0
    'compute_revenue_summary',
    'identify_high_price_intervals',
    'compare_dispatch',
    'analyze_state_of_charge',
    # V2.0
    'analyze_price_volatility',
    'detect_market_regime',
    'compute_optimal_soc_trajectory',
    'analyze_opportunity_cost',
    # V3.0
    'generate_performance_report',
    'identify_trading_patterns',
    'calculate_risk_metrics',
    'generate_optimization_recommendations'
]
