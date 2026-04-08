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
    analyze_state_of_charge
)


@pytest.fixture
def sample_data():
    """Create sample battery data for testing."""
    dates = pd.date_range('2026-01-26 04:00:00', periods=10, freq='5min')
    
    data = []
    for i, date in enumerate(dates):
        # Historical cleared
        data.append({
            'SCENARIO_NAME': 'historical',
            'SCHEDULE_TYPE': 'cleared',
            'START_DATETIME': date,
            'SOC': 50 - i,
            'CHARGE_ENERGY': 0.1 if i % 2 == 0 else 0,
            'DISCHARGE_ENERGY': 0.2 if i % 2 == 1 else 0,
            'PRICE_ENERGY': 50 + i * 5,
            'REVENUE': 10 + i
        })
        # Perfect cleared
        data.append({
            'SCENARIO_NAME': 'perfect',
            'SCHEDULE_TYPE': 'cleared',
            'START_DATETIME': date,
            'SOC': 45 - i,
            'CHARGE_ENERGY': 0.15 if i % 2 == 0 else 0,
            'DISCHARGE_ENERGY': 0.25 if i % 2 == 1 else 0,
            'PRICE_ENERGY': 50 + i * 5,
            'REVENUE': 15 + i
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
    assert result['interval_count'] == 10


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
    
    assert result['total_intervals'] == 10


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


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
