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


def analyze_price_volatility(data: pd.DataFrame, window: int = 12) -> Dict[str, Any]:
    """
    Analyzes price volatility patterns to identify periods of uncertainty.
    
    High volatility periods may require different dispatch strategies.
    
    Args:
        data: Battery performance data
        window: Rolling window size in intervals (default: 12 = 1 hour for 5-min data)
    
    Returns:
        Dictionary containing:
        - avg_volatility: Mean price volatility across the day
        - max_volatility: Highest volatility period
        - volatile_intervals: Count of high-volatility periods
        - volatility_during_high_prices: Volatility in top price periods
        - price_range: Overall price range for the day
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    # Calculate rolling volatility (standard deviation)
    prices = historical['PRICE_ENERGY']
    volatility = prices.rolling(window=window, min_periods=1).std()
    
    # Identify high volatility periods (top 25%)
    volatility_threshold = volatility.quantile(0.75)
    high_volatility_count = (volatility > volatility_threshold).sum()
    
    # Check volatility during high price periods
    price_threshold = prices.quantile(0.9)
    high_price_volatility = volatility[prices >= price_threshold].mean()
    
    return {
        'avg_volatility': round(volatility.mean(), 2),
        'max_volatility': round(volatility.max(), 2),
        'volatile_intervals': int(high_volatility_count),
        'volatility_during_high_prices': round(high_price_volatility, 2),
        'price_range': round(prices.max() - prices.min(), 2),
        'price_std_dev': round(prices.std(), 2)
    }


def detect_market_regime(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Detects the market regime/conditions for the trading day.
    
    Classifies the day into regimes like volatile, stable, trending, etc.
    This helps tailor dispatch strategies to market conditions.
    
    Returns:
        Dictionary containing:
        - regime: Primary market regime (volatile/stable/trending)
        - confidence: Confidence score (0-100)
        - characteristics: Key market characteristics
        - price_trend: Overall price direction
        - regime_changes: Number of regime shifts during the day
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    prices = historical['PRICE_ENERGY'].values
    
    # Calculate metrics
    price_std = np.std(prices)
    price_mean = np.mean(prices)
    cv = (price_std / price_mean) * 100  # Coefficient of variation
    
    # Price trend (using simple linear regression)
    x = np.arange(len(prices))
    slope = np.polyfit(x, prices, 1)[0]
    
    # Classify regime
    if cv > 20:
        regime = "volatile"
        confidence = min(95, 60 + cv)
    elif cv < 10:
        regime = "stable"
        confidence = min(95, 60 + (20 - cv) * 2)
    else:
        regime = "moderate"
        confidence = 70
    
    # Detect trend
    if abs(slope) > 0.5:
        trend = "upward" if slope > 0 else "downward"
    else:
        trend = "flat"
    
    # Count regime changes (volatility spikes)
    rolling_cv = pd.Series(prices).rolling(12).std() / pd.Series(prices).rolling(12).mean() * 100
    regime_changes = ((rolling_cv.diff().abs() > 5).sum())
    
    return {
        'regime': regime,
        'confidence': round(confidence, 1),
        'price_trend': trend,
        'coefficient_of_variation': round(cv, 2),
        'trend_slope': round(slope, 4),
        'regime_changes': int(regime_changes),
        'characteristics': f"{regime.capitalize()} market with {trend} price trend"
    }


def compute_optimal_soc_trajectory(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes optimal SOC management trajectory based on perfect scenario.
    
    Analyzes how SOC should have been managed throughout the day to
    maximize revenue opportunities.
    
    Returns:
        Dictionary containing:
        - optimal_avg_soc: Target average SOC level
        - soc_variance_optimal: How much SOC should vary
        - pre_peak_target_soc: Recommended SOC before high-price periods
        - post_peak_target_soc: Recommended SOC after high-price periods
        - soc_management_gap: Difference from historical SOC management
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perfect = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    # Merge on datetime to compare
    merged = pd.merge(
        historical[['START_DATETIME', 'SOC', 'PRICE_ENERGY']],
        perfect[['START_DATETIME', 'SOC']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    # Identify high price periods
    price_threshold = merged['PRICE_ENERGY'].quantile(0.9)
    high_price_mask = merged['PRICE_ENERGY'] >= price_threshold
    
    # Calculate SOC statistics
    optimal_avg = merged['SOC_perf'].mean()
    optimal_variance = merged['SOC_perf'].std()
    
    # SOC before high prices (look back 6 intervals = 30 min)
    high_price_indices = merged[high_price_mask].index
    pre_peak_soc = []
    for idx in high_price_indices:
        if idx >= 6:
            pre_peak_soc.append(merged.loc[idx-6, 'SOC_perf'])
    
    pre_peak_target = np.mean(pre_peak_soc) if pre_peak_soc else optimal_avg
    
    # SOC after high prices
    post_peak_soc = merged[high_price_mask]['SOC_perf'].mean()
    
    # Calculate management gap
    soc_gap = merged['SOC_hist'].mean() - optimal_avg
    
    return {
        'optimal_avg_soc': round(optimal_avg, 2),
        'soc_variance_optimal': round(optimal_variance, 2),
        'pre_peak_target_soc': round(pre_peak_target, 2),
        'post_peak_target_soc': round(post_peak_soc, 2),
        'soc_management_gap': round(soc_gap, 2),
        'recommendation': f"Target {round(pre_peak_target, 0)}% SOC before peaks, allow discharge to {round(post_peak_soc, 0)}%"
    }


def analyze_opportunity_cost(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyzes opportunity costs from suboptimal decisions.
    
    Identifies specific intervals where decisions had the highest cost
    and categorizes types of missed opportunities.
    
    Returns:
        Dictionary containing:
        - total_opportunity_cost: Total revenue missed
        - top_10_intervals_cost: Cost from worst 10 intervals
        - missed_discharge_cost: Cost from not discharging when should have
        - missed_charge_cost: Cost from not charging when should have
        - wrong_direction_cost: Cost from doing opposite of optimal
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    # Merge to compare
    merged = pd.merge(
        hist[['START_DATETIME', 'DISCHARGE_ENERGY', 'CHARGE_ENERGY', 'REVENUE', 'PRICE_ENERGY']],
        perf[['START_DATETIME', 'DISCHARGE_ENERGY', 'CHARGE_ENERGY', 'REVENUE']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    # Calculate opportunity cost per interval
    merged['opportunity_cost'] = merged['REVENUE_perf'] - merged['REVENUE_hist']
    
    # Top 10 worst intervals
    top_10_cost = merged.nlargest(10, 'opportunity_cost')['opportunity_cost'].sum()
    
    # Categorize missed opportunities
    # Missed discharge (should have discharged more)
    missed_discharge = merged[
        (merged['DISCHARGE_ENERGY_perf'] > merged['DISCHARGE_ENERGY_hist'] + 0.01) &
        (merged['PRICE_ENERGY'] > merged['PRICE_ENERGY'].median())
    ]['opportunity_cost'].sum()
    
    # Missed charge (should have charged more when prices low)
    missed_charge = merged[
        (merged['CHARGE_ENERGY_perf'] > merged['CHARGE_ENERGY_hist'] + 0.01) &
        (merged['PRICE_ENERGY'] < merged['PRICE_ENERGY'].median())
    ]['opportunity_cost'].sum()
    
    # Wrong direction (discharged when should charge or vice versa)
    wrong_direction = merged[
        ((merged['DISCHARGE_ENERGY_hist'] > 0.01) & (merged['CHARGE_ENERGY_perf'] > 0.01)) |
        ((merged['CHARGE_ENERGY_hist'] > 0.01) & (merged['DISCHARGE_ENERGY_perf'] > 0.01))
    ]['opportunity_cost'].sum()
    
    return {
        'total_opportunity_cost': round(merged['opportunity_cost'].sum(), 2),
        'top_10_intervals_cost': round(top_10_cost, 2),
        'top_10_cost_percentage': round((top_10_cost / merged['opportunity_cost'].sum() * 100), 1),
        'missed_discharge_cost': round(missed_discharge, 2),
        'missed_charge_cost': round(missed_charge, 2),
        'wrong_direction_cost': round(wrong_direction, 2),
        'avg_cost_per_interval': round(merged['opportunity_cost'].mean(), 2)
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
        },
        {
            "name": "analyze_price_volatility",
            "description": "NEW in v2.0: Analyzes price volatility patterns throughout the day. Identifies periods of high uncertainty that may require different trading strategies. Returns volatility metrics and high-volatility period counts.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "window": {
                        "type": "integer",
                        "description": "Rolling window size in intervals (default 12 = 1 hour)",
                        "default": 12
                    }
                },
                "required": []
            }
        },
        {
            "name": "detect_market_regime",
            "description": "NEW in v2.0: Detects the market regime for the trading day (volatile, stable, trending). Helps understand what type of market conditions the battery faced. Returns regime classification, confidence score, and characteristics.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "compute_optimal_soc_trajectory",
            "description": "NEW in v2.0: Computes optimal SOC management trajectory based on perfect scenario. Shows target SOC levels before and after peak price periods. Returns optimal SOC targets and management recommendations.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "analyze_opportunity_cost",
            "description": "NEW in v2.0: Analyzes opportunity costs from suboptimal decisions. Breaks down missed revenue by type (missed discharge, missed charge, wrong direction). Identifies the costliest intervals.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    ]
