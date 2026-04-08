"""
Analysis tools for the Battery Analysis Agent.

Each tool is a focused function that extracts specific insights from battery data.
Tools return structured dictionaries that the agent can reason over.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List


def compute_revenue_summary(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculates total revenue for historical and perfect scenarios.
    
    Returns:
        Dictionary containing:
        - historical_revenue: Total revenue from historical operations
        - perfect_revenue: Total revenue from perfect foresight scenario
        - revenue_gap: Absolute difference
        - gap_percentage: Percentage gap
        - interval_count: Number of intervals analyzed
    """
    # Filter for cleared schedules only (actual operations)
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical']
    perfect = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect']
    
    hist_revenue = historical['REVENUE'].sum()
    perf_revenue = perfect['REVENUE'].sum()
    gap = perf_revenue - hist_revenue
    gap_pct = (gap / perf_revenue * 100) if perf_revenue != 0 else 0
    
    return {
        'historical_revenue': round(hist_revenue, 2),
        'perfect_revenue': round(perf_revenue, 2),
        'revenue_gap': round(gap, 2),
        'gap_percentage': round(gap_pct, 2),
        'interval_count': len(historical)
    }


def identify_high_price_intervals(data: pd.DataFrame, percentile: float = 90) -> Dict[str, Any]:
    """
    Identifies high-price intervals and analyzes dispatch behavior during these periods.
    
    Args:
        percentile: Price percentile threshold (default 90 = top 10%)
    
    Returns:
        Dictionary containing:
        - price_threshold: The price value at the percentile
        - high_price_intervals: Number of high-price intervals
        - historical_dispatch: Average discharge during high prices (historical)
        - perfect_dispatch: Average discharge during high prices (perfect)
        - missed_discharge: Difference in discharge amounts
        - revenue_in_high_prices: Revenue contribution from high-price periods
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    # Find price threshold
    price_threshold = cleared_data['PRICE_ENERGY'].quantile(percentile / 100)
    
    # Filter high-price intervals
    high_price = cleared_data[cleared_data['PRICE_ENERGY'] >= price_threshold]
    
    hist_high = high_price[high_price['SCENARIO_NAME'] == 'historical']
    perf_high = high_price[high_price['SCENARIO_NAME'] == 'perfect']
    
    hist_discharge = hist_high['DISCHARGE_ENERGY'].mean()
    perf_discharge = perf_high['DISCHARGE_ENERGY'].mean()
    
    # Calculate revenue contribution in high-price periods
    hist_high_rev = hist_high['REVENUE'].sum()
    perf_high_rev = perf_high['REVENUE'].sum()
    
    return {
        'price_threshold': round(price_threshold, 2),
        'high_price_intervals': len(hist_high),
        'historical_avg_discharge': round(hist_discharge, 4),
        'perfect_avg_discharge': round(perf_discharge, 4),
        'missed_discharge': round(perf_discharge - hist_discharge, 4),
        'historical_revenue_high_price': round(hist_high_rev, 2),
        'perfect_revenue_high_price': round(perf_high_rev, 2),
        'revenue_gap_high_price': round(perf_high_rev - hist_high_rev, 2)
    }


def compare_dispatch(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Compares charge/discharge decisions between historical and perfect scenarios.
    
    Returns:
        Dictionary containing:
        - total_intervals: Total number of intervals
        - intervals_with_differences: Count where decisions differed
        - charge_differences: Analysis of charging mismatches
        - discharge_differences: Analysis of discharge mismatches
        - net_energy_difference: Net energy handling difference
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    # Pivot to compare scenarios side by side
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    # Merge on datetime
    merged = pd.merge(
        hist[['START_DATETIME', 'CHARGE_ENERGY', 'DISCHARGE_ENERGY', 'PRICE_ENERGY', 'REVENUE']],
        perf[['START_DATETIME', 'CHARGE_ENERGY', 'DISCHARGE_ENERGY', 'REVENUE']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    # Find differences
    merged['charge_diff'] = merged['CHARGE_ENERGY_perf'] - merged['CHARGE_ENERGY_hist']
    merged['discharge_diff'] = merged['DISCHARGE_ENERGY_perf'] - merged['DISCHARGE_ENERGY_hist']
    merged['revenue_diff'] = merged['REVENUE_perf'] - merged['REVENUE_hist']
    
    # Count significant differences (> 0.01 MWh)
    significant_diff = (
        (abs(merged['charge_diff']) > 0.01) | 
        (abs(merged['discharge_diff']) > 0.01)
    ).sum()
    
    # Analyze where biggest revenue gaps occur
    top_gaps = merged.nlargest(10, 'revenue_diff')
    
    return {
        'total_intervals': len(merged),
        'intervals_with_differences': int(significant_diff),
        'avg_charge_difference': round(merged['charge_diff'].mean(), 4),
        'avg_discharge_difference': round(merged['discharge_diff'].mean(), 4),
        'total_revenue_difference': round(merged['revenue_diff'].sum(), 2),
        'max_single_interval_gap': round(merged['revenue_diff'].max(), 2),
        'top_gaps_avg_price': round(top_gaps['PRICE_ENERGY'].mean(), 2)
    }


def analyze_state_of_charge(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyzes SOC patterns and how they constrained optimal operations.
    
    Returns:
        Dictionary containing:
        - avg_soc_historical: Average SOC maintained historically
        - avg_soc_perfect: Average SOC in perfect scenario
        - soc_utilization: How well SOC range was used
        - low_soc_constraints: Times when SOC limited discharge
        - high_soc_constraints: Times when SOC limited charge
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical']
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect']
    
    # Average SOC levels
    avg_soc_hist = hist['SOC'].mean()
    avg_soc_perf = perf['SOC'].mean()
    
    # SOC range utilization
    soc_range_hist = hist['SOC'].max() - hist['SOC'].min()
    soc_range_perf = perf['SOC'].max() - perf['SOC'].min()
    
    # Identify constraint scenarios (SOC < 20% or > 80%)
    hist_low = (hist['SOC'] < 20).sum()
    hist_high = (hist['SOC'] > 80).sum()
    perf_low = (perf['SOC'] < 20).sum()
    perf_high = (perf['SOC'] > 80).sum()
    
    return {
        'avg_soc_historical': round(avg_soc_hist, 2),
        'avg_soc_perfect': round(avg_soc_perf, 2),
        'soc_difference': round(avg_soc_hist - avg_soc_perf, 2),
        'soc_range_historical': round(soc_range_hist, 2),
        'soc_range_perfect': round(soc_range_perf, 2),
        'min_soc_historical': round(hist['SOC'].min(), 2),
        'max_soc_historical': round(hist['SOC'].max(), 2),
        'min_soc_perfect': round(perf['SOC'].min(), 2),
        'max_soc_perfect': round(perf['SOC'].max(), 2),
        'low_soc_intervals_hist': int(hist_low),
        'high_soc_intervals_hist': int(hist_high)
    }


def get_tool_definitions() -> List[Dict[str, Any]]:
    """
    Returns tool definitions in the format expected by Claude's tool use.
    """
    return [
        {
            "name": "compute_revenue_summary",
            "description": "Calculates total revenue for historical and perfect scenarios. Returns historical revenue, perfect revenue, gap amount, gap percentage, and interval count.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "identify_high_price_intervals",
            "description": "Identifies intervals with prices above the 90th percentile and analyzes how much energy was dispatched during these high-value periods. Compares historical vs perfect dispatch to find missed opportunities.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "percentile": {
                        "type": "number",
                        "description": "Price percentile threshold (e.g., 90 for top 10%)",
                        "default": 90
                    }
                },
                "required": []
            }
        },
        {
            "name": "compare_dispatch",
            "description": "Compares charge and discharge decisions between historical and perfect scenarios interval by interval. Identifies where the biggest differences occurred and their revenue impact.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "analyze_state_of_charge",
            "description": "Analyzes state of charge (SOC) patterns and constraints. Shows how SOC levels differed between scenarios and identifies times when SOC limits prevented optimal dispatch.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    ]
