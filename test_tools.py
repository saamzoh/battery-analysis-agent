"""
Unit tests for battery analysis tools.
"""

import pytest
import pandas as pd
import numpy as np
from src.tools import (
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge,
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost
)


@pytest.fixture
def sample_data():
    """Create sample battery data for testing."""
    dates = pd.date_range('2026-01-26 04:00:00', periods=50, freq='5min')
    
    data = []
    for i, date in enumerate(dates):
        # Create varying prices to test volatility and regimes
        base_price = 50
        if i < 20:
            price = base_price + i * 2  # Trending up
        else:
            price = base_price + 40 + np.random.randn() * 10  # Volatile
        
        # Historical cleared
        data.append({
            'SCENARIO_NAME': 'historical',
            'SCHEDULE_TYPE': 'cleared',
            'START_DATETIME': date,
            'SOC': max(20, 60 - i * 0.5),
            'CHARGE_ENERGY': 0.1 if i % 3 == 0 else 0,
            'DISCHARGE_ENERGY': 0.2 if i % 3 == 1 else 0,
            'PRICE_ENERGY': max(20, price),
            'REVENUE': max(20, price) * 0.15
        })
        # Perfect cleared
        data.append({
            'SCENARIO_NAME': 'perfect',
            'SCHEDULE_TYPE': 'cleared',
            'START_DATETIME': date,
            'SOC': max(15, 50 - i * 0.6),
            'CHARGE_ENERGY': 0.15 if i % 3 == 0 else 0,
            'DISCHARGE_ENERGY': 0.3 if i % 3 == 1 else 0,
            'PRICE_ENERGY': max(20, price),
            'REVENUE': max(20, price) * 0.22
        })
    
    return pd.DataFrame(data)


def test_compute_revenue_summary(sample_data):
    """Test revenue summary calculation."""
    result = compute_revenue_summary(sample_data)
    
    assert 'historical_revenue' in result
    assert 'perfect_revenue' in result
    assert 'revenue_gap' in result
    assert 'gap_percentage' in result
    assert 'interval_count' in result
    
    assert result['perfect_revenue'] > result['historical_revenue']
    assert result['revenue_gap'] > 0
    assert result['interval_count'] == 50


def test_identify_high_price_intervals(sample_data):
    """Test high price interval identification."""
    result = identify_high_price_intervals(sample_data, percentile=80)
    
    assert 'price_threshold' in result
    assert 'high_price_intervals' in result
    assert 'historical_avg_discharge' in result
    assert 'perfect_avg_discharge' in result
    
    assert result['high_price_intervals'] > 0
    assert result['price_threshold'] > 0


def test_compare_dispatch(sample_data):
    """Test dispatch comparison."""
    result = compare_dispatch(sample_data)
    
    assert 'total_intervals' in result
    assert 'intervals_with_differences' in result
    assert 'total_revenue_difference' in result
    
    assert result['total_intervals'] == 50


def test_analyze_state_of_charge(sample_data):
    """Test SOC analysis."""
    result = analyze_state_of_charge(sample_data)
    
    assert 'avg_soc_historical' in result
    assert 'avg_soc_perfect' in result
    assert 'soc_difference' in result
    assert 'min_soc_historical' in result
    assert 'max_soc_historical' in result
    
    assert result['avg_soc_historical'] > 0
    assert result['avg_soc_perfect'] > 0


def test_analyze_price_volatility(sample_data):
    """Test price volatility analysis (v2.0)."""
    result = analyze_price_volatility(sample_data, window=12)
    
    assert 'avg_volatility' in result
    assert 'max_volatility' in result
    assert 'volatile_intervals' in result
    assert 'volatility_during_high_prices' in result
    assert 'price_range' in result
    
    assert result['avg_volatility'] >= 0
    assert result['max_volatility'] >= result['avg_volatility']
    assert result['price_range'] > 0


def test_detect_market_regime(sample_data):
    """Test market regime detection (v2.0)."""
    result = detect_market_regime(sample_data)
    
    assert 'regime' in result
    assert 'confidence' in result
    assert 'price_trend' in result
    assert 'coefficient_of_variation' in result
    
    assert result['regime'] in ['volatile', 'stable', 'moderate']
    assert 0 <= result['confidence'] <= 100
    assert result['price_trend'] in ['upward', 'downward', 'flat']


def test_compute_optimal_soc_trajectory(sample_data):
    """Test optimal SOC trajectory computation (v2.0)."""
    result = compute_optimal_soc_trajectory(sample_data)
    
    assert 'optimal_avg_soc' in result
    assert 'soc_variance_optimal' in result
    assert 'pre_peak_target_soc' in result
    assert 'post_peak_target_soc' in result
    assert 'soc_management_gap' in result
    
    assert 0 <= result['optimal_avg_soc'] <= 100
    assert result['soc_variance_optimal'] >= 0


def test_analyze_opportunity_cost(sample_data):
    """Test opportunity cost analysis (v2.0)."""
    result = analyze_opportunity_cost(sample_data)
    
    assert 'total_opportunity_cost' in result
    assert 'top_10_intervals_cost' in result
    assert 'missed_discharge_cost' in result
    assert 'missed_charge_cost' in result
    assert 'wrong_direction_cost' in result
    
    assert result['total_opportunity_cost'] >= 0
    assert result['top_10_intervals_cost'] >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
