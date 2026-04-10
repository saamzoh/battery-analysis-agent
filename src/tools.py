"""
Analysis tools for Battery Analysis Agent v3.0 - Final Version

This version includes:
- All v1.0 core tools (4 tools)
- All v2.0 advanced tools (4 tools)  
- NEW v3.0 premium tools (4 tools)
Total: 12 specialized analysis tools
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import json
from datetime import datetime


# ============================================================================
# V1.0 CORE TOOLS
# ============================================================================

def compute_revenue_summary(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculates total revenue for historical and perfect scenarios.
    
    Returns:
        Dictionary containing revenue metrics and gaps
    """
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
    Identifies high-price intervals and analyzes dispatch behavior.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    price_threshold = cleared_data['PRICE_ENERGY'].quantile(percentile / 100)
    
    high_price = cleared_data[cleared_data['PRICE_ENERGY'] >= price_threshold]
    hist_high = high_price[high_price['SCENARIO_NAME'] == 'historical']
    perf_high = high_price[high_price['SCENARIO_NAME'] == 'perfect']
    
    hist_discharge = hist_high['DISCHARGE_ENERGY'].mean()
    perf_discharge = perf_high['DISCHARGE_ENERGY'].mean()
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
    Compares charge/discharge decisions between scenarios.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    merged = pd.merge(
        hist[['START_DATETIME', 'CHARGE_ENERGY', 'DISCHARGE_ENERGY', 'PRICE_ENERGY', 'REVENUE']],
        perf[['START_DATETIME', 'CHARGE_ENERGY', 'DISCHARGE_ENERGY', 'REVENUE']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    merged['charge_diff'] = merged['CHARGE_ENERGY_perf'] - merged['CHARGE_ENERGY_hist']
    merged['discharge_diff'] = merged['DISCHARGE_ENERGY_perf'] - merged['DISCHARGE_ENERGY_hist']
    merged['revenue_diff'] = merged['REVENUE_perf'] - merged['REVENUE_hist']
    
    significant_diff = (
        (abs(merged['charge_diff']) > 0.01) | 
        (abs(merged['discharge_diff']) > 0.01)
    ).sum()
    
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
    Analyzes SOC patterns and constraints.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical']
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect']
    
    avg_soc_hist = hist['SOC'].mean()
    avg_soc_perf = perf['SOC'].mean()
    soc_range_hist = hist['SOC'].max() - hist['SOC'].min()
    soc_range_perf = perf['SOC'].max() - perf['SOC'].min()
    hist_low = (hist['SOC'] < 20).sum()
    hist_high = (hist['SOC'] > 80).sum()
    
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


# ============================================================================
# V2.0 ADVANCED TOOLS
# ============================================================================

def analyze_price_volatility(data: pd.DataFrame, window: int = 12) -> Dict[str, Any]:
    """
    Analyzes price volatility patterns.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    prices = historical['PRICE_ENERGY']
    volatility = prices.rolling(window=window, min_periods=1).std()
    
    volatility_threshold = volatility.quantile(0.75)
    high_volatility_count = (volatility > volatility_threshold).sum()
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
    Detects market regime for the trading day.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    prices = historical['PRICE_ENERGY'].values
    price_std = np.std(prices)
    price_mean = np.mean(prices)
    cv = (price_std / price_mean) * 100
    
    x = np.arange(len(prices))
    slope = np.polyfit(x, prices, 1)[0]
    
    if cv > 20:
        regime = "volatile"
        confidence = min(95, 60 + cv)
    elif cv < 10:
        regime = "stable"
        confidence = min(95, 60 + (20 - cv) * 2)
    else:
        regime = "moderate"
        confidence = 70
    
    if abs(slope) > 0.5:
        trend = "upward" if slope > 0 else "downward"
    else:
        trend = "flat"
    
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
    Computes optimal SOC management trajectory.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    historical = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perfect = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    merged = pd.merge(
        historical[['START_DATETIME', 'SOC', 'PRICE_ENERGY']],
        perfect[['START_DATETIME', 'SOC']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    price_threshold = merged['PRICE_ENERGY'].quantile(0.9)
    high_price_mask = merged['PRICE_ENERGY'] >= price_threshold
    
    optimal_avg = merged['SOC_perf'].mean()
    optimal_variance = merged['SOC_perf'].std()
    
    high_price_indices = merged[high_price_mask].index
    pre_peak_soc = []
    for idx in high_price_indices:
        if idx >= 6:
            pre_peak_soc.append(merged.loc[idx-6, 'SOC_perf'])
    
    pre_peak_target = np.mean(pre_peak_soc) if pre_peak_soc else optimal_avg
    post_peak_soc = merged[high_price_mask]['SOC_perf'].mean()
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
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    merged = pd.merge(
        hist[['START_DATETIME', 'DISCHARGE_ENERGY', 'CHARGE_ENERGY', 'REVENUE', 'PRICE_ENERGY']],
        perf[['START_DATETIME', 'DISCHARGE_ENERGY', 'CHARGE_ENERGY', 'REVENUE']],
        on='START_DATETIME',
        suffixes=('_hist', '_perf')
    )
    
    merged['opportunity_cost'] = merged['REVENUE_perf'] - merged['REVENUE_hist']
    top_10_cost = merged.nlargest(10, 'opportunity_cost')['opportunity_cost'].sum()
    
    missed_discharge = merged[
        (merged['DISCHARGE_ENERGY_perf'] > merged['DISCHARGE_ENERGY_hist'] + 0.01) &
        (merged['PRICE_ENERGY'] > merged['PRICE_ENERGY'].median())
    ]['opportunity_cost'].sum()
    
    missed_charge = merged[
        (merged['CHARGE_ENERGY_perf'] > merged['CHARGE_ENERGY_hist'] + 0.01) &
        (merged['PRICE_ENERGY'] < merged['PRICE_ENERGY'].median())
    ]['opportunity_cost'].sum()
    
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


# ============================================================================
# V3.0 PREMIUM TOOLS - NEW!
# ============================================================================

def generate_performance_report(data: pd.DataFrame) -> Dict[str, Any]:
    """
    NEW v3.0: Generates comprehensive performance metrics report.
    
    Creates a detailed breakdown of all performance metrics suitable
    for executive reporting and dashboard display.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    perf = cleared_data[cleared_data['SCENARIO_NAME'] == 'perfect'].sort_values('START_DATETIME')
    
    # Revenue metrics
    total_revenue_hist = hist['REVENUE'].sum()
    total_revenue_perf = perf['REVENUE'].sum()
    revenue_gap = total_revenue_perf - total_revenue_hist
    
    # Energy metrics
    total_discharge_hist = hist['DISCHARGE_ENERGY'].sum()
    total_discharge_perf = perf['DISCHARGE_ENERGY'].sum()
    total_charge_hist = hist['CHARGE_ENERGY'].sum()
    total_charge_perf = perf['CHARGE_ENERGY'].sum()
    
    # Efficiency metrics
    avg_price = hist['PRICE_ENERGY'].mean()
    revenue_per_mwh_hist = total_revenue_hist / total_discharge_hist if total_discharge_hist > 0 else 0
    revenue_per_mwh_perf = total_revenue_perf / total_discharge_perf if total_discharge_perf > 0 else 0
    
    # Time-based metrics
    intervals_active_hist = ((hist['DISCHARGE_ENERGY'] > 0.01) | (hist['CHARGE_ENERGY'] > 0.01)).sum()
    intervals_active_perf = ((perf['DISCHARGE_ENERGY'] > 0.01) | (perf['CHARGE_ENERGY'] > 0.01)).sum()
    
    # Performance scores (0-100)
    revenue_score = (total_revenue_hist / total_revenue_perf * 100) if total_revenue_perf > 0 else 0
    dispatch_efficiency = (intervals_active_hist / intervals_active_perf * 100) if intervals_active_perf > 0 else 100
    
    return {
        'revenue_metrics': {
            'historical_total': round(total_revenue_hist, 2),
            'perfect_total': round(total_revenue_perf, 2),
            'gap': round(revenue_gap, 2),
            'efficiency_pct': round(revenue_score, 1)
        },
        'energy_metrics': {
            'discharge_hist_mwh': round(total_discharge_hist, 2),
            'discharge_perf_mwh': round(total_discharge_perf, 2),
            'charge_hist_mwh': round(total_charge_hist, 2),
            'charge_perf_mwh': round(total_charge_perf, 2)
        },
        'price_metrics': {
            'avg_price': round(avg_price, 2),
            'revenue_per_mwh_hist': round(revenue_per_mwh_hist, 2),
            'revenue_per_mwh_perf': round(revenue_per_mwh_perf, 2)
        },
        'operational_metrics': {
            'active_intervals_hist': int(intervals_active_hist),
            'active_intervals_perf': int(intervals_active_perf),
            'total_intervals': len(hist)
        },
        'performance_scores': {
            'revenue_score': round(revenue_score, 1),
            'dispatch_efficiency': round(dispatch_efficiency, 1),
            'overall_grade': 'A' if revenue_score >= 90 else 'B' if revenue_score >= 80 else 'C' if revenue_score >= 70 else 'D'
        }
    }


def identify_trading_patterns(data: pd.DataFrame) -> Dict[str, Any]:
    """
    NEW v3.0: Identifies recurring trading patterns and behaviors.
    
    Analyzes when the battery typically charges vs discharges,
    identifies patterns in decision-making, and spots anomalies.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    # Extract hour from datetime
    hist['hour'] = pd.to_datetime(hist['START_DATETIME']).dt.hour
    
    # Charging patterns
    charge_by_hour = hist.groupby('hour')['CHARGE_ENERGY'].sum()
    peak_charge_hour = charge_by_hour.idxmax() if len(charge_by_hour) > 0 else 0
    
    # Discharging patterns
    discharge_by_hour = hist.groupby('hour')['DISCHARGE_ENERGY'].sum()
    peak_discharge_hour = discharge_by_hour.idxmax() if len(discharge_by_hour) > 0 else 0
    
    # Price-action correlation
    hist['action'] = 'idle'
    hist.loc[hist['DISCHARGE_ENERGY'] > 0.01, 'action'] = 'discharge'
    hist.loc[hist['CHARGE_ENERGY'] > 0.01, 'action'] = 'charge'
    
    discharge_avg_price = hist[hist['action'] == 'discharge']['PRICE_ENERGY'].mean()
    charge_avg_price = hist[hist['action'] == 'charge']['PRICE_ENERGY'].mean()
    idle_avg_price = hist[hist['action'] == 'idle']['PRICE_ENERGY'].mean()
    
    # Pattern consistency
    discharge_intervals = (hist['DISCHARGE_ENERGY'] > 0.01).sum()
    charge_intervals = (hist['CHARGE_ENERGY'] > 0.01).sum()
    idle_intervals = ((hist['DISCHARGE_ENERGY'] <= 0.01) & (hist['CHARGE_ENERGY'] <= 0.01)).sum()
    
    return {
        'temporal_patterns': {
            'peak_charge_hour': int(peak_charge_hour),
            'peak_discharge_hour': int(peak_discharge_hour),
            'most_active_period': f"{int(peak_discharge_hour)}:00-{int(peak_discharge_hour)+1}:00"
        },
        'price_action_correlation': {
            'avg_discharge_price': round(discharge_avg_price, 2),
            'avg_charge_price': round(charge_avg_price, 2),
            'avg_idle_price': round(idle_avg_price, 2),
            'price_awareness_score': round((discharge_avg_price - charge_avg_price) / discharge_avg_price * 100, 1) if discharge_avg_price > 0 else 0
        },
        'behavior_distribution': {
            'discharge_intervals': int(discharge_intervals),
            'charge_intervals': int(charge_intervals),
            'idle_intervals': int(idle_intervals),
            'discharge_pct': round(discharge_intervals / len(hist) * 100, 1),
            'charge_pct': round(charge_intervals / len(hist) * 100, 1),
            'idle_pct': round(idle_intervals / len(hist) * 100, 1)
        }
    }


def calculate_risk_metrics(data: pd.DataFrame) -> Dict[str, Any]:
    """
    NEW v3.0: Calculates risk and uncertainty metrics.
    
    Assesses exposure to price volatility, SOC constraint risks,
    and operational uncertainties.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    hist = cleared_data[cleared_data['SCENARIO_NAME'] == 'historical'].sort_values('START_DATETIME')
    
    # Price risk
    prices = hist['PRICE_ENERGY']
    price_volatility = prices.std()
    max_price_swing = prices.max() - prices.min()
    
    # Calculate Value at Risk (VaR) - simplified
    revenue_per_interval = hist['REVENUE']
    var_95 = revenue_per_interval.quantile(0.05)  # 5th percentile (worst 5%)
    
    # SOC risk
    soc_values = hist['SOC']
    low_soc_risk = (soc_values < 25).sum() / len(soc_values) * 100  # % time at risk of empty
    high_soc_risk = (soc_values > 75).sum() / len(soc_values) * 100  # % time at risk of full
    
    # Operational risk
    rapid_discharge = (hist['DISCHARGE_ENERGY'].diff().abs() > 0.5).sum()
    rapid_charge = (hist['CHARGE_ENERGY'].diff().abs() > 0.5).sum()
    
    # Revenue variance
    revenue_std = hist['REVENUE'].std()
    revenue_mean = hist['REVENUE'].mean()
    revenue_cv = (revenue_std / abs(revenue_mean) * 100) if revenue_mean != 0 else 0
    
    return {
        'price_risk': {
            'volatility': round(price_volatility, 2),
            'max_swing': round(max_price_swing, 2),
            'risk_level': 'High' if price_volatility > 15 else 'Medium' if price_volatility > 8 else 'Low'
        },
        'revenue_risk': {
            'value_at_risk_95': round(var_95, 2),
            'revenue_volatility': round(revenue_std, 2),
            'coefficient_of_variation': round(revenue_cv, 2)
        },
        'operational_risk': {
            'low_soc_exposure_pct': round(low_soc_risk, 1),
            'high_soc_exposure_pct': round(high_soc_risk, 1),
            'rapid_discharge_events': int(rapid_discharge),
            'rapid_charge_events': int(rapid_charge)
        },
        'overall_risk_score': round((price_volatility / 20 * 30 + revenue_cv / 100 * 40 + low_soc_risk / 100 * 30), 1)
    }


def generate_optimization_recommendations(data: pd.DataFrame) -> Dict[str, Any]:
    """
    NEW v3.0: Generates data-driven optimization recommendations.
    
    Uses all available analysis to create specific, actionable,
    and prioritized recommendations with expected impact.
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    # Get metrics from other tools
    revenue_summary = compute_revenue_summary(data)
    high_price_analysis = identify_high_price_intervals(data)
    soc_analysis = analyze_state_of_charge(data)
    opportunity_analysis = analyze_opportunity_cost(data)
    
    gap = revenue_summary['revenue_gap']
    gap_pct = revenue_summary['gap_percentage']
    
    # Prioritize recommendations based on impact
    recommendations = []
    
    # Recommendation 1: Discharge optimization (if significant gap in high prices)
    if high_price_analysis['revenue_gap_high_price'] > gap * 0.4:
        rec1 = {
            'priority': 1,
            'category': 'Discharge Optimization',
            'action': f"Increase discharge during high-price periods (>${high_price_analysis['price_threshold']}/MWh)",
            'current_performance': f"{high_price_analysis['historical_avg_discharge']:.3f} MWh/interval",
            'target_performance': f"{high_price_analysis['perfect_avg_discharge']:.3f} MWh/interval",
            'expected_benefit': f"${high_price_analysis['revenue_gap_high_price']:.0f} ({high_price_analysis['revenue_gap_high_price']/gap*100:.0f}% of gap)",
            'implementation': "Deploy dynamic price threshold triggers",
            'difficulty': 'Medium'
        }
        recommendations.append(rec1)
    
    # Recommendation 2: SOC management (if significant SOC gap)
    if abs(soc_analysis['soc_difference']) > 5:
        rec2 = {
            'priority': 2,
            'category': 'SOC Management',
            'action': f"Adjust target SOC from {soc_analysis['avg_soc_historical']:.0f}% to {soc_analysis['avg_soc_perfect']:.0f}%",
            'current_performance': f"Average SOC: {soc_analysis['avg_soc_historical']:.1f}%",
            'target_performance': f"Average SOC: {soc_analysis['avg_soc_perfect']:.1f}%",
            'expected_benefit': f"${gap * 0.25:.0f} (estimated 25% of gap)",
            'implementation': "Update SOC target parameters in control system",
            'difficulty': 'Low'
        }
        recommendations.append(rec2)
    
    # Recommendation 3: Reduce wrong-direction trading
    if opportunity_analysis['wrong_direction_cost'] > gap * 0.15:
        rec3 = {
            'priority': 3,
            'category': 'Decision Logic',
            'action': "Fix wrong-direction trades (charging when should discharge, etc.)",
            'current_performance': f"${opportunity_analysis['wrong_direction_cost']:.0f} lost",
            'target_performance': "$0 wrong-direction losses",
            'expected_benefit': f"${opportunity_analysis['wrong_direction_cost']:.0f} ({opportunity_analysis['wrong_direction_cost']/gap*100:.0f}% of gap)",
            'implementation': "Review and update dispatch logic rules",
            'difficulty': 'High'
        }
        recommendations.append(rec3)
    
    return {
        'total_opportunity': f"${gap:.0f}",
        'improvement_potential': f"{gap_pct:.1f}%",
        'recommendations': recommendations[:3],  # Top 3
        'quick_wins': [r for r in recommendations if r.get('difficulty') == 'Low'],
        'high_impact': [r for r in recommendations if float(r.get('expected_benefit', '$0').replace('$', '').split()[0]) > gap * 0.3]
    }


def get_tool_definitions() -> List[Dict[str, Any]]:
    """
    Returns all 12 tool definitions for v3.0 Final Version.
    """
    return [
        # V1.0 Core Tools
        {
            "name": "compute_revenue_summary",
            "description": "V1.0: Calculates total revenue for historical and perfect scenarios",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "identify_high_price_intervals",
            "description": "V1.0: Identifies high-price intervals and dispatch performance",
            "input_schema": {
                "type": "object",
                "properties": {"percentile": {"type": "number", "default": 90}},
                "required": []
            }
        },
        {
            "name": "compare_dispatch",
            "description": "V1.0: Compares dispatch decisions between scenarios",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "analyze_state_of_charge",
            "description": "V1.0: Analyzes SOC patterns and constraints",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        # V2.0 Advanced Tools
        {
            "name": "analyze_price_volatility",
            "description": "V2.0: Analyzes price volatility and market uncertainty",
            "input_schema": {
                "type": "object",
                "properties": {"window": {"type": "integer", "default": 12}},
                "required": []
            }
        },
        {
            "name": "detect_market_regime",
            "description": "V2.0: Detects market regime (volatile/stable/moderate)",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "compute_optimal_soc_trajectory",
            "description": "V2.0: Computes optimal SOC targets for peaks",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "analyze_opportunity_cost",
            "description": "V2.0: Breaks down opportunity costs by category",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        # V3.0 Premium Tools  
        {
            "name": "generate_performance_report",
            "description": "V3.0 NEW: Generates comprehensive performance metrics report with scores and grades",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "identify_trading_patterns",
            "description": "V3.0 NEW: Identifies recurring trading patterns and temporal behaviors",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "calculate_risk_metrics",
            "description": "V3.0 NEW: Calculates price risk, revenue risk, and operational risk metrics",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        },
        {
            "name": "generate_optimization_recommendations",
            "description": "V3.0 NEW: Generates prioritized, data-driven optimization recommendations with impact estimates",
            "input_schema": {"type": "object", "properties": {}, "required": []}
        }
    ]
